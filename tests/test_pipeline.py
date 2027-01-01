from briefready.pipeline import analyse_request
from briefready.render import build_editable_brief

def test_missing_fields():
    r = analyse_request("Build a website for a bakery.", use_ai=False)
    assert any(x["status"] == "Missing" for x in r["requirements"])

def test_evidence_is_source_text():
    text = "Build a website for my bakery and showcase our products."
    r = analyse_request(text, use_ai=False)
    for x in r["requirements"]:
        if x["status"] == "Confirmed":
            assert x["evidence"] in text

def test_brief_sections():
    text = "Build a website for my bakery."
    r = analyse_request(text, use_ai=False)
    brief = build_editable_brief(r, text)
    assert "CONFIRMED REQUIREMENTS" in brief
    assert "MISSING DECISIONS" in brief
    assert "ORIGINAL CLIENT REQUEST" in brief
