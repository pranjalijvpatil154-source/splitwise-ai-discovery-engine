"""HTTP server and JSON API for ClearBy (stdlib only).

Routes (all same-origin):

  GET  /                     static app (mvp/static/index.html)
  GET  /index.html, /app.js, /styles.css, /favicon.svg   explicit static allowlist
  GET  /api/health           liveness + active reader mode
  GET  /api/meta             limits, clearing norms, samples, disclaimers, privacy notes
  GET  /api/prompt           the exact system prompt, its version and SHA-256
  GET  /api/schema           the structured-output JSON schema
  POST /api/extract          {note, norm?, custom_date?} -> clarity card
  POST /api/apply-answers    {note, norm?, custom_date?, previous?, answers:[...]} -> updated card

ClearBy is stateless: no database, no cookies, no note storage, no logging of
request bodies. The request body limit is 64 KB. Errors are JSON objects
``{ok: false, error, message}`` with a safe, user-facing message.

Run with ``py mvp/app.py`` (or ``py -m mvp.server``).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

from . import __version__, config, prompts, service
from .clearing import NORMS, ClearingError
from .guardrails import GuardrailError
from .providers import ProviderError
from .samples import SAMPLES
from .schema import EXTRACTION_SCHEMA

STATIC_DIR = Path(__file__).resolve().parent / "static"
SERVICE_NAME = "clearby-mvp"

# Explicit allowlist: only these files are ever served, so there is no path
# resolution and no traversal surface.
STATIC_FILES: dict[str, tuple[str, str]] = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "application/javascript; charset=utf-8"),
    "/styles.css": ("styles.css", "text/css; charset=utf-8"),
    "/favicon.svg": ("favicon.svg", "image/svg+xml; charset=utf-8"),
}

CSP = (
    "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
    "connect-src 'self'; font-src 'self'; object-src 'none'; base-uri 'none'; "
    "frame-ancestors 'none'; form-action 'self'"
)

MAX_BODY_BYTES = config.MAX_BODY_BYTES


class ApiError(Exception):
    """An HTTP error with a fixed, browser-safe payload."""

    def __init__(self, status: int, error: str, message: str, *, headers: dict[str, str] | None = None):
        super().__init__(message)
        self.status = status
        self.error = error
        self.message = message
        self.headers = headers or {}


def _meta() -> dict[str, Any]:
    cfg = config.get_provider_config()
    return {
        "app": {
            "name": config.APP_NAME,
            "tagline": config.APP_TAGLINE,
            "version": __version__,
        },
        "limits": dict(config.LIMITS, body_bytes=MAX_BODY_BYTES),
        "norms": NORMS,
        "samples": SAMPLES,
        "provider": config.public_mode(cfg),
        "prompt": {"version": prompts.PROMPT_VERSION, "sha256": prompts.prompt_sha256()},
        "disclaimers": config.DISCLAIMERS,
        "privacy": config.PRIVACY_NOTES,
        "demo_format_hint": config.DEMO_HINT,
        "default_norm": config.DEFAULT_NORM,
        "static": sorted(STATIC_FILES.keys()),
        "api": {
            "health": "/api/health",
            "meta": "/api/meta",
            "prompt": "/api/prompt",
            "schema": "/api/schema",
            "extract": "/api/extract",
            "apply_answers": "/api/apply-answers",
        },
    }


def _extract_payload(payload: Any, *, apply: bool) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ApiError(400, "bad_request", "Send a JSON object, for example {\"note\": \"...\", \"norm\": \"this_week\"}.")
    note = payload.get("note")
    if not isinstance(note, str):
        raise ApiError(400, "bad_request", "The request needs a \"note\" string. Nothing was stored or sent.")
    norm = payload.get("norm")
    if norm is not None and not isinstance(norm, str):
        raise ApiError(400, "bad_request", "\"norm\" must be one of the clearing norm keys listed in /api/meta.")
    custom_date = payload.get("custom_date")
    if custom_date is not None and not isinstance(custom_date, str):
        raise ApiError(400, "bad_clearing_date", "Use a date in the form YYYY-MM-DD, for example 2027-01-05.")
    if apply:
        return service.extract_card(
            note=note,
            norm=norm,
            custom_date=custom_date,
            answers=payload.get("answers"),
            previous=payload.get("previous"),
            apply=True,
        )
    return service.extract_card(note=note, norm=norm, custom_date=custom_date)


class ClearByHandler(BaseHTTPRequestHandler):
    server_version = f"ClearBy/{__version__}"
    sys_version = ""
    protocol_version = "HTTP/1.1"

    # ---- logging: never log request bodies, query strings or headers --------
    def log_message(self, fmt: str, *args: Any) -> None:  # noqa: A003
        if getattr(self.server, "quiet", False):
            return
        try:
            sys.stderr.write(f"[{self.log_date_time_string()}] {self.address_string()} {fmt % args}\n")
        except Exception:
            pass

    def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
        # Log only the method and path (never headers or bodies).
        if getattr(self.server, "quiet", False):
            return
        try:
            path = urlparse(self.path).path
            sys.stderr.write(f"[{self.log_date_time_string()}] {self.address_string()} {self.command} {path} {code}\n")
        except Exception:
            pass

    # ---- response helpers ---------------------------------------------------
    def _send(self, status: int, body: bytes, content_type: str, *, cache: str = "no-store",
              extra: dict[str, str] | None = None) -> None:
        try:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", cache)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", CSP)
            self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
            self.send_header("Connection", "close")
            for key, value in (extra or {}).items():
                self.send_header(key, value)
            self.end_headers()
            if self.command != "HEAD" and body:
                self.wfile.write(body)
        finally:
            self.close_connection = True

    def _send_json(self, status: int, payload: Any, *, extra: dict[str, str] | None = None) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send(status, body, "application/json; charset=utf-8", extra=extra)

    def _send_error_json(self, status: int, error: str, message: str, *, extra: dict[str, str] | None = None,
                         details: Any = None) -> None:
        payload: dict[str, Any] = {"ok": False, "error": error, "message": message}
        if details is not None:
            payload["details"] = details
        self._send_json(status, payload, extra=extra)

    # ---- request helpers ----------------------------------------------------
    def _read_json(self) -> dict[str, Any]:
        header = self.headers.get("Content-Length")
        if header is None or header == "":
            raise ApiError(411, "length_required", "A Content-Length header is required.")
        try:
            length = int(header)
        except ValueError:
            raise ApiError(400, "bad_request", "Invalid Content-Length header.") from None
        if length < 0:
            raise ApiError(400, "bad_request", "Invalid Content-Length header.")
        if length > MAX_BODY_BYTES:
            # For payloads only a little over the limit, drain the body first so the
            # client receives the 413 cleanly instead of a connection reset. Anything
            # bigger is closed immediately without being read.
            if length <= MAX_BODY_BYTES + 256 * 1024:
                remaining = length
                try:
                    while remaining > 0:
                        chunk = self.rfile.read(min(remaining, 65536))
                        if not chunk:
                            break
                        remaining -= len(chunk)
                except OSError:
                    pass
            self.close_connection = True
            raise ApiError(413, "body_too_large", f"Request body is too large (limit {MAX_BODY_BYTES // 1024} KB).")
        content_type = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if length > 0 and content_type and content_type not in ("application/json", "text/json"):
            # Drain the (already size-limited) body so the client reliably receives
            # this 415 instead of a connection reset.
            try:
                self.rfile.read(length)
            except OSError:
                pass
            self.close_connection = True
            raise ApiError(415, "unsupported_media_type", "Content-Type must be application/json.")
        raw = self.rfile.read(length) if length else b""
        if not raw.strip():
            raise ApiError(400, "bad_json", "A JSON request body is required.")
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            raise ApiError(400, "bad_json", "Request body must be valid UTF-8 JSON.") from None
        if not isinstance(data, dict):
            raise ApiError(400, "bad_request", "Send a JSON object, for example {\"note\": \"...\", \"norm\": \"this_week\"}.")
        return data

    # ---- dispatch -----------------------------------------------------------
    def do_GET(self) -> None:  # noqa: N802
        self._dispatch("GET")

    def do_HEAD(self) -> None:  # noqa: N802
        self._dispatch("GET")

    def do_POST(self) -> None:  # noqa: N802
        self._dispatch("POST")

    def do_PATCH(self) -> None:  # noqa: N802
        self._dispatch("PATCH")

    def do_PUT(self) -> None:  # noqa: N802
        self._dispatch("PUT")

    def do_DELETE(self) -> None:  # noqa: N802
        self._dispatch("DELETE")

    def do_OPTIONS(self) -> None:  # noqa: N802
        self._dispatch("OPTIONS")

    def do_TRACE(self) -> None:  # noqa: N802
        self._dispatch("TRACE")

    def do_CONNECT(self) -> None:  # noqa: N802
        self._dispatch("CONNECT")

    def _dispatch(self, method: str) -> None:
        try:
            path = urlparse(self.path).path or "/"
            if path == "/api" or path.startswith("/api/"):
                self._handle_api(method, path.rstrip("/") or "/")
            elif method == "GET":
                self._serve_static(path)
            else:
                self._send_error_json(405, "method_not_allowed", "Method not allowed. Use GET for this page.",
                                      extra={"Allow": "GET"})
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            self.close_connection = True
        except Exception:  # never leak a traceback or request data to the browser
            if not getattr(self.server, "quiet", False):
                traceback.print_exc(file=sys.stderr)
            try:
                self._send_error_json(500, "server_error", "An unexpected server error occurred. Nothing was stored; please try again.")
            except Exception:
                self.close_connection = True

    # ---- static files -------------------------------------------------------
    def _serve_static(self, raw_path: str) -> None:
        entry = STATIC_FILES.get(raw_path)
        if entry is None:
            # Reject percent-encoded or odd paths outright: nothing else is served.
            self._not_found()
            return
        filename, content_type = entry
        target = Path(self.server.static_dir) / filename
        try:
            data = target.read_bytes()
        except OSError:
            self._not_found()
            return
        self._send(200, data, content_type, cache="no-cache")

    def _not_found(self) -> None:
        body = (
            "<!doctype html><html lang=\"en\"><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            "<title>Not found — ClearBy</title><body><main><h1>404 — Not found</h1>"
            "<p>That page does not exist. Return to the <a href=\"/\">ClearBy app</a>.</p></main></body></html>"
        )
        self._send(404, body.encode("utf-8"), "text/html; charset=utf-8", cache="no-store")

    # ---- API routing --------------------------------------------------------
    def _handle_api(self, method: str, path: str) -> None:
        try:
            self._route(method, path)
        except ApiError as exc:
            self._send_error_json(exc.status, exc.error, exc.message, extra=exc.headers or None)
        except GuardrailError as exc:
            self._send_error_json(exc.status, exc.code, exc.message, details=exc.details or None)
        except ClearingError as exc:
            self._send_error_json(422, exc.code, exc.message)
        except ProviderError as exc:
            self._send_error_json(502, "provider_error", exc.message)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            self.close_connection = True
        except Exception:  # never leak a traceback to the browser
            if not getattr(self.server, "quiet", False):
                traceback.print_exc(file=sys.stderr)
            self._send_error_json(500, "server_error", "An unexpected server error occurred. Nothing was stored; please try again.")

    def _route(self, method: str, path: str) -> None:
        if path in ("/api/health", "/api/meta", "/api/prompt", "/api/schema"):
            if method != "GET":
                raise ApiError(405, "method_not_allowed", f"Method not allowed. Use GET for {path}.", headers={"Allow": "GET"})
            if path == "/api/health":
                cfg = config.get_provider_config()
                self._send_json(
                    200,
                    {
                        "ok": True,
                        "service": SERVICE_NAME,
                        "version": __version__,
                        "provider": config.public_mode(cfg)["mode"],
                        "prompt_version": prompts.PROMPT_VERSION,
                    },
                )
                return
            if path == "/api/meta":
                self._send_json(200, {"ok": True, **_meta()})
                return
            if path == "/api/prompt":
                self._send_json(
                    200,
                    {
                        "ok": True,
                        "version": prompts.PROMPT_VERSION,
                        "sha256": prompts.prompt_sha256(),
                        "system_prompt": prompts.SYSTEM_PROMPT,
                    },
                )
                return
            self._send_json(200, {"ok": True, "schema": EXTRACTION_SCHEMA})
            return

        if path == "/api/extract":
            if method != "POST":
                raise ApiError(405, "method_not_allowed", "Method not allowed. Use POST for /api/extract.", headers={"Allow": "POST"})
            card = _extract_payload(self._read_json(), apply=False)
            self._send_json(200, card)
            return

        if path == "/api/apply-answers":
            if method != "POST":
                raise ApiError(405, "method_not_allowed", "Method not allowed. Use POST for /api/apply-answers.", headers={"Allow": "POST"})
            card = _extract_payload(self._read_json(), apply=True)
            self._send_json(200, card)
            return

        raise ApiError(404, "not_found", "That API endpoint does not exist. See /api/meta for the available endpoints.")


class ClearByHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, server_address: tuple[str, int], *, static_dir: str | Path = STATIC_DIR, quiet: bool = True):
        self.static_dir = Path(static_dir)
        self.quiet = quiet
        super().__init__(server_address, ClearByHandler)


def make_server(host: str = "127.0.0.1", port: int = 8030, *, static_dir: str | Path = STATIC_DIR,
                quiet: bool = True) -> ClearByHTTPServer:
    """Create (but do not start) a ClearBy server. Tests pass port=0 for an ephemeral port."""
    return ClearByHTTPServer((host, int(port)), static_dir=static_dir, quiet=quiet)


def _env_port(default: int = 8030) -> int:
    raw = (os.environ.get("PORT") or "").strip()
    if raw:
        try:
            return int(raw)
        except ValueError:
            pass
    return default


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mvp/app.py",
        description="ClearBy — AI clarity card for shared-expense notes (stdlib only prototype).",
    )
    parser.add_argument("--host", default=os.environ.get("HOST") or "127.0.0.1", help="Interface to bind (default: 127.0.0.1; env HOST).")
    parser.add_argument("--port", type=int, default=_env_port(), help="Port to listen on (default: 8030; env PORT).")
    args = parser.parse_args(argv)

    try:
        httpd = make_server(args.host, args.port, quiet=False)
    except OSError as exc:
        print(f"Could not start ClearBy on {args.host}:{args.port}: {exc}", file=sys.stderr)
        print("The port may already be in use. Try a different port, for example: py mvp/app.py --port 8031", file=sys.stderr)
        return 1

    status = config.provider_status()
    shown_host = "127.0.0.1" if args.host in ("0.0.0.0", "::") else args.host
    print("")
    print(f"  {config.APP_NAME} (v{__version__}) — {config.APP_TAGLINE}")
    print("")
    print(f"  App URL   : http://{shown_host}:{args.port}/")
    print(f"  Reader    : {status['label']}" + (f" · model {status['model']}" if status.get("model") else ""))
    if status.get("reason"):
        print(f"              {status['reason']}")
    print("  Privacy   : stateless — notes and answers are held in memory for one request only")
    print("")
    print("  Press Ctrl+C to stop the server.")
    print("")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping ClearBy...")
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
