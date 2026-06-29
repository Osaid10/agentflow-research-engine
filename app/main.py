import streamlit as st
from datetime import datetime

# ── Page config — must be first Streamlit call ──────────────────────────────
st.set_page_config(
    page_title="AgentFlow — Multi-Agent Research Engine",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Local imports ────────────────────────────────────────────────────────────
from app.ui import (
    inject_css,
    render_hero,
    render_sidebar,
    render_agent_cards,
    render_log_terminal,
    render_error_card,
    render_sources,
    render_critique,
)
from app.agents import run_research
from app.llm import check_connection

# ── Inject CSS immediately ───────────────────────────────────────────────────
inject_css()

# ── Constants ────────────────────────────────────────────────────────────────
EXAMPLE_TOPICS = [
    "The impact of large language models on software engineering jobs",
    "Quantum computing progress and commercial applications in 2024",
    "Regenerative agriculture and its role in climate change mitigation",
    "Current state of autonomous vehicle technology and safety challenges",
    "The rise of decentralized finance (DeFi) and its risks",
    "AI-powered drug discovery: breakthroughs and limitations",
]

AGENT_ORDER = ["planner", "researcher", "writer", "critic"]

NODE_TO_AGENT = {
    "planner":    "planner",
    "researcher": "researcher",
    "writer":     "writer",
    "critic":     "critic",
}


# ── Session state initialization ─────────────────────────────────────────────
def init_session_state():
    defaults = {
        "final_report":   "",
        "agent_logs":     [],
        "search_results": [],
        "critique":       "",
        "agent_statuses": {a: "idle" for a in AGENT_ORDER},
        "is_running":     False,
        "topic_input":    "",
        "run_complete":   False,
        "error_message":  "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def reset_run_state():
    st.session_state.final_report   = ""
    st.session_state.agent_logs     = []
    st.session_state.search_results = []
    st.session_state.critique       = ""
    st.session_state.agent_statuses = {a: "idle" for a in AGENT_ORDER}
    st.session_state.is_running     = False
    st.session_state.run_complete   = False
    st.session_state.error_message  = ""


init_session_state()


# ── Helper functions ─────────────────────────────────────────────────────────
def _timestamp() -> str:
    return datetime.now().strftime("%H:%M:%S")


def _render_report_section(
    report_md: str,
    search_results: list,
    critique: str,
    topic_str: str,
):
    """Render the final report card, sources, critique, and download button."""
    st.markdown("<div style='margin-top:28px;'></div>", unsafe_allow_html=True)
    st.markdown(
        '<div class="section-label">Research Report</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="report-card">', unsafe_allow_html=True)
    st.markdown(report_md, unsafe_allow_html=False)
    st.markdown("</div>", unsafe_allow_html=True)

    # Sources
    render_sources(search_results)

    # Critic evaluation
    render_critique(critique)

    # Download button
    st.markdown("<div style='margin-top:20px;'></div>", unsafe_allow_html=True)
    filename = topic_str[:40].replace(" ", "_").replace("/", "-") + "_report.md"
    st.download_button(
        label="⬇ Download Report (.md)",
        data=report_md.encode("utf-8"),
        file_name=filename,
        mime="text/markdown",
    )


def execute_research_pipeline(
    topic_str: str,
    cards_placeholder,
    log_placeholder,
    error_placeholder,
    report_placeholder,
):
    """Stream the LangGraph pipeline, updating UI placeholders live."""
    statuses = {a: "idle" for a in AGENT_ORDER}
    log_lines: list[str] = [
        f"[{_timestamp()}] 🚀 Starting AgentFlow pipeline for: \"{topic_str}\""
    ]

    def refresh_cards():
        with cards_placeholder.container():
            render_agent_cards(statuses)

    def refresh_log():
        with log_placeholder.container():
            render_log_terminal(log_lines)

    refresh_cards()
    refresh_log()

    try:
        for update in run_research(topic_str):
            # update is {node_name: {state_fields}}
            for node_name, node_state in update.items():
                agent_key = NODE_TO_AGENT.get(node_name)

                # Mark previous agents done, current as working
                if agent_key:
                    idx = AGENT_ORDER.index(agent_key)
                    for prev in AGENT_ORDER[:idx]:
                        statuses[prev] = "done"
                    statuses[agent_key] = "working"
                    refresh_cards()

                # Accumulate logs
                new_logs = node_state.get("agent_logs", [])
                for msg in new_logs:
                    log_lines.append(f"[{_timestamp()}] {msg}")
                refresh_log()

                # Mark agent done after its update arrives
                if agent_key:
                    statuses[agent_key] = "done"
                    refresh_cards()

                # Persist key state fields
                if node_state.get("search_results"):
                    st.session_state.search_results = node_state["search_results"]
                if node_state.get("final_report"):
                    st.session_state.final_report = node_state["final_report"]
                if node_state.get("critique"):
                    st.session_state.critique = node_state["critique"]

    except (ConnectionError, TimeoutError, RuntimeError) as e:
        log_lines.append(f"[{_timestamp()}] ❌ Error: {e}")
        refresh_log()
        st.session_state.error_message = str(e)
        with error_placeholder.container():
            render_error_card(str(e))
        st.session_state.is_running = False
        return

    except Exception as e:
        err_msg = f"Unexpected error: {type(e).__name__}: {e}"
        log_lines.append(f"[{_timestamp()}] ❌ {err_msg}")
        refresh_log()
        st.session_state.error_message = err_msg
        with error_placeholder.container():
            render_error_card(err_msg)
        st.session_state.is_running = False
        return

    # All agents done
    for a in AGENT_ORDER:
        statuses[a] = "done"
    st.session_state.agent_statuses = dict(statuses)
    log_lines.append(f"[{_timestamp()}] ✅ Pipeline complete — report ready.")
    st.session_state.agent_logs = log_lines
    refresh_cards()
    refresh_log()

    # Render final report
    if st.session_state.final_report:
        with report_placeholder.container():
            _render_report_section(
                st.session_state.final_report,
                st.session_state.search_results,
                st.session_state.critique,
                topic_str,
            )

    st.session_state.is_running   = False
    st.session_state.run_complete = True


# ── Sidebar ──────────────────────────────────────────────────────────────────
render_sidebar(EXAMPLE_TOPICS)

with st.sidebar:
    for topic_ex in EXAMPLE_TOPICS:
        if st.button(topic_ex, key=f"ex_{topic_ex[:20]}", use_container_width=True):
            st.session_state.topic_input = topic_ex
            reset_run_state()
            st.rerun()

    st.markdown(
        '<hr style="border-color:rgba(16,185,129,0.15); margin:16px 0;">',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div style="font-size:0.72rem; color:#4B5563; font-family:Inter,sans-serif; line-height:1.6;">'
        'Powered by <strong style="color:#6B7280;">LangGraph</strong> · '
        '<strong style="color:#6B7280;">Ollama</strong> · '
        '<strong style="color:#6B7280;">DuckDuckGo</strong><br>'
        'All processing is local — no cloud API required.'
        '</div>',
        unsafe_allow_html=True,
    )


# ── Main layout ───────────────────────────────────────────────────────────────
render_hero()

# Topic input
topic_value = st.session_state.get("topic_input", "")
topic = st.text_input(
    "Research Topic or Business Question",
    value=topic_value,
    placeholder="e.g. How will AI agents reshape enterprise software in the next 5 years?",
    key="topic_field",
)

col_btn, col_check, col_spacer = st.columns([1.4, 1.8, 6])

with col_btn:
    run_clicked = st.button("⚡ Run Research", type="primary", use_container_width=True)

with col_check:
    check_clicked = st.button("🔌 Check Ollama", use_container_width=True)

if check_clicked:
    with st.spinner("Checking Ollama connection…"):
        ok, msg = check_connection()
    if ok:
        st.success(f"Ollama is reachable — {msg}")
    else:
        st.error(f"Cannot reach Ollama: {msg}")

st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)

# Agent status cards
st.markdown(
    '<div class="section-label" style="margin-bottom:8px;">Agent Pipeline Status</div>',
    unsafe_allow_html=True,
)
cards_placeholder = st.empty()

with cards_placeholder.container():
    render_agent_cards(st.session_state.agent_statuses)

# Live log terminal
st.markdown(
    '<div class="section-label" style="margin-top:20px; margin-bottom:6px;">Live Agent Log</div>',
    unsafe_allow_html=True,
)
log_placeholder = st.empty()

with log_placeholder.container():
    render_log_terminal(st.session_state.agent_logs)

# Error display
error_placeholder = st.empty()
if st.session_state.error_message:
    with error_placeholder.container():
        render_error_card(st.session_state.error_message)

# Report placeholder
report_placeholder = st.empty()

# ── Run trigger ───────────────────────────────────────────────────────────────
if run_clicked:
    raw_topic = topic.strip() if topic else ""
    if not raw_topic:
        st.warning("Please enter a research topic before running.")
    elif st.session_state.is_running:
        st.info("Pipeline is already running…")
    else:
        st.session_state.topic_input   = raw_topic
        reset_run_state()
        st.session_state.is_running    = True
        st.session_state.error_message = ""
        error_placeholder.empty()

        execute_research_pipeline(
            raw_topic,
            cards_placeholder,
            log_placeholder,
            error_placeholder,
            report_placeholder,
        )

# ── Persist completed report across reruns ────────────────────────────────────
elif st.session_state.run_complete and st.session_state.final_report:
    with report_placeholder.container():
        _render_report_section(
            st.session_state.final_report,
            st.session_state.search_results,
            st.session_state.critique,
            st.session_state.topic_input,
        )
