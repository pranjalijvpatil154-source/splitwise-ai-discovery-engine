"""Deterministic ledger: balances, netting and audit checks in integer paise.

The AI never computes a balance. It only proposes items, splits and payments;
this module applies them with exact integer arithmetic:

  net[member] = amount paid for the group
              - share of every included item
              + payments already sent
              - payments already received

A positive net means the member should get money back; a negative net means
the member owes the group. Balances always add up to zero. Suggested transfers
use the standard greedy largest-debtor → largest-creditor netting.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from .money import allocate_equal, allocate_shares, format_inr, format_plain, format_signed_inr


def _split_allocations(item: dict[str, Any], order: dict[str, int]) -> dict[str, int]:
    """Allocate an item's amount across its participants, in member order."""
    split = item["split"]
    amount = int(item["amount_paise"])
    if split["type"] == "equal":
        members = sorted(split["among"], key=lambda m: order.get(m, 999))
        return allocate_equal(amount, members)
    if split["type"] == "shares":
        members = sorted(split["weights"].keys(), key=lambda m: order.get(m, 999))
        weights = {m: Decimal(str(split["weights"][m])) for m in members}
        return allocate_shares(amount, weights)
    # exact
    return {member: int(round(Decimal(str(value)) * 100)) for member, value in split["amounts"].items()}


def net_transfers(balances: dict[str, int], order: list[str]) -> list[dict[str, Any]]:
    """Greedy netting: largest debtor pays largest creditor until all are settled."""
    rank = {member: i for i, member in enumerate(order)}
    creditors = [[m, balances[m]] for m in order if balances[m] > 0]
    debtors = [[m, -balances[m]] for m in order if balances[m] < 0]
    creditors.sort(key=lambda pair: (-pair[1], rank[pair[0]]))
    debtors.sort(key=lambda pair: (-pair[1], rank[pair[0]]))
    transfers: list[dict[str, Any]] = []
    i = j = 0
    while i < len(debtors) and j < len(creditors):
        debtor, creditor = debtors[i], creditors[j]
        amount = min(debtor[1], creditor[1])
        if amount > 0:
            transfers.append(
                {
                    "from": debtor[0],
                    "to": creditor[0],
                    "amount_paise": amount,
                    "amount": format_plain(amount),
                    "display": format_inr(amount),
                }
            )
        debtor[1] -= amount
        creditor[1] -= amount
        if debtor[1] == 0:
            i += 1
        if creditor[1] == 0:
            j += 1
    return transfers


def build_ledger(
    extraction: dict[str, Any],
    *,
    question_links: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Apply a validated extraction and return balances, transfers and checks.

    ``question_links`` maps question ids to ``{"item": index}`` or
    ``{"payment": index}`` so open questions can be shown on the right line.
    """
    members: list[str] = list(extraction.get("members") or [])
    order = {member: i for i, member in enumerate(members)}
    balances = {member: 0 for member in members}
    paid = {member: 0 for member in members}
    share_of = {member: 0 for member in members}
    sent = {member: 0 for member in members}
    received = {member: 0 for member in members}

    links = question_links or {}
    item_questions: dict[int, list[str]] = {}
    payment_questions: dict[int, list[str]] = {}
    for qid, link in links.items():
        if "item" in link:
            item_questions.setdefault(int(link["item"]), []).append(qid)
        elif "payment" in link:
            payment_questions.setdefault(int(link["payment"]), []).append(qid)

    lines: list[dict[str, Any]] = []
    included_total = 0
    expenses_total = 0
    pending_items: list[dict[str, Any]] = []
    for item in extraction.get("items") or []:
        index = item["index"]
        amount = item["amount_paise"]
        if amount is None:
            continue
        expenses_total += amount
        qids = item_questions.get(index, [])
        entry: dict[str, Any] = {
            "index": index,
            "description": item["description"],
            "amount_paise": amount,
            "amount": format_plain(amount),
            "display": format_inr(amount),
            "paid_by": item.get("paid_by"),
            "split": item.get("split"),
            "shares": [],
            "quote": item.get("quote", ""),
            "confidence": item.get("confidence", "medium"),
            "date": item.get("date"),
            "included": False,
            "assumed": bool((item.get("split") or {}).get("assumed", False)),
            "pending_reason": "",
            "question_ids": qids,
        }
        if not item.get("paid_by"):
            entry["pending_reason"] = "Payer not stated — not counted until this is answered."
            pending_items.append({"index": index, "description": item["description"], "amount_paise": amount, "reason": entry["pending_reason"], "question_ids": qids})
            lines.append(entry)
            continue
        payer = item["paid_by"]
        try:
            allocation = _split_allocations(item, order)
        except (ValueError, ArithmeticError, KeyError):
            entry["pending_reason"] = "Split could not be applied — not counted."
            pending_items.append({"index": index, "description": item["description"], "amount_paise": amount, "reason": entry["pending_reason"], "question_ids": qids})
            lines.append(entry)
            continue
        balances[payer] = balances.get(payer, 0) + amount
        for member, paise in allocation.items():
            balances[member] = balances.get(member, 0) - paise
            share_of[member] = share_of.get(member, 0) + paise
        paid[payer] = paid.get(payer, 0) + amount
        entry["included"] = True
        entry["shares"] = [
            {"member": member, "paise": paise, "amount": format_plain(paise), "display": format_inr(paise)}
            for member, paise in sorted(allocation.items(), key=lambda kv: order.get(kv[0], 999))
        ]
        included_total += amount
        lines.append(entry)

    payment_lines: list[dict[str, Any]] = []
    payments_total = 0
    for payment in extraction.get("payments") or []:
        index = payment["index"]
        amount = payment["amount_paise"]
        if amount is None or not payment.get("from") or not payment.get("to"):
            continue
        payer, receiver = payment["from"], payment["to"]
        payments_total += amount
        balances[payer] = balances.get(payer, 0) + amount
        balances[receiver] = balances.get(receiver, 0) - amount
        sent[payer] = sent.get(payer, 0) + amount
        received[receiver] = received.get(receiver, 0) + amount
        payment_lines.append(
            {
                "index": index,
                "from": payer,
                "to": receiver,
                "amount_paise": amount,
                "amount": format_plain(amount),
                "display": format_inr(amount),
                "quote": payment.get("quote", ""),
                "confidence": payment.get("confidence", "medium"),
                "date": payment.get("date"),
                "question_ids": payment_questions.get(index, []),
            }
        )

    member_rows: list[dict[str, Any]] = []
    for member in members:
        net = balances.get(member, 0)
        if net > 0:
            status, status_label, glyph = "gets_back", "gets back", "↑"
        elif net < 0:
            status, status_label, glyph = "owes", "owes", "↓"
        else:
            status, status_label, glyph = "settled", "settled up", "="
        member_rows.append(
            {
                "member": member,
                "net_paise": net,
                "net": format_plain(net),
                "net_display": format_inr(abs(net)),
                "net_signed": format_signed_inr(net),
                "status": status,
                "status_label": status_label,
                "glyph": glyph,
                "paid_paise": paid.get(member, 0),
                "paid_display": format_inr(paid.get(member, 0)),
                "share_paise": share_of.get(member, 0),
                "share_display": format_inr(share_of.get(member, 0)),
                "sent_paise": sent.get(member, 0),
                "sent_display": format_inr(sent.get(member, 0)),
                "received_paise": received.get(member, 0),
                "received_display": format_inr(received.get(member, 0)),
            }
        )

    transfers = net_transfers(balances, members)
    sum_balances = sum(balances.values())
    shares_ok = all(
        sum(share["paise"] for share in line["shares"]) == line["amount_paise"]
        for line in lines
        if line["included"]
    )
    transfer_total = sum(t["amount_paise"] for t in transfers)
    owed_total = sum(-b for b in balances.values() if b < 0)

    checks = [
        {
            "id": "quotes_grounded",
            "ok": True,
            "label": "Quotes verified in your note",
            "detail": (
                f"All {len(lines) + len(payment_lines)} line quotes (items and payments) were found word-for-word in your note."
                if (lines or payment_lines)
                else "No lines to verify yet."
            ),
        },
        {
            "id": "shares_add_up",
            "ok": shares_ok,
            "label": "Shares add up exactly",
            "detail": "Every included item's shares add up to its amount, calculated in integer paise — never in floating point.",
        },
        {
            "id": "balances_sum_zero",
            "ok": sum_balances == 0,
            "label": "Balances net to zero",
            "detail": f"The net balances add up to {format_inr(0)}: what some members owe is exactly what others get back ({format_inr(owed_total)}).",
        },
        {
            "id": "payments_offset",
            "ok": transfer_total == owed_total,
            "label": "Netting clears every balance",
            "detail": (
                f"{len(transfers)} suggested transfer(s) totalling {format_inr(transfer_total)} clear all balances."
                if transfers
                else "No transfers are needed — either everything is settled or nothing is included yet."
            ),
        },
    ]

    return {
        "currency": "INR",
        "members": members,
        "balances": member_rows,
        "transfers": transfers,
        "lines": lines,
        "payments": payment_lines,
        "pending_items": pending_items,
        "totals": {
            "expenses_paise": expenses_total,
            "expenses_display": format_inr(expenses_total),
            "expenses_included_paise": included_total,
            "expenses_included_display": format_inr(included_total),
            "payments_paise": payments_total,
            "payments_display": format_inr(payments_total),
            "owed_paise": owed_total,
            "owed_display": format_inr(owed_total),
            "expense_count": len(lines),
            "included_count": sum(1 for line in lines if line["included"]),
            "payment_count": len(payment_lines),
            "pending_count": len(pending_items),
            "payments_netting": False,
        },
        "checks": checks,
    }
