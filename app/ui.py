"""
ui.py — AgentFlow design system.
Accent: Emerald #10B981  |  Surface: #111111  |  BG: #0A0A0A
"""
import streamlit as st

# ── Tokens ──────────────────────────────────────────────────────────────────
BG      = "#0A0A0A"
SURFACE = "#111111"
BORDER  = "#1E1E1E"
ACCENT  = "#10B981"
TEXT    = "#F5F5F5"
MUTED   = "#6B7280"
DANGER  = "#EF4444"

AGENT_META = {
    "planner":    {"label": "Planner",    "icon": "◈"},
    "researcher": {"label": "Researcher", "icon": "◎"},
    "writer":     {"label": "Writer",     "icon": "◉"},
    "critic":     {"label": "Critic",     "icon": "◆"},
}


def inject_css() -> None:
    st.markdown(f"""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
<style>
/* ── RESET ── */
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

/* ── BASE ── */
.stApp, html, body {{
    background: {BG} !important;
    color: {TEXT} !important;
    font-family: 'Inter', -apple-system, sans-serif !important;
}}

/* ── HIDE STREAMLIT CHROME ── */
#MainMenu, footer, header,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
.stDeployButton {{ display: none !important; }}

/* ── MAIN CONTAINER ── */
[data-testid="stAppViewContainer"] {{ background: {BG} !important; }}
[data-testid="stMainBlockContainer"] {{
    background: {BG} !important;
    padding: 2rem 2.5rem !important;
    max-width: 980px !important;
}}

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {{
    background: {SURFACE} !important;
    border-right: 1px solid {BORDER} !important;
}}
[data-testid="stSidebar"] > div {{ padding-top: 0 !important; }}
[data-testid="stSidebarContent"] {{
    background: {SURFACE} !important;
    padding: 1.5rem 1rem !important;
}}

/* ── ALL TEXT ── */
p, span, label, div, li, h1, h2, h3, h4, h5, h6 {{
    color: {TEXT} !important;
    font-family: 'Inter', sans-serif !important;
}}
h1 {{ font-size: 1.5rem !important; font-weight: 600 !important; letter-spacing: -0.02em; }}

/* ── BUTTONS ── */
[data-testid="stButton"] > button {{
    background: transparent !important;
    border: 1px solid {BORDER} !important;
    color: {MUTED} !important;
    border-radius: 6px !important;
    font-size: 0.8rem !important;
    font-family: 'Inter', sans-serif !important;
    transition: border-color 0.15s, color 0.15s !important;
    box-shadow: none !important;
    width: 100% !important;
    text-align: left !important;
}}
[data-testid="stButton"] > button:hover {{
    border-color: {ACCENT} !important;
    color: {TEXT} !important;
    background: rgba(16,185,129,0.05) !important;
}}
[data-testid="baseButton-primary"] {{
    background: {ACCENT} !important;
    border-color: {ACCENT} !important;
    color: #fff !important;
    text-align: center !important;
}}
[data-testid="baseButton-primary"]:hover {{
    background: #0ea570 !important;
    border-color: #0ea570 !important;
    color: #fff !important;
}}

/* ── TEXT INPUT ── */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {{
    background: {SURFACE} !important;
    border: 1px solid {BORDER} !important;
    border-radius: 6px !important;
    color: {TEXT} !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.9rem !important;
}}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {{
    border-color: {ACCENT} !important;
    box-shadow: 0 0 0 1px {ACCENT}22 !important;
    outline: none !important;
}}
[data-testid="stTextInput"] label,
[data-testid="stTextArea"] label {{
    color: {MUTED} !important;
    font-size: 0.78rem !important;
    font-weight: 400 !important;
}}

/* ── DOWNLOAD BUTTON ── */
[data-testid="stDownloadButton"] button {{
    background: transparent !important;
    border: 1px solid {ACCENT} !important;
    color: {ACCENT} !important;
    border-radius: 6px !important;
    font-size: 0.82rem !important;
}}
[data-testid="stDownloadButton"] button:hover {{
    background: rgba(16,185,129,0.08) !important;
}}

/* ── ALERTS ── */
[data-testid="stAlert"],
.stSuccess, .stError, .stWarning, .stInfo,
[class*="stAlert"] {{
    background: {SURFACE} !important;
    border: 1px solid {BORDER} !important;
    border-radius: 8px !important;
    color: {TEXT} !important;
}}
[data-testid="stAlert"] * {{ color: {TEXT} !important; }}
[data-testid="stAlert"] svg {{ display: none !important; }}

/* ── SPINNER ── */
.stSpinner > div {{ border-top-color: {ACCENT} !important; }}
[data-testid="stSpinner"] {{ color: {MUTED} !important; font-size: 0.82rem !important; }}

/* ── COLUMNS ── */
[data-testid="column"] {{ background: transparent !important; }}
.stMarkdown, .element-container {{ background: transparent !important; }}

/* ── SCROLLBAR ── */
::-webkit-scrollbar {{ width: 4px; height: 4px; }}
::-webkit-scrollbar-track {{ background: {BG}; }}
::-webkit-scrollbar-thumb {{ background: {BORDER}; border-radius: 4px; }}
::-webkit-scrollbar-thumb:hover {{ background: {MUTED}; }}

/* ── HR ── */
hr {{ border: none !important; border-top: 1px solid {BORDER} !important; margin: 1rem 0 !important; }}

/* ── SECTION LABEL ── */
.section-label {{
    font-size: 0.7rem !important;
    color: {MUTED} !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
    font-weight: 500 !important;
}}

/* ── REPORT CARD ── */
.report-card {{
    background: {SURFACE} !important;
    border: 1px solid {BORDER} !important;
    border-radius: 8px !important;
    padding: 1.5rem !important;
    margin-top: 0.5rem !important;
}}
.report-card * {{ color: {TEXT} !important; }}
.report-card h1, .report-card h2, .report-card h3 {{
    color: {TEXT} !important;
    font-weight: 600 !important;
    margin: 1rem 0 0.4rem !important;
    border: none !important;
}}
.report-card p {{ line-height: 1.65 !important; margin-bottom: 0.75rem !important; }}
.report-card li {{ margin-bottom: 0.3rem !important; line-height: 1.6 !important; }}
.report-card code {{
    background: {BG} !important;
    border: 1px solid {BORDER} !important;
    border-radius: 3px !important;
    padding: 1px 5px !important;
    font-size: 0.82em !important;
}}
</style>
""", unsafe_allow_html=True)


# ── HTML components ──────────────────────────────────────────────────────────

def render_hero() -> None:
    st.markdown(f"""
<div style="padding-bottom: 1.5rem; border-bottom: 1px solid {BORDER}; margin-bottom: 1.5rem;">
  <div style="font-size: 1.5rem; font-weight: 600; color: {TEXT}; letter-spacing: -0.02em;">AgentFlow</div>
  <div style="font-size: 0.8rem; color: {MUTED}; margin-top: 3px;">
    Multi-agent research engine &middot; LangGraph + Ollama + DuckDuckGo
  </div>
</div>""", unsafe_allow_html=True)


def render_sidebar(example_topics: list) -> None:
    with st.sidebar:
        st.markdown(f"""
<div style="padding: 1.25rem 0 1rem; border-bottom: 1px solid {BORDER}; margin-bottom: 1rem;">
  <div style="font-size: 1.1rem; font-weight: 600; color: {TEXT};">AgentFlow</div>
  <div style="font-size: 0.72rem; color: {MUTED}; margin-top: 2px;">4-agent research pipeline</div>
</div>

<div style="font-size: 0.7rem; color: {MUTED}; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 0.6rem;">
  Example Topics
</div>""", unsafe_allow_html=True)


def render_agent_cards(statuses: dict) -> None:
    cols = st.columns(4)
    order = ["planner", "researcher", "writer", "critic"]
    for col, key in zip(cols, order):
        meta   = AGENT_META[key]
        status = statuses.get(key, "idle")
        if status == "done":
            icon_color = ACCENT
            dot = f'<span style="color:{ACCENT}; font-size:0.6rem;">●</span>'
        elif status == "working":
            icon_color = "#F59E0B"
            dot = f'<span style="color:#F59E0B; font-size:0.6rem; animation: pulse 1s infinite;">●</span>'
        else:
            icon_color = BORDER
            dot = f'<span style="color:{BORDER}; font-size:0.6rem;">●</span>'

        with col:
            st.markdown(f"""
<div style="background:{SURFACE}; border:1px solid {BORDER}; border-radius:8px;
            padding:12px 14px; text-align:center;">
  <div style="font-size:1.1rem; color:{icon_color}; margin-bottom:4px;">{meta['icon']}</div>
  <div style="font-size:0.75rem; font-weight:500; color:{TEXT}; margin-bottom:4px;">{meta['label']}</div>
  <div style="font-size:0.65rem; color:{MUTED}; display:flex; align-items:center; justify-content:center; gap:4px;">
    {dot} {status}
  </div>
</div>""", unsafe_allow_html=True)


def render_log_terminal(log_lines: list) -> None:
    if not log_lines:
        content = f'<span style="color:{MUTED};">Waiting for pipeline to start…</span>'
    else:
        import html
        content = "<br>".join(html.escape(l) for l in log_lines[-40:])

    st.markdown(f"""
<div style="background:#0D0D0D; border:1px solid {BORDER}; border-radius:8px;
            padding:14px 16px; font-family:'Courier New',monospace; font-size:0.76rem;
            color:#9CA3AF; line-height:1.6; max-height:240px; overflow-y:auto;">
  {content}
</div>""", unsafe_allow_html=True)


def render_error_card(msg: str) -> None:
    import html
    st.markdown(f"""
<div style="background:{SURFACE}; border:1px solid {DANGER}33; border-radius:8px;
            padding:12px 14px; font-size:0.82rem; color:{DANGER}; margin-top:8px;">
  {html.escape(msg)}
</div>""", unsafe_allow_html=True)


def render_sources(search_results: list) -> None:
    if not search_results:
        return
    all_sources = []
    for sr in search_results:
        for r in sr.get("results", []):
            if r.get("url") and r["url"] not in [s["url"] for s in all_sources]:
                all_sources.append(r)
    if not all_sources:
        return

    st.markdown(f"""
<div style="margin-top:1.5rem; margin-bottom:0.5rem;">
  <div style="font-size:0.7rem; color:{MUTED}; text-transform:uppercase; letter-spacing:0.06em; margin-bottom:0.6rem;">
    Sources
  </div>
  {''.join(
    f'<a href="{s.get("url","")}" target="_blank" style="display:inline-block; background:{SURFACE}; border:1px solid {BORDER}; border-radius:4px; padding:3px 8px; font-size:0.72rem; color:{MUTED}; text-decoration:none; margin:2px 3px 2px 0;">{s.get("title","Source")[:50]}</a>'
    for s in all_sources[:8]
  )}
</div>""", unsafe_allow_html=True)


def render_critique(critique: str) -> None:
    if not critique:
        return
    import html
    approved = "APPROVED" in critique.upper()
    color = ACCENT if approved else "#F59E0B"
    label = "Approved" if approved else "Revised"
    st.markdown(f"""
<div style="margin-top:1rem; font-size:0.78rem; color:{MUTED};">
  <span style="color:{color};">● {label}</span>
  &nbsp;·&nbsp; {html.escape(critique[:180])}{'…' if len(critique) > 180 else ''}
</div>""", unsafe_allow_html=True)
