import streamlit as st
from briefready.pipeline import analyse_request
from briefready.render import build_editable_brief

st.set_page_config(page_title="BriefReady | Project Brief Review", page_icon="🧭", layout="wide")
st.title("🧭 BriefReady")
st.caption("From vague project requests to clear, actionable briefs.")
st.markdown("Turn an incomplete client request into an evidence-grounded project brief. **Never treat an assumption as a confirmed requirement.**")

with st.sidebar:
    st.header("Analysis settings")
    use_ai = st.toggle("Use local AI (Ollama)", value=True)
    model = st.text_input("Ollama model", value="qwen2.5:3b")
    st.caption("No database or permanent request history is included.")

example = "Build a modern website quickly for my bakery. It should showcase our products and allow customers to contact us."
request_text = st.text_area("Paste the client's project request", value=example, height=160)
if st.button("Analyse request", type="primary"):
    if len(request_text.strip()) < 20:
        st.error("Please enter a little more detail.")
    else:
        with st.spinner("Reviewing requirements and checking evidence..."):
            st.session_state.result = analyse_request(request_text.strip(), use_ai, model.strip())
            st.session_state.source = request_text.strip()
            st.success("Analysis complete. Review the classifications.")

if "result" in st.session_state:
    result = st.session_state.result
    st.divider()
    st.subheader("1. Requirement review")
    st.info("Confirmed = explicitly supported. Unclear = mentioned but underspecified. Missing = not stated.")
    groups = [(n, [x for x in result["requirements"] if x["status"] == n]) for n in ("Confirmed", "Unclear", "Missing")]
    tabs = st.tabs([f"{n} ({len(xs)})" for n, xs in groups])
    for tab, (name, items) in zip(tabs, groups):
        with tab:
            if not items: st.write("No items in this category.")
            for x in items:
                with st.container(border=True):
                    st.markdown(f"**{x['item']}**")
                    st.write(x["detail"])
                    if x["evidence"]: st.markdown(f"> Original wording: “{x['evidence']}”")
                    else: st.caption("No supporting wording found in the request.")
    st.divider()
    st.subheader("2. Draft project brief")
    st.caption("Edit the draft before sharing it with the client.")
    draft = build_editable_brief(result, st.session_state.source)
    edited = st.text_area("Editable project brief", value=draft, height=350, key="brief_edit")
    st.markdown("**Copy-ready output**")
    st.code(edited, language=None)
    left, right = st.columns(2)
    with left:
        st.subheader("3. Deliverables checklist")
        for i, item in enumerate(result["checklist"]): st.checkbox(item, key=f"check_{i}")
    with right:
        st.subheader("4. Questions for the client")
        for i, q in enumerate(result["questions"], 1): st.markdown(f"{i}. {q}")
    st.download_button("Download brief (.txt)", edited, "briefready_project_brief.txt", "text/plain")
