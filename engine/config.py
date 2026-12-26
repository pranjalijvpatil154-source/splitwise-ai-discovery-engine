"""Static configuration for the Shared Expense AI Discovery Engine."""

from __future__ import annotations

SEVEN_DAY_LIMIT = 7
FAST_MAX_DAYS = 1
APP_NAME = "Shared Expense AI Discovery Engine"
APP_TAGLINE = "A traceable discovery engine for seven-day shared-expense settlement"
OBJECTIVE = "Increase the percentage of shared expenses fully settled within seven days."

TIMING_CATEGORIES = {
    "fast": {
        "label": "Fast settlement",
        "short": "Fast (0–1 day)",
        "definition": "Repayment observed same day, immediately, or the next day (0–1 days).",
        "tone": "green",
    },
    "within_7": {
        "label": "Settlement within seven days",
        "short": "Within 7 days",
        "definition": "Repayment observed within 2–7 days inclusive.",
        "tone": "teal",
    },
    "after_7": {
        "label": "Settlement after seven days",
        "short": "After 7 days",
        "definition": "Repayment or non-payment reported at 8 days or later.",
        "tone": "amber",
    },
    "periodic": {
        "label": "Intentional periodic settlement",
        "short": "Periodic by design",
        "definition": "A recurring settlement rhythm (for example monthly or every payday) is described as intentional.",
        "tone": "violet",
    },
    "unclear": {
        "label": "Unclear settlement timing",
        "short": "Unclear",
        "definition": "No settlement duration is stated, the statement spans the 7-day boundary, or the timing refers to something else (for example data entry or a reminder).",
        "tone": "slate",
    },
}
TIMING_ORDER = ["fast", "within_7", "after_7", "periodic", "unclear"]

THEMES = {
    "social_discomfort": {
        "label": "Social discomfort",
        "problem": "Asking for repayment feels awkward, embarrassing or socially risky.",
        "description": "Hesitation, shame, fear of appearing petty, or aversion to chasing people for money.",
    },
    "cash_flow_constraints": {
        "label": "Cash-flow constraints",
        "problem": "Repayment timing collides with someone's cash-flow cycle.",
        "description": "Waiting for salary or payday, tight budgets, or not having funds available when the debt is due.",
    },
    "forgetfulness": {
        "label": "Forgetfulness",
        "problem": "The debt or the act of settling slips out of view.",
        "description": "Forgetting to pay, forgetting a balance, or needing memory cues.",
    },
    "disagreements": {
        "label": "Disagreements",
        "problem": "People dispute what is owed or how it should be split.",
        "description": "Arguments, disputes, or disagreement over shares and repayment.",
    },
    "incorrect_expense_records": {
        "label": "Incorrect expense records",
        "problem": "The shared record is wrong, incomplete or too thin to verify.",
        "description": "Miscalculations, missed or late entries, unclear balances, missing receipts or inability to explain a charge.",
    },
    "group_expectations": {
        "label": "Group expectations",
        "problem": "Unclear or unspoken group norms shape who pays, when, and who chases.",
        "description": "Assumed routines, turn-taking, fixed settle days, habits, or perceived fairness norms.",
    },
    "trust_and_accountability": {
        "label": "Trust and accountability",
        "problem": "Reliability concerns make people avoid, delay or absorb a shared cost.",
        "description": "Distrust, deadbeat perceptions, public shame, avoidance, or uncertainty about whether someone will pay.",
    },
    "convenience_and_fewer_transfers": {
        "label": "Convenience and fewer transfers",
        "problem": "People batch or skip transfers to avoid hassle, small payments or multiple transfers.",
        "description": "Netting balances, simplifying debts, waiting to combine payments, or preferring one transfer.",
    },
    "product_friction": {
        "label": "Product friction",
        "problem": "The tool or payment path adds steps, delays or confusion between the record and the money.",
        "description": "Clunky UX, manual entry, paywalls, payout delays, poor explanations, notification fatigue or payment-rail hand-offs.",
    },
}
THEME_ORDER = list(THEMES.keys())

ROLES = {
    "payer": "Payer / owed money",
    "person_who_owes": "Person who owes",
    "recipient": "Recipient",
    "unknown": "Not stated",
}

SEGMENTS = {
    "roommates": "Roommates / housemates",
    "couples": "Couples / partners",
    "families": "Families",
    "colleagues": "Colleagues / workplace",
    "travel_groups": "Travel groups",
    "friends": "Friends",
    "unknown": "Not stated",
}

EVIDENCE_TYPES = {
    "first_hand_experience": "First-hand experience",
    "commenter_experience": "Commenter / second-hand experience",
    "advice": "Advice",
    "opinion": "Opinion",
    "product_documentation": "Product documentation",
    "secondary_research": "Secondary research",
    "unknown": "Unknown",
}

SOURCE_TYPES = {
    "forum_thread": "Public forum thread",
    "app_store_review": "App-store review feed",
    "product_documentation": "Product documentation",
    "secondary_research": "Secondary research",
    "news_article": "Public article",
    "blog": "Public blog",
    "public_url": "Public web page",
    "manual": "Manual submission",
}

METHODS = {
    # Apps
    "splitwise": ("Splitwise", "app", r"\bsplit\s?wise\b"),
    "splitwise_pay": ("Splitwise Pay", "app", r"\bsplitwise\s+pay\b"),
    "tricount": ("Tricount", "app", r"\btri\s?count\b"),
    "settleup": ("Settle Up", "app", r"\bsettle\s?up\s+app\b|\bsettleup\b"),
    "splid": ("Splid", "app", r"\bsplid\b"),
    "splitkaro": ("Splitkaro", "app", r"\bsplitkaro\b"),
    "venmo": ("Venmo", "app", r"\bvenmo\b"),
    "cash_app": ("Cash App", "app", r"\bcash\s?app\b"),
    "square_cash": ("Square Cash", "app", r"\bsquare\s+cash\b"),
    "paypal": ("PayPal", "app", r"\bpaypal\b"),
    "paytm": ("Paytm", "app", r"\bpaytm\b"),
    "google_pay": ("Google Pay / GPay", "app", r"\bgoogle\s?pay\b|\bgpay\b|\bgoogle\s+wallet\b"),
    "phonepe": ("PhonePe", "app", r"\bphone\s?pe\b"),
    "revolut": ("Revolut", "app", r"\brevolut\b"),
    "zelle": ("Zelle", "app", r"\bzelle\b"),
    "bunq": ("bunq", "app", r"\bbunq\b"),
    "walnut": ("Walnut", "app", r"\bwalnut\b"),
    "ynab": ("YNAB", "app", r"\bynab\b"),
    "copilot": ("Copilot Money", "app", r"\bcopilot\b"),
    "facebook_pay": ("Facebook Pay", "app", r"\bfacebook\s+pay\b"),
    # Payment rails / instruments
    "upi": ("UPI", "rail", r"\bupi\b"),
    "bank_transfer": ("Bank transfer / e-transfer", "rail", r"\bbank\s+transfer\b|\be-?transfer\b|\bwire\b|\bach\b|\bdirect\s+deposit\b"),
    "cash": ("Cash", "rail", r"\bcash\b"),
    "card": ("Card", "rail", r"\b(?:credit|debit)\s+card\b"),
    "cheque": ("Cheque", "rail", r"\bcheques?\b|\bpaper\s+checks?\b|\bbank\s+checks?\b|\b(?:writing|write|wrote)\s+(?:a\s+|them\s+|the\s+)?checks?\b"),
    "apple_pay": ("Apple Pay", "rail", r"\bapple\s+pay\b"),
    "pay_id": ("PayID / instant bank payment", "rail", r"\bpayid\b"),
    # Coordination / manual tracking
    "whatsapp": ("WhatsApp", "coordination", r"\bwhats\s?app\b"),
    "google_sheets": ("Google Sheets", "manual", r"\bgoogle\s+(?:doc\s+)?spread\s?sheets?\b|\bgoogle\s+sheet\b"),
    "excel": ("Excel", "manual", r"\bexcel\b"),
    "spreadsheet": ("Spreadsheet", "manual", r"\bspread\s?sheets?\b"),
    "email": ("Email", "coordination", r"\be-?mails?\b"),
    "trello": ("Trello", "manual", r"\btrello\b"),
    "paper": ("Paper / post-it notes", "manual", r"\bpost[- ]?it\b|\bpaper\b"),
    "group_chat": ("Group chat", "coordination", r"\bgroup\s+chat\b"),
    "phone_call": ("Phone call", "coordination", r"\bcall\s+them\b|\bphone\s+call\b"),
    "text_message": ("Text message", "coordination", r"\btext(?:ed|ing)?\s+(?:me|him|her|them|people)\b"),
    "meal_rotation": ("Taking turns paying", "manual", r"\btakes?\s+turns?\s+paying\b|\btake\s+turns\b|\bturns?\s+paying\b"),
}
METHOD_GROUPS = {
    "app": "Expense / payment apps",
    "rail": "Payment rails & instruments",
    "coordination": "Coordination channels",
    "manual": "Manual tracking & norms",
}

OPPORTUNITY_WEIGHTS = {
    "support": 0.20,
    "impact": 0.15,
    "relevance": 0.25,
    "evidence_quality": 0.20,
    "influenceability": 0.20,
}
OPPORTUNITY_WEIGHT_LABELS = {
    "support": "Distinct supporting experiences",
    "impact": "User impact",
    "relevance": "Relevance to seven-day full settlement",
    "evidence_quality": "Evidence quality",
    "influenceability": "Product influenceability (within constraints)",
}

# Product influenceability is a reasoned judgement under the fixed constraints,
# NOT a finding from the evidence.
INFLUENCEABILITY = {
    "incorrect_expense_records": (5, "Records, receipts and calculation transparency are directly within product control."),
    "product_friction": (5, "Workflow steps, clarity and hand-offs between recording and paying are directly within product control."),
    "convenience_and_fewer_transfers": (4, "Products can make net positions and settlement choices clearer without changing rails."),
    "disagreements": (4, "Clearer records and shared visibility can reduce avoidable disputes, though a product cannot force agreement."),
    "social_discomfort": (3, "Products can reduce ambiguity about what is owed, but cannot remove the social act of paying or asking."),
    "trust_and_accountability": (3, "Transparent history and settlement state can help, but enforcement and social pressure are out of scope."),
    "group_expectations": (2, "Norms are mostly social; products can only make existing arrangements more legible."),
    "forgetfulness": (2, "Direct reminders or nudges are prohibited, leaving only passive visibility or user-initiated checks."),
    "cash_flow_constraints": (1, "The product cannot change payment rails, provide credit or alter someone's income cycle."),
}

THEME_PATTERN_STORIES = {
    "social_discomfort": {
        "name": "The ask feels costlier than the wait",
        "description": "Experiences describe hesitation, embarrassment or fear of appearing petty when asking for repayment. Delayed or still-open balances appear alongside this discomfort, but the evidence does not establish that discomfort causes every delay.",
        "questions": [
            "How often does discomfort actually delay the ask past seven days?",
            "Is the barrier the social act of asking, or uncertainty about what is owed?",
            "Which relationships (friends, roommates, colleagues, couples) create the strongest hesitation?",
        ],
    },
    "cash_flow_constraints": {
        "name": "Repayment waits for the next inflow",
        "description": "Experiences link repayment timing to salary, payday, tight budgets or competing obligations. This is a timing mismatch, not evidence of unwillingness to pay.",
        "questions": [
            "How much of post-seven-day settlement is explained by pay cycles rather than intent?",
            "Do people communicate cash-flow constraints in advance, or discover them only when chasing?",
            "Which segments experience the sharpest mismatch between expense timing and payday?",
        ],
    },
    "forgetfulness": {
        "name": "Out of sight, out of balance",
        "description": "Experiences describe debts or settlement actions slipping out of view. The evidence often points to memory and visibility, not refusal to pay.",
        "questions": [
            "How long do balances remain forgotten before someone acts?",
            "Is forgetting triggered by the payer not recording, the debtor not checking, or the tool not surfacing the balance?",
            "What passive visibility (without automated nudges) would help people remember on their own?",
        ],
    },
    "disagreements": {
        "name": "Disputed shares stall closure",
        "description": "Experiences describe arguments or disputes about amounts, participation or fairness. Disagreement can block settlement even when money is available.",
        "questions": [
            "How often is a dispute about the amount versus who should pay or when?",
            "What evidence would parties accept as a shared source of truth?",
            "How many delayed balances are disputed rather than merely forgotten?",
        ],
    },
    "incorrect_expense_records": {
        "name": "The ledger is not trusted as a shared truth",
        "description": "Experiences describe wrong calculations, missing or late entries, thin detail or records that cannot answer 'what for?'. Record quality affects whether people can verify and act on a balance.",
        "questions": [
            "How often do record errors delay settlement past seven days?",
            "Do users want more itemisation, a calculation trail, or both?",
            "When records and real payments diverge, where does closure break down?",
        ],
    },
    "group_expectations": {
        "name": "Unspoken rules decide who pays and who chases",
        "description": "Experiences reference assumed routines, turn-taking, fixed settle days or fairness norms. These arrangements can create order, or hide who is responsible for closing a balance.",
        "questions": [
            "Which group norms accelerate settlement, and which merely postpone it?",
            "Who is expected to record, remind and absorb leftovers in each group?",
            "How are expectations set when a new member joins a group?",
        ],
    },
    "trust_and_accountability": {
        "name": "Low trust turns a balance into avoidance",
        "description": "Experiences describe reliability concerns, avoidance, non-payment or public shame. Some reports explicitly caution that non-payment is not always intentional.",
        "questions": [
            "How do users distinguish a forgotten debt from an unwilling debtor?",
            "What history or context would help without creating shame or surveillance?",
            "How common is permanent non-payment compared with slow payment?",
        ],
    },
    "convenience_and_fewer_transfers": {
        "name": "Small balances are batched, netted or absorbed",
        "description": "Experiences describe combining payments, simplifying debts, taking turns or avoiding transfers because the overhead feels larger than the balance. Convenience can speed closure or deliberately push it beyond seven days.",
        "questions": [
            "When does batching help closure versus intentionally delay it?",
            "Do users understand how simplified balances are calculated?",
            "At what balance size or group size does batching become the default?",
        ],
    },
    "product_friction": {
        "name": "The path from recorded expense to settled money breaks",
        "description": "Experiences describe manual entry, confusing workflows, paywalls, notification fatigue, payout delays or awkward hand-offs between the app and a payment rail.",
        "questions": [
            "Which friction points happen before payment versus after payment is sent?",
            "Are payout delays being mistaken for debtor delays?",
            "Which steps could be removed without adding reminders, incentives or payment-rail changes?",
        ],
    },
}

XML_PLACEHOLDER = None
