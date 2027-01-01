def build_editable_brief(result, original_request):
    confirmed = [x for x in result["requirements"] if x["status"] == "Confirmed"]
    unclear = [x for x in result["requirements"] if x["status"] == "Unclear"]
    missing = [x for x in result["requirements"] if x["status"] == "Missing"]
    lines = ["BRIEFREADY — DRAFT PROJECT BRIEF", "=" * 36, "",
      "PROJECT OVERVIEW",
      "This draft uses confirmed information only. Unclear and missing decisions remain subject to client confirmation.",
      "", "CONFIRMED REQUIREMENTS"]
    lines += [f"- {x['item']}: {x['detail']} [Evidence: “{x['evidence']}”]" for x in confirmed] or ["- No requirements safely confirmed."]
    lines += ["", "UNCLEAR REQUIREMENTS"]
    lines += [f"- {x['item']}: {x['detail']} [Original wording: “{x['evidence']}”] — To be confirmed." for x in unclear] or ["- None identified."]
    lines += ["", "MISSING DECISIONS"]
    lines += [f"- {x['item']}: To be confirmed with the client." for x in missing] or ["- None identified."]
    lines += ["", "DELIVERABLES CHECKLIST"] + [f"[ ] {x}" for x in result["checklist"]]
    lines += ["", "CLIENT CLARIFICATION QUESTIONS"] + [f"{i}. {q}" for i, q in enumerate(result["questions"], 1)]
    lines += ["", "ORIGINAL CLIENT REQUEST", original_request, "", "REVIEW NOTE",
      "This is a draft for human review. Confirm details with the client before treating them as agreed scope."]
    return "\\n".join(lines)
