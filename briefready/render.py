def build_editable_brief(result, original_request):

    confirmed = [
        x for x in result["requirements"]
        if x["status"] == "Confirmed"
    ]

    unclear = [
        x for x in result["requirements"]
        if x["status"] == "Unclear"
    ]

    missing = [
        x for x in result["requirements"]
        if x["status"] == "Missing"
    ]

    lines = [
        "BRIEFREADY - DRAFT PROJECT BRIEF",
        "=" * 40,
        "",
        "PROJECT OVERVIEW",
        "",
        "This draft uses confirmed information only.",
        "Unclear and missing decisions require client confirmation.",
        "",
        "CONFIRMED REQUIREMENTS",
    ]

    if confirmed:
        for x in confirmed:
            lines.append(
                f"- {x['item']}: {x['detail']}"
            )
            lines.append(
                f"  Evidence: {x['evidence']}"
            )
    else:
        lines.append("- No requirements safely confirmed.")

    lines.extend([
        "",
        "UNCLEAR REQUIREMENTS",
    ])

    if unclear:
        for x in unclear:
            lines.append(
                f"- {x['item']}: {x['detail']}"
            )
            lines.append(
                f"  Original wording: {x['evidence']}"
            )
            lines.append(
                "  Status: To be confirmed."
            )
    else:
        lines.append("- None identified.")

    lines.extend([
        "",
        "MISSING DECISIONS",
    ])

    if missing:
        for x in missing:
            lines.append(
                f"- {x['item']}: To be confirmed with the client."
            )
    else:
        lines.append("- None identified.")

    lines.extend([
        "",
        "DELIVERABLES CHECKLIST",
    ])

    for item in result["checklist"]:
        lines.append(f"[ ] {item}")

    lines.extend([
        "",
        "CLIENT CLARIFICATION QUESTIONS",
    ])

    for i, question in enumerate(result["questions"], 1):
        lines.append(f"{i}. {question}")

    lines.extend([
        "",
        "ORIGINAL CLIENT REQUEST",
        original_request,
        "",
        "REVIEW NOTE",
        "This is a draft for human review.",
        "Confirm details with the client before treating them as agreed scope.",
    ])

    return "\n".join(lines)