import json, re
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

def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\\s+|\\n+", text.strip()) if s.strip()]

def add_missing(items):
    existing = {x["item"].casefold() for x in items}
    for field, question in FIELDS:
        if field.casefold() not in existing:
            items.append({"item": field, "status": "Missing", "detail": question, "evidence": ""})
    return items

def heuristic(text):
    rules = [
      ("Project type / goal", r"\\b(website|app|application|platform|system|software|tool|portal)\\b"),
      ("Audience / users", r"\\b(customers|users|clients|students|employees|visitors|audience)\\b"),
      ("Core functionality", r"\\b(showcase|display|allow|enable|manage|track|book|contact|sell|search|upload)\\b"),
      ("Timeline / deadline", r"\\b(by\\s+\\w+|within\\s+\\d+|deadline|asap|quickly|urgent|tomorrow|next week|days|weeks)\\b"),
      ("Budget", r"(\\$|₹|€|£|\\bbudget\\b|\\bcost\\b|\\bprice\\b)"),
      ("Content / materials", r"\\b(content|images|photos|text|materials|data)\\b"),
      ("Design / style", r"\\b(modern|minimal|professional|design|style|reference)\\b"),
      ("Responsibilities", r"\\b(provide|supplied by|responsible|we will|client will)\\b"),
      ("Acceptance criteria", r"\\b(acceptance|success criteria|approved|tested|performance)\\b"),
      ("Deliverables", r"\\b(deliverable|pages|features|documentation|source code|website|app)\\b"),
    ]
    ss, items = sentences(text), []
    for field, pattern in rules:
        hits = [s for s in ss if re.search(pattern, s, re.I)]
        if hits:
            ev = hits[0]
            vague = re.search(r"\\b(modern|quickly|asap|professional|soon|easy|user-friendly)\\b", ev, re.I)
            items.append({"item": field, "status": "Unclear" if vague else "Confirmed", "detail": ev, "evidence": ev})
    return add_missing(items)

def ollama(text, model):
    prompt = f'''Return only JSON with key "requirements". Each item: item, status (Confirmed or Unclear), detail, evidence.
Use exact evidence copied from the request. Never invent facts. Only Confirmed if the quote explicitly supports it.
Request: {text}'''
    r = httpx.post("http://localhost:11434/api/generate",
        json={"model": model, "prompt": prompt, "stream": False, "format": "json"}, timeout=90)
    r.raise_for_status()
    return json.loads(r.json()["response"]).get("requirements", [])

def verify(items, source):
    out = []
    for raw in items:
        ev = str(raw.get("evidence", "")).strip()
        found = bool(ev) and ev.casefold() in source.casefold()
        status = raw.get("status", "Unclear")
        if status not in ("Confirmed", "Unclear"): status = "Unclear"
        if status == "Confirmed" and not found: status = "Unclear"
        out.append({"item": str(raw.get("item", "Requirement"))[:120], "status": status,
                    "detail": str(raw.get("detail", ""))[:500], "evidence": ev if found else ""})
    return add_missing(out)

def analyse_request(text, use_ai=True, model="qwen2.5:3b"):
    items = None
    if use_ai and model:
        try: items = verify(ollama(text, model), text)
        except Exception: items = None
    if items is None: items = heuristic(text)
    checklist = [f"{'Confirm and deliver' if x['status']=='Confirmed' else 'Clarify before delivery'}: {x['item']} — {x['detail']}"
                 for x in items if x["status"] in ("Confirmed", "Unclear")]
    checklist += ["Agree on final scope and deliverables with the client.",
                  "Confirm timeline, responsibilities and acceptance criteria before work begins."]
    questions = []
    for x in items:
        if x["status"] == "Missing": questions.append(x["detail"])
        elif x["status"] == "Unclear": questions.append(f"Could you clarify: “{x['detail']}”?")
    return {"requirements": items, "checklist": list(dict.fromkeys(checklist)),
            "questions": list(dict.fromkeys(questions))}
