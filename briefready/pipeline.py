import re
import json
import httpx


FIELDS = [
    ("Project type / goal", "What is the project and its main goal?"),
    ("Audience / users", "Who will use or benefit from the project?"),
    ("Core functionality", "What must the product or service do?"),
    ("Deliverables", "What specific outputs must be delivered?"),
    ("Timeline / deadline", "When is it expected to be completed?"),
    ("Budget", "What budget or price range has been agreed?"),
    ("Content / materials", "Who supplies text, images, data or other materials?"),
    ("Design / style", "What design direction or references are required?"),
    ("Responsibilities", "Who is responsible for each task or approval?"),
    ("Acceptance criteria", "How will completion and success be evaluated?"),
]


VAGUE_WORDS = re.compile(
    r"\b(modern|quickly|asap|urgent|soon|easy|user-friendly|"
    r"affordable|high-quality|best|simple|professional)\b",
    re.IGNORECASE,
)


def sentences(text):
    return [
        s.strip()
        for s in re.split(r"(?<=[.!?])\s+|\n+", text.strip())
        if s.strip()
    ]


def make_requirement(item, status, detail, evidence=""):
    return {
        "item": item,
        "status": status,
        "detail": detail,
        "evidence": evidence,
    }


def extract_matches(text, pattern):
    """
    Return exact matching phrases from the original request.
    """
    return [
        match.group(0)
        for match in re.finditer(pattern, text, re.IGNORECASE)
    ]


def add_missing(items):
    """
    Add missing categories without duplicating categories
    that already have more specific sub-requirements.
    """

    existing = {
        item["item"].casefold()
        for item in items
    }

    for field, question in FIELDS:

        already_present = any(
            name == field.casefold()
            or name.startswith(field.casefold() + " —")
            for name in existing
        )

        if not already_present:
            items.append(
                make_requirement(
                    field,
                    "Missing",
                    question,
                    "",
                )
            )

    return items


def classify_vague(evidence):
    return bool(VAGUE_WORDS.search(evidence))


def heuristic(text):

    items = []

    # -------------------------------------------------
    # 1. PROJECT TYPE / GOAL
    # -------------------------------------------------

    project_pattern = (
        r"\b(?:website|web application|mobile app|"
        r"application|platform|system|software|tool|portal)\b"
    )

    project_matches = extract_matches(text, project_pattern)

    if project_matches:

        match = project_matches[0]

        # Preserve a small amount of surrounding context.
        sentence = next(
            s for s in sentences(text)
            if match.casefold() in s.casefold()
        )

        items.append(
            make_requirement(
                "Project type / goal",
                "Confirmed",
                f"The requested project is a {match}.",
                match,
            )
        )

    # -------------------------------------------------
    # 2. AUDIENCE / USERS
    # -------------------------------------------------

    audience_pattern = (
        r"\b(?:customers|users|clients|students|employees|"
        r"visitors|patients|members|teachers|parents)\b"
    )

    audiences = extract_matches(text, audience_pattern)

    if audiences:

        unique = list(dict.fromkeys(audiences))

        items.append(
            make_requirement(
                "Audience / users",
                "Confirmed",
                "Identified audience: " + ", ".join(unique) + ".",
                unique[0],
            )
        )

    # -------------------------------------------------
    # 3. CORE FUNCTIONALITY
    # -------------------------------------------------

    functionality_rules = [
        (
            "Core functionality — booking",
            r"\b(?:appointment booking|appointment bookings|"
            r"book appointments|book a slot|"
            r"online bookings|online reservations|"
            r"bookings|reservations|appointments)\b",
        ),
        (
            "Core functionality — customer contact",
            r"\b(?:allow|enable|let)\s+"
            r"(?:customers|users|clients|visitors)\s+"
            r"to\s+(?:contact|message|reach)\b",
        ),
        (
            "Core functionality — booking",
            r"\b(?:allow|enable|accept)?\s*"
            r"(?:online )?(?:bookings|reservations|appointments)\b",
        ),
        (
            "Core functionality — payments",
            r"\b(?:accept|process|support|enable|"
            r"make|receive|collect)\s+"
            r"(?:online )?payments\b",
        ),
        (
            "Core functionality — search",
            r"\b(?:search|find|filter)\s+"
            r"(?:products|items|records|information)\b",
        ),
        (
            "Core functionality — management",
            r"\b(?:manage|track|monitor|organise|organize)\s+"
            r"[\w ]{1,60}",
        ),
    ]

    for label, pattern in functionality_rules:

        matches = extract_matches(text, pattern)

        for match in matches:

            status = (
                "Unclear"
                if classify_vague(match)
                else "Confirmed"
            )

            items.append(
                make_requirement(
                    label,
                    status,
                    f"Requested functionality: {match}.",
                    match,
                )
            )

    # -------------------------------------------------
    # 4. DESIGN / STYLE
    # -------------------------------------------------

    design_pattern = (
        r"\b(?:modern|minimal|professional|"
        r"simple|elegant|colourful|colorful|"
        r"user-friendly|responsive)\b"
    )

    design_matches = extract_matches(text, design_pattern)

    if design_matches:

        for match in list(dict.fromkeys(design_matches)):

            items.append(
                make_requirement(
                    "Design / style",
                    "Unclear",
                    f"Design direction mentioned: {match}. "
                    "Ask the client for specific visual references "
                    "or design expectations.",
                    match,
                )
            )

    # -------------------------------------------------
    # 5. TIMELINE / DEADLINE
    # -------------------------------------------------

    timeline_pattern = (
        r"\b(?:quickly|asap|urgent|soon|tomorrow|"
        r"next week|next month|within\s+\d+\s+"
        r"(?:days?|weeks?|months?)|"
        r"by\s+(?:Monday|Tuesday|Wednesday|Thursday|"
        r"Friday|Saturday|Sunday|January|February|March|"
        r"April|May|June|July|August|September|October|"
        r"November|December))\b"
    )

    timeline_matches = extract_matches(text, timeline_pattern)

    if timeline_matches:

        for match in list(dict.fromkeys(timeline_matches)):

            vague = classify_vague(match)

            items.append(
                make_requirement(
                    "Timeline / deadline",
                    "Unclear" if vague else "Confirmed",
                    (
                        f"Timeline mentioned: {match}. "
                        "A specific date should be confirmed."
                        if vague
                        else f"Deadline information: {match}."
                    ),
                    match,
                )
            )

    # -------------------------------------------------
    # 6. BUDGET
    # -------------------------------------------------

    budget_pattern = (
        r"\bbudget\s*(?:is|of|:)?\s*"
        r"(?:₹|\$|€|£)?\s*\d[\d,]*(?:\.\d+)?"
        r"|(?:₹|\$|€|£)\s?\d[\d,]*(?:\.\d+)?"
        r"|\b(?:budget|cost|price range)\b"
    )
    budget_matches = extract_matches(text, budget_pattern)

    if budget_matches:

        for match in list(dict.fromkeys(budget_matches)):

            items.append(
                make_requirement(
                    "Budget",
                    "Unclear",
                    f"Budget information mentioned: {match}. "
                    "Confirm the agreed amount and currency.",
                    match,
                )
            )

    # -------------------------------------------------
    # 7. CONTENT / MATERIALS
    # -------------------------------------------------

    content_pattern = (
        r"\b(?:images|photos|photographs|text|"
        r"content|materials|data|videos|documents)\b"
    )

    content_matches = extract_matches(text, content_pattern)

    if content_matches:

        unique = list(dict.fromkeys(content_matches))

        items.append(
            make_requirement(
                "Content / materials",
                "Unclear",
                "Materials mentioned: " + ", ".join(unique)
                + ". Confirm who will provide them.",
                unique[0],
            )
        )

    # -------------------------------------------------
    # 8. RESPONSIBILITIES
    # -------------------------------------------------

    responsibility_pattern = (
        r"\b(?:client will|we will|"
        r"responsible for|provided by|"
        r"supplied by|developer will)\b"
    )

    responsibility_matches = extract_matches(
        text,
        responsibility_pattern,
    )

    if responsibility_matches:

        for match in list(dict.fromkeys(responsibility_matches)):

            items.append(
                make_requirement(
                    "Responsibilities",
                    "Unclear",
                    f"Responsibility statement: {match}. "
                    "Confirm the exact task ownership.",
                    match,
                )
            )

    # -------------------------------------------------
    # 9. ACCEPTANCE CRITERIA
    # -------------------------------------------------

    acceptance_pattern = (
        r"\b(?:acceptance criteria|success criteria|"
        r"performance requirements|testing requirements)\b"
    )

    acceptance_matches = extract_matches(
        text,
        acceptance_pattern,
    )

    if acceptance_matches:

        for match in list(dict.fromkeys(acceptance_matches)):

            items.append(
                make_requirement(
                    "Acceptance criteria",
                    "Unclear",
                    f"Evaluation criteria mentioned: {match}. "
                    "Confirm measurable completion conditions.",
                    match,
                )
            )

    # -------------------------------------------------
    # 10. DELIVERABLES
    # -------------------------------------------------

    deliverable_pattern = (
        r"\b(?:build|create|develop|design|deliver|"
        r"implement)\s+(?:a |an )?"
        r"(?:modern |simple |professional )?"
        r"(?:website|web application|mobile app|"
        r"application|platform|system|software)\b"
    )

    deliverable_matches = extract_matches(
        text,
        deliverable_pattern,
    )

    if deliverable_matches:

        for match in list(dict.fromkeys(deliverable_matches)):

            items.append(
                make_requirement(
                    "Deliverables",
                    "Unclear",
                    f"Requested output: {match}. "
                    "Confirm the exact scope, components "
                    "and final handover requirements.",
                    match,
                )
            )

    return add_missing(items)


def verify(items, source):

    output = []
    seen = set()

    for raw in items:

        item = str(
            raw.get("item", "Requirement")
        ).strip()[:120]

        if not item or item.casefold() in seen:
            continue

        seen.add(item.casefold())

        evidence = str(
            raw.get("evidence", "")
        ).strip()

        found = (
            bool(evidence)
            and evidence.casefold() in source.casefold()
        )

        status = raw.get("status", "Unclear")

        if status not in ("Confirmed", "Unclear", "Missing"):
            status = "Unclear"

        if status == "Confirmed" and not found:
            status = "Unclear"

        if status == "Missing":
            evidence = ""

        output.append(
            make_requirement(
                item,
                status,
                str(raw.get("detail", ""))[:500],
                evidence if found else "",
            )
        )

    return add_missing(output)


def ollama(text, model):

    prompt = f"""
Analyse this project request.

Return JSON with one key: requirements.

Each requirement must contain:
- item
- status: Confirmed or Unclear
- detail
- evidence

Rules:
1. Evidence must be copied exactly from the request.
2. Never invent requirements.
3. Use Unclear for vague or underspecified requirements.
4. Never mark Missing requirements as Confirmed.
5. Do not invent budgets, deadlines or deliverables.

Request:
{text}
"""

    response = httpx.post(
        "http://localhost:11434/api/generate",
        json={
            "model": model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
        },
        timeout=90,
    )

    response.raise_for_status()

    data = json.loads(response.json()["response"])

    return data.get("requirements", [])


def analyse_request(text, use_ai=True, model="qwen2.5:3b"):

    # Deterministic evidence-based extraction.
    items = heuristic(text)

    # Local AI is optional. It cannot override the
    # deterministic classifications or introduce
    # unsupported requirements.
    if use_ai and model:

        try:

            ai_items = verify(
                ollama(text, model),
                text,
            )

            existing = {
                item["item"].casefold()
                for item in items
            }

            for item in ai_items:

                if (
                    item["item"].casefold() not in existing
                    and item["status"] == "Confirmed"
                    and item["evidence"]
                ):

                    # Only accept AI additions that have
                    # exact evidence in the original request.
                    items.append(item)

        except Exception:
            pass

    items = verify(items, text)

    # -------------------------------------------------
    # DELIVERABLES CHECKLIST
    # -------------------------------------------------

    checklist = []

    for item in items:

        if item["status"] == "Confirmed":

            checklist.append(
                f"Confirm and deliver: {item['item']} - "
                f"{item['detail']}"
            )

        elif item["status"] == "Unclear":

            checklist.append(
                f"Clarify before delivery: {item['item']} - "
                f"{item['detail']}"
            )

    checklist.extend([
        "Agree on final scope and deliverables with the client.",
        "Confirm timeline, responsibilities and acceptance criteria before work begins.",
    ])

    # -------------------------------------------------
    # CLIENT CLARIFICATION QUESTIONS
    # -------------------------------------------------

    questions = []

    for item in items:

        if item["status"] == "Missing":

            questions.append(
                f"{item['item']}: {item['detail']}"
            )

        elif item["status"] == "Unclear":

            questions.append(
                f"Could you clarify the {item['item'].lower()}? "
                f"Original wording: {item['evidence']}"
            )

    return {
        "requirements": items,
        "checklist": list(dict.fromkeys(checklist)),
        "questions": list(dict.fromkeys(questions)),
    }