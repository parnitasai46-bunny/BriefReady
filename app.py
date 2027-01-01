import streamlit as st

from briefready.pipeline import analyse_request
from briefready.render import build_editable_brief


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="BriefReady | Project Brief Review",
    page_icon="BR",
    layout="wide",
)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("BriefReady")
st.subheader("From vague project requests to clear, actionable briefs.")

st.markdown(
    """
    Transform incomplete project requests into structured,
    evidence-grounded briefs.

    **Our principle: Never turn an assumption into a confirmed requirement.**
    """
)

st.divider()

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.header("Analysis settings")

    st.caption("Choose how requirements should be analysed.")

    use_ai = st.toggle(
        "Enable local AI (Ollama)",
        value=False,
    )

    model = "qwen2.5:3b"

    if use_ai:

        model = st.text_input(
            "Ollama model",
            value="qwen2.5:3b",
        )

        st.warning(
            "Requires Ollama running on the same machine."
        )

    else:

        st.info(
            "Using the built-in Python evidence analysis engine."
        )

    st.divider()

    st.caption(
        "BriefReady does not permanently store project requests."
    )


# --------------------------------------------------
# PROJECT REQUEST INPUT
# --------------------------------------------------

st.header("1. Project request")

example = (
    "Build a modern website quickly for my bakery. "
    "It should showcase our products and allow customers "
    "to contact us."
)

request_text = st.text_area(
    "Paste the client's original project request",
    value=example,
    height=160,
    placeholder="Describe the client's project requirements...",
)

analyse_button = st.button(
    "Analyse project request",
    type="primary",
    use_container_width=True,
)


# --------------------------------------------------
# ANALYSIS
# --------------------------------------------------

if analyse_button:

    if len(request_text.strip()) < 10:

        st.error("Please provide a more detailed project request.")

    else:

        with st.spinner("Analysing project requirements..."):

            try:

                result = analyse_request(
                    request_text.strip(),
                    use_ai,
                    model.strip(),
                )

                # Reset previous generated content when a new request is analysed
                for key in list(st.session_state.keys()):
                    if key == "brief_edit" or key.startswith("check_"):
                        del st.session_state[key]

                st.session_state.analysis_version = (
                    st.session_state.get("analysis_version", 0) + 1
                )

                st.session_state.result = result
                st.session_state.source = request_text.strip()
                st.success("Project analysis completed.")

            except Exception as error:

                st.error(f"Analysis failed: {error}")


# --------------------------------------------------
# RESULTS
# --------------------------------------------------

if "result" in st.session_state:

    result = st.session_state.result

    requirements = result["requirements"]

    st.divider()

    st.header("2. Requirement analysis")

    st.caption(
        "Every requirement is classified according to "
        "the evidence available in the original request."
    )

    confirmed = [
        x for x in requirements
        if x["status"] == "Confirmed"
    ]

    unclear = [
        x for x in requirements
        if x["status"] == "Unclear"
    ]

    missing = [
        x for x in requirements
        if x["status"] == "Missing"
    ]

    col1, col2, col3 = st.columns(3)

    col1.metric("Confirmed", len(confirmed))
    col2.metric("Unclear", len(unclear))
    col3.metric("Missing", len(missing))

    st.divider()

    groups = [
        ("Confirmed", confirmed),
        ("Unclear", unclear),
        ("Missing", missing),
    ]

    tabs = st.tabs([
        f"{name} ({len(items)})"
        for name, items in groups
    ])

    for tab, (name, items) in zip(tabs, groups):

        with tab:

            if not items:

                st.info("No requirements in this category.")

            for item in items:

                with st.container(border=True):

                    st.markdown(f"**{item['item']}**")

                    st.write(item["detail"])

                    if item["evidence"]:

                        st.markdown(
                            f"> Original wording: "
                            f"\"{item['evidence']}\""
                        )

                    else:

                        st.caption(
                            "No supporting wording found in the request."
                        )

    # --------------------------------------------------
    # EDITABLE PROJECT BRIEF
    # --------------------------------------------------

    st.divider()

    st.header("3. Draft project brief")

    st.caption(
        "Review and edit the generated brief before sharing it."
    )

    draft = build_editable_brief(
        result,
        st.session_state.source,
    )

    edited = st.text_area(
        "Editable project brief",
        value=draft,
        height=350,
        key=f"brief_edit_{st.session_state.analysis_version}",
    )

    st.download_button(
        "Download project brief",
        data=edited,
        file_name="briefready_project_brief.txt",
        mime="text/plain",
        use_container_width=True,
    )

    # --------------------------------------------------
    # CHECKLIST AND QUESTIONS
    # --------------------------------------------------

    st.divider()

    left, right = st.columns(2)

    with left:

        st.header("4. Deliverables checklist")

        for index, item in enumerate(result["checklist"]):

            st.checkbox(
                item,
                key=f"check_{st.session_state.analysis_version}_{index}",
            )
    with right:

        st.header("5. Client clarification questions")

        if result["questions"]:

            for index, question in enumerate(
                result["questions"],
                1,
            ):

                st.markdown(
                    f"**{index}.** {question}"
                )

        else:

            st.success(
                "No additional clarification questions generated."
            )

    st.divider()

    st.caption(
        "BriefReady — Evidence first. Assumptions never become requirements."
    )