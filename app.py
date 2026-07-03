import streamlit as st
from graph.workflow import run_workflow
from firebase_config import init_firebase, save_report, get_recent_reports
from login_ui import render_login
from pdf.report_generator import generate_pdf, get_shareable_image_link

# --------------------------------------------------
# Page Config
# --------------------------------------------------

st.set_page_config(
    page_title="ResearchPilot AI",
    page_icon="🤖",
    layout="wide"
)

# --------------------------------------------------
# Load CSS
# --------------------------------------------------

with open("styles/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# --------------------------------------------------
# Auth gate — stop here until the user is logged in
# --------------------------------------------------

if "user" not in st.session_state:
    render_login()
    st.stop()

# --------------------------------------------------
# Firebase
# --------------------------------------------------

try:
    db = init_firebase()
    firebase_connected = True
except Exception as e:
    db = None
    firebase_connected = False
    firebase_error = str(e)

# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:

    st.title("🤖 ResearchPilot AI")

    st.caption(f"Signed in as **{st.session_state.user['email']}**")
    if st.button("Log out"):
        del st.session_state["user"]
        st.rerun()

    st.markdown("---")

    from utils.helper import get_env

    for label, env_key in [
        ("OpenAI", "OPENAI_API_KEY"),
        ("Groq", "GROQ_API_KEY"),
        ("LangSmith", "LANGSMITH_API_KEY"),
        ("NVIDIA", "NVIDIA_API_KEY"),
    ]:
        try:
            get_env(env_key)
            st.success(f"🟢 {label} Connected")
        except ValueError:
            st.error(f"🔴 {label} Not Connected")

    if firebase_connected:
        st.success("🟢 Firebase Connected")
    else:
        st.error("🔴 Firebase Not Connected")
        with st.expander("Details"):
            st.caption(firebase_error)

    st.markdown("---")

    st.info("Supervisor-Based Architecture")

    # -----------------------------
    # Report History (from Firestore)
    # -----------------------------
    st.markdown("---")
    st.subheader("📜 Recent Reports")

    if firebase_connected:
        try:
            recent = get_recent_reports(db, limit=10)
            if not recent:
                st.caption("No reports saved yet.")
            else:
                for r in recent:
                    with st.expander(r.get("topic", "Untitled")):
                        st.markdown(r.get("final_report", ""))
        except Exception as e:
            st.caption(f"Couldn't load history: {e}")
    else:
        st.caption("Connect Firebase to see saved report history.")

# --------------------------------------------------
# Header
# --------------------------------------------------

st.markdown(
    """
<div class='main-title'>
ResearchPilot AI
</div>

<div class='sub-title'>
Supervisor-Based Multi-Agent Research Platform
</div>
""",
    unsafe_allow_html=True,
)

# --------------------------------------------------
# Agent Cards
# --------------------------------------------------

col1, col2 = st.columns(2)

with col1:
    st.markdown(
        """
<div class='card'>
<h3>🧠 Supervisor</h3>
Waiting...
</div>
""",
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        """
<div class='card'>
<h3>🔍 Researcher</h3>
Waiting...
</div>
""",
        unsafe_allow_html=True,
    )

col3, col4 = st.columns(2)

with col3:
    st.markdown(
        """
<div class='card'>
<h3>🧐 Critic</h3>
Waiting...
</div>
""",
        unsafe_allow_html=True,
    )

with col4:
    st.markdown(
        """
<div class='card'>
<h3>✍️ Writer</h3>
Waiting...
</div>
""",
        unsafe_allow_html=True,
    )

st.write("")

# --------------------------------------------------
# Topic Input
# --------------------------------------------------

topic = st.text_input(
    "Research Topic",
    placeholder="Example: AI Adoption in Indian Insurance Sector 2026"
)

# --------------------------------------------------
# Generate Report
# --------------------------------------------------

if st.button("🚀 Generate Report"):

    if topic.strip() == "":
        st.warning("Please enter a research topic.")

    else:

        # -----------------------------
        # Supervisor-driven pipeline (graph/workflow.py)
        # researcher -> critic -> supervisor -> (writer | researcher again)
        # -----------------------------

        status_labels = {
            "researcher": "🔍 Research Agent is researching...",
            "critic": "🧐 Critic Agent is reviewing...",
            "bump_revisions": "🧠 Supervisor requested another research pass...",
            "writer": "✍️ Writer Agent is writing the report...",
        }

        with st.spinner("🧠 Supervisor is orchestrating the agents..."):
            result = run_workflow(
                topic,
                progress_callback=lambda node: st.toast(status_labels.get(node, node)),
            )

        notes = result["notes"]
        critique = result["critique"]
        final_report = result["final_report"]

        if result.get("revisions", 0) > 0:
            st.info(f"🧠 Supervisor sent the research back for revision {result['revisions']} time(s) before approving it.")

        st.success("✅ Research Completed")
        with st.expander("📚 Research Notes", expanded=True):
            st.markdown(notes)

        st.success("✅ Critique Completed")
        with st.expander("🧐 Critique", expanded=True):
            st.markdown(critique)

        st.success("✅ Final Report Generated")
        with st.expander("📄 Final Report", expanded=True):
            st.markdown(final_report)

        # -----------------------------
        # Save to Firebase
        # -----------------------------

        if firebase_connected:
            try:
                save_report(db, topic, notes, critique, final_report)
                st.toast("Saved to Firebase ✅")
            except Exception as e:
                st.warning(f"Report generated, but saving to Firebase failed: {e}")
        else:
            st.info("Firebase isn't connected, so this report wasn't saved to history.")

        # -----------------------------
        # Export options
        # -----------------------------

        st.markdown("---")
        st.subheader("📤 Export")

        col_pdf, col_link = st.columns(2)

        with col_pdf:
            try:
                pdf_bytes = generate_pdf(topic, notes, critique, final_report)
                st.download_button(
                    "⬇️ Download PDF",
                    data=pdf_bytes,
                    file_name=f"{topic[:40].strip().replace(' ', '_')}_report.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )
            except Exception as e:
                st.warning(f"PDF export failed: {e}")

        with col_link:
            if st.button("🔗 Get shareable image link", use_container_width=True):
                try:
                    with st.spinner("Uploading to ImgBB..."):
                        url = get_shareable_image_link(topic, final_report)
                    st.success("Link ready:")
                    st.code(url)
                except Exception as e:
                    st.warning(f"Couldn't get a shareable link: {e}")
