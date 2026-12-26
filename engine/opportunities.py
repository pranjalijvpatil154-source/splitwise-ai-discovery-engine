"""Opportunity analysis (Mode 4): testable hypotheses, scored transparently.

Scores combine evidence support with explicitly labelled analyst judgements.
Opportunities are hypotheses to validate, not approved features or forecasts.
"""

from __future__ import annotations

from typing import Any

from .config import (
    INFLUENCEABILITY,
    OPPORTUNITY_WEIGHT_LABELS,
    OPPORTUNITY_WEIGHTS,
    THEME_ORDER,
    THEMES,
)
from .utils import clamp, utc_now

DISCLAIMER = (
    "Opportunities are hypothesis statements derived from theme patterns. They are not feature recommendations, "
    "market forecasts or proof that a mechanism will change settlement timing. Impact and relevance scores are "
    "explicitly labelled analyst hypotheses; only the support count and evidence-quality score are computed from the corpus."
)

CONSTRAINT_NOTES = {
    "incorrect_expense_records": "Within constraints: records, receipts and calculation transparency are product-controlled. No payment-rail changes required.",
    "product_friction": "Within constraints: workflow clarity and status transparency are in scope. Do not change UPI/bank payment mechanisms; any payout-speed issue may sit with a payment partner rather than the product.",
    "convenience_and_fewer_transfers": "Within constraints: clarify net positions and settlement choices. Do not alter payment rails or add incentives.",
    "disagreements": "Within constraints: shared records and calculation transparency can reduce avoidable disputes; a product cannot force agreement.",
    "social_discomfort": "Within constraints: reduce ambiguity around what is owed. No automated debtor reminders, shaming or social pressure features.",
    "trust_and_accountability": "Within constraints: neutral, private settlement state and history only. No public shaming, reliability scores, gamification or enforcement.",
    "group_expectations": "Within constraints: make existing arrangements legible. Do not prescribe norms or nudge debtors.",
    "forgetfulness": "Tight constraint: automated debtor reminders and nudges are prohibited. Only passive visibility, user-initiated checks or payer-side aids are admissible, so influenceability is low.",
    "cash_flow_constraints": "Outside product control: no credit, no income-cycle changes and no payment-rail changes. Only transparency for a conversation is admissible, so influenceability is minimal.",
}

OPPORTUNITY_LIBRARY: dict[str, dict[str, Any]] = {
    "product_friction": {
        "title": "Make the hand-off from recorded expense to settled money legible",
        "hypothesis": (
            "If users can see where a settlement stands across the app-to-payment hand-off (including whether an in-app "
            "transfer is still pending), then fewer balances will sit in limbo and more shared expenses will be fully settled within seven days."
        ),
        "mechanism": "Removes ambiguity about whether money has actually moved and reduces rework caused by clunky flows.",
        "impact": (4, "Friction and payout delays can hold up completion even when the payer has already acted; some friction (paywalls, entry limits) may affect recording more than payment."),
        "relevance": (5, "Several items connect product or payout delays directly to settlement timing; relevance to the seven-day objective is high but the causal share is unmeasured."),
        "assumptions": [
            "Users cannot reliably tell 'not paid' apart from 'paid but not yet received'.",
            "Clear settlement status reduces manual chasing and duplicate payments.",
            "Some payout delays are controlled by a payment partner, so status clarity and payout speed must be separated.",
        ],
        "experiment": "Prototype a settlement-status view that separates 'payer sent' from 'recipient received'. Test whether participants can correctly state what is settled and what is pending, then measure time-to-closure in a small pilot without changing payment rails.",
    },
    "convenience_and_fewer_transfers": {
        "title": "Make batching a deliberate choice rather than a hidden delay",
        "hypothesis": (
            "If users can see each unsettled expense alongside the net position and choose when to settle up, then incidental "
            "delay from netting and batching will shrink without removing the convenience people value."
        ),
        "mechanism": "Separates 'I prefer one transfer' from 'I did not notice this expense is still open'.",
        "impact": (3, "Batching is often a deliberate convenience. Its impact on seven-day settlement depends on whether users see the delay as a problem."),
        "relevance": (4, "Periodic netting and 'settle when the balance is big' are stated reasons balances stay open beyond seven days, yet some users describe the same habits as helpful."),
        "assumptions": [
            "At least some users would settle an individual expense earlier if they saw it was still open.",
            "Users want to keep netting and one-transfer settlement; removing convenience would backfire.",
            "Visibility alone, without reminders or incentives, changes when people choose to settle.",
        ],
        "experiment": "Prototype an 'open items vs net position' summary. Test whether participants can identify expenses that would otherwise wait for month-end and whether any choose earlier settlement without prompts or rewards.",
    },
    "social_discomfort": {
        "title": "Reduce the ambiguity that makes asking feel risky",
        "hypothesis": (
            "If a shared balance shows clearly what is owed, since when, and what it covers, then both payers and people who "
            "owe will find the repayment conversation less ambiguous and settle sooner without anyone having to chase."
        ),
        "mechanism": "Turns a personal request into a shared, factual record and lowers the social cost of raising a balance.",
        "impact": (4, "Discomfort can delay the ask or the payment, but the evidence does not show how often it pushes settlement past seven days."),
        "relevance": (4, "Awkwardness is repeatedly linked to not asking for repayment; relevance to closure is plausible but partly inferred."),
        "assumptions": [
            "Uncertainty about what is owed or what it covers is part of what makes asking feel awkward.",
            "A neutral shared record changes willingness to initiate a settlement conversation.",
            "Reducing awkwardness does not depend on automated reminders or social pressure.",
        ],
        "experiment": "Prototype a neutral shared-balance view with clear context (what, when, how much). Test willingness to initiate settlement and comprehension in scenarios; do not add reminders, public lists or rankings.",
    },
    "trust_and_accountability": {
        "title": "Make settlement state transparent without shame or surveillance",
        "hypothesis": (
            "If each person can see a neutral, shared history of what has been settled and what remains, then uncertainty "
            "about whether someone will pay will block fewer balances — without public shaming, scores or enforcement."
        ),
        "mechanism": "Replaces guesswork about reliability with current, shared facts.",
        "impact": (4, "Reliability concerns and avoidance can stall closure; permanent non-payment is likely different from slow payment and is not measured here."),
        "relevance": (3, "Trust appears alongside non-payment and avoidance, but its direct effect on seven-day timing is not established."),
        "assumptions": [
            "Uncertainty about another person's reliability causes some people to avoid or absorb a balance.",
            "Neutral visibility helps without creating shame or surveillance dynamics.",
            "A meaningful share of unpaid balances is disputed, forgotten or slow rather than permanently refused.",
        ],
        "experiment": "Test a private 'settlement history' view that shows only facts (settled / open, dates, items). Measure comprehension and comfort, and check explicitly for shaming effects or reduced willingness to share expenses.",
    },
    "incorrect_expense_records": {
        "title": "Make the shared record verifiable without detective work",
        "hypothesis": (
            "If every balance can be traced to clear expense records and a visible calculation trail, then fewer balances "
            "will stall on 'what is this for?' or 'is this right?', and more expenses will be fully settled within seven days."
        ),
        "mechanism": "Verifiable records reduce clarification loops and disputed shares before a payment is made.",
        "impact": (4, "Wrong or thin records can block verification and trigger manual re-checking; one account links record-entry problems to a two-week repayment, but causality is not proven."),
        "relevance": (4, "Record trust sits directly between a balance being visible and a payer acting on it; the size of the timing effect is unmeasured."),
        "assumptions": [
            "Unverifiable balances cause some payers to wait or ask questions before paying.",
            "An itemised trail or calculation proof answers 'what for?' without adding new friction.",
            "Record errors are noticed often enough to matter for seven-day settlement.",
        ],
        "experiment": "Prototype an itemised balance with a calculation trail and partial-payment visibility. Measure time-to-verify, the number of clarification questions in a simulated group task, and confidence that the amount is correct.",
    },
    "disagreements": {
        "title": "Give both sides the same evidence when a share is questioned",
        "hypothesis": (
            "If participants can see the items, people and calculation behind a balance, then disputes over shares can be "
            "resolved with less back-and-forth and settle sooner."
        ),
        "mechanism": "A shared evidentiary record narrows disagreement to preferences rather than facts.",
        "impact": (4, "Disagreement can block settlement even when money is available, but its frequency is unknown."),
        "relevance": (4, "Disputed shares stall closure by definition, though the corpus contains only a few direct examples."),
        "assumptions": [
            "Many disputes are about facts (who paid, how much, who was included) rather than willingness to pay.",
            "A shared record is accepted by both sides as the source of truth.",
            "Fewer factual disputes shorten time-to-settlement.",
        ],
        "experiment": "Run paired scenario tests where two users must resolve a contested balance using either a plain total or an itemised record; measure time to agreement and remaining disputes.",
    },
    "forgetfulness": {
        "title": "Keep open balances visible at the moment people choose to act (without automated nudges)",
        "hypothesis": (
            "If unsettled balances are easy to see when a user opens the app or records a new expense, then debts that "
            "lapse out of sight will be missed less often — using only passive visibility, because automated reminders and nudges to debtors are out of scope."
        ),
        "mechanism": "Supports self-initiated recall rather than prompting the person who owes.",
        "impact": (3, "Forgetting and unnoticed balances are frequently mentioned, but the evidence does not say how many missed payments would be paid promptly if noticed."),
        "relevance": (4, "Out-of-sight balances are a plausible direct cause of open expenses; reminders are prohibited, so only passive visibility can be tested."),
        "assumptions": [
            "Some open balances persist because neither side sees them, not because of refusal or cash constraints.",
            "A user who notices a balance on their own is more likely to settle than one who is prompted by an automated message.",
            "Passive visibility does not amount to a disguised nudge or create notification fatigue.",
        ],
        "experiment": "Test a passive 'open balances' surface shown only on user-initiated visits. Measure whether users notice and act on balances without any automated reminders, and avoid notification-style prompts entirely.",
    },
    "group_expectations": {
        "title": "Make existing group arrangements legible, not prescribed",
        "hypothesis": (
            "If a group's chosen settlement rhythm and who is responsible for recording are visible to members, then unclear "
            "or new members will leave fewer balances open — without the product prescribing norms."
        ),
        "mechanism": "Turns implicit routines into an explicit, editable group reference.",
        "impact": (2, "Norms shape behaviour, but product leverage is limited and evidence of a seven-day effect is thin."),
        "relevance": (3, "A fixed settle day can help a group stay consistent, and can also deliberately place settlement beyond seven days."),
        "assumptions": [
            "At least some group friction comes from members not knowing the arrangement.",
            "Groups can articulate and maintain their own expectations with light structure.",
            "Making expectations visible does not harden them against a member who wants earlier closure.",
        ],
        "experiment": "Test a lightweight, user-authored group agreement (who records, when the group settles) and observe whether it reduces 'who should pay?' questions in a group task. Check that it does not nudge individual debtors.",
    },
    "cash_flow_constraints": {
        "title": "Make timing mismatches visible without changing rails or extending credit",
        "hypothesis": (
            "If users can see when a balance was created and optionally share when they expect to settle, then timing "
            "mismatches can be discussed openly rather than mistaken for unwillingness — though the product cannot change pay cycles or provide credit."
        ),
        "mechanism": "Separates a known timing mismatch from a reliability judgement.",
        "impact": (3, "Waiting for payday can push repayment beyond seven days, but the corpus has almost no direct evidence on this theme."),
        "relevance": (4, "Pay-cycle mismatch is inherently about timing, so relevance is high even with thin evidence."),
        "assumptions": [
            "At least some delayed repayments reflect timing rather than intent.",
            "People are willing to state an expected settlement timing in advance.",
            "Visibility changes the payer's interpretation or course of action without becoming a reminder system.",
        ],
        "experiment": "Prototype an optional, user-entered 'expected to settle' note and test whether it reduces chasing and misattributed intent in scenarios. Do not add credit, instalments, due-date enforcement or automated reminders.",
    },
}


def support_score(units: int) -> tuple[int, str]:
    if units >= 12:
        return 5, f"{units} support units (>= 12)"
    if units >= 7:
        return 4, f"{units} support units (7–11)"
    if units >= 4:
        return 3, f"{units} support units (4–6)"
    if units >= 2:
        return 2, f"{units} support units (2–3)"
    return 1, f"{units} support unit(s) (< 2)"


def evidence_quality_score(first_hand_units: int, source_count: int) -> tuple[int, str]:
    if first_hand_units >= 8 and source_count >= 3:
        return 5, f"{first_hand_units} first-hand support units across {source_count} sources"
    if first_hand_units >= 5 and source_count >= 2:
        return 4, f"{first_hand_units} first-hand support units across {source_count} sources"
    if first_hand_units >= 3:
        return 3, f"{first_hand_units} first-hand support units across {source_count} source(s)"
    if first_hand_units >= 1:
        return 2, f"only {first_hand_units} first-hand support unit(s) across {source_count} source(s)"
    return 1, f"no first-hand support units across {source_count} source(s)"


def build_opportunities(conn) -> dict[str, Any]:
    from .patterns import build_patterns

    patterns = build_patterns(conn)
    opportunities: list[dict[str, Any]] = []
    for pattern in patterns["theme_patterns"]:
        theme = pattern["theme"]
        lib = OPPORTUNITY_LIBRARY.get(theme)
        if not lib:
            continue
        summary = pattern["support"]
        strength = pattern["evidence_strength"]
        support_s, support_rationale = support_score(summary["support_units"])
        impact_s, impact_rationale = lib["impact"]
        relevance_s, relevance_rationale = lib["relevance"]
        eq_s, eq_rationale = evidence_quality_score(strength["first_hand_units"], strength["source_count"])
        infl_s, infl_rationale = INFLUENCEABILITY.get(theme, (1, "Not assessed."))
        confidence_s = int(clamp(round(0.6 * eq_s + 0.4 * support_s), 1, 5))
        scores = {
            "support": support_s,
            "impact": impact_s,
            "relevance": relevance_s,
            "evidence_quality": eq_s,
            "influenceability": infl_s,
        }
        weighted_avg = sum(OPPORTUNITY_WEIGHTS[k] * scores[k] for k in OPPORTUNITY_WEIGHTS)
        weighted_index = round(20 * weighted_avg, 1)
        opportunities.append({
            "id": f"OPP-{theme}",
            "theme": theme,
            "theme_label": THEMES[theme]["label"],
            "title": lib["title"],
            "hypothesis": lib["hypothesis"],
            "mechanism": lib["mechanism"],
            "content_type": "unvalidated_hypothesis",
            "content_type_label": "Unvalidated opportunity hypothesis (not a feature recommendation)",
            "scores": scores,
            "score_details": {
                "support": {"score": support_s, "rationale": support_rationale, "source": "computed from corpus support units"},
                "impact": {"score": impact_s, "rationale": impact_rationale, "source": "analyst hypothesis (not a finding)"},
                "relevance": {"score": relevance_s, "rationale": relevance_rationale, "source": "analyst hypothesis (not a finding)"},
                "evidence_quality": {"score": eq_s, "rationale": eq_rationale, "source": "computed from first-hand units and source diversity"},
                "influenceability": {"score": infl_s, "rationale": infl_rationale, "source": "analyst rubric under fixed project constraints"},
                "confidence": {"score": confidence_s, "rationale": "0.6 × evidence quality + 0.4 × support, rounded and clamped to 1–5", "source": "computed"},
            },
            "confidence": confidence_s,
            "weighted_index": weighted_index,
            "weighted_index_formula": "20 × Σ(weight × score); scores are 1–5, weights sum to 1, index range 20–100",
            "constraint_check": {
                "within_constraints": True,
                "note": CONSTRAINT_NOTES.get(theme, "Review against project constraints before testing."),
                "prohibited_directions": [
                    "Automated debtor reminders or nudges",
                    "Monetary incentives, rewards or gamification",
                    "Changes to UPI or payment mechanisms",
                    "Exposure of personal financial information",
                ],
            },
            "evidence_support": {
                "support_units": summary["support_units"],
                "evidence_items": summary["evidence_items"],
                "confirmed_independent_experiences": summary["confirmed_independent_experiences"],
                "first_hand_units": strength["first_hand_units"],
                "source_count": strength["source_count"],
                "evidence_strength": strength,
                "evidence_ids": pattern["evidence_ids"],
                "source_ids": pattern["source_ids"],
                "sources": pattern["sources"],
                "counter_examples_or_nuance": pattern["counter_examples_or_nuance"],
            },
            "evidence_ids": pattern["evidence_ids"],
            "source_ids": pattern["source_ids"],
            "what_would_need_to_be_true": lib["assumptions"],
            "suggested_experiment": lib["experiment"],
            "research_questions": pattern["unanswered_questions"],
            "caveats": [
                "This is a hypothesis to test, not evidence that the mechanism works.",
                "The weighted index is a prioritisation aid built from analyst-assigned weights and judgements; it is not a market forecast.",
                "Support counts describe a self-selected public convenience sample and are not population estimates.",
            ],
        })
    opportunities.sort(key=lambda o: (-o["weighted_index"], -o["scores"]["support"], THEME_ORDER.index(o["theme"])))
    for idx, opp in enumerate(opportunities, 1):
        opp["rank"] = idx
    return {
        "generated_at": utc_now(),
        "disclaimer": DISCLAIMER,
        "weights": OPPORTUNITY_WEIGHTS,
        "weight_labels": OPPORTUNITY_WEIGHT_LABELS,
        "scoring_rubric": {
            "scale": "Each dimension is scored 1 (low) to 5 (high).",
            "support": "Support units: >=12 → 5; 7–11 → 4; 4–6 → 3; 2–3 → 2; 0–1 → 1.",
            "evidence_quality": "First-hand support units and source diversity: >=8 across >=3 sources → 5; >=5 across >=2 → 4; >=3 → 3; >=1 → 2; none → 1.",
            "impact": "Analyst hypothesis about how much the theme could affect whether an expense is fully settled within seven days. Not measured from the corpus.",
            "relevance": "Analyst hypothesis about how directly the theme concerns the seven-day full-settlement objective. Not measured from the corpus.",
            "influenceability": "Analyst rubric of what a product can change under the fixed constraints (no automated debtor reminders, no incentives, no payment-rail changes). Not a finding.",
            "confidence": "round(0.6 × evidence_quality + 0.4 × support), clamped to 1–5.",
            "weighted_index": "20 × Σ(weight × score). With scores 1–5 and weights summing to 1, the index ranges from 20 to 100.",
        },
        "formula": {"weights": OPPORTUNITY_WEIGHTS, "index": "20 × Σ(weight × score)"},
        "constraints": [
            "No automated debtor reminders or nudges",
            "No monetary incentives, rewards or gamification",
            "No changes to UPI or payment mechanisms",
            "No exposure of personal financial information",
        ],
        "opportunities": opportunities,
    }
