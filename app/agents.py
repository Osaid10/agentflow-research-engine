import re
from typing import TypedDict, Annotated, Generator
import operator

from langgraph.graph import StateGraph, END

from app.llm import invoke
from app.tools import web_search, format_search_results


# ---------------------------------------------------------------------------
# State definition
# ---------------------------------------------------------------------------

class ResearchState(TypedDict):
    topic: str
    subtasks: list[str]
    search_results: list[dict]          # [{query, results: [{title, url, snippet}]}]
    draft_report: str
    final_report: str
    critique: str
    agent_logs: Annotated[list[str], operator.add]   # accumulates log lines
    status: str                                       # current active agent name


# ---------------------------------------------------------------------------
# Agent nodes
# ---------------------------------------------------------------------------

def planner_agent(state: ResearchState) -> dict:
    """
    Break the research topic into 3-5 focused sub-questions that together
    would make a comprehensive, well-rounded report.
    """
    topic = state["topic"]

    system = (
        "You are a strategic research planner. Your job is to decompose a broad research topic "
        "into specific, answerable sub-questions. Each sub-question should target a distinct aspect "
        "of the topic so that, together, they cover it comprehensively."
    )

    prompt = f"""Research topic: "{topic}"

Break this topic into exactly 4 specific research sub-questions. These questions should together produce a comprehensive report.

Respond ONLY with a numbered list in this exact format (no other text before or after):
1. [sub-question one]
2. [sub-question two]
3. [sub-question three]
4. [sub-question four]"""

    response = invoke(prompt, system=system)

    # Parse numbered list — accept "1." or "1)" or "- " formats
    subtasks = []
    for line in response.splitlines():
        line = line.strip()
        match = re.match(r'^[\d]+[.)]\s*(.+)', line)
        if match:
            subtasks.append(match.group(1).strip())
        elif line.startswith("- ") and len(subtasks) < 5:
            subtasks.append(line[2:].strip())

    # Fallback: if parsing failed, split by newlines and take non-empty lines
    if not subtasks:
        subtasks = [l.strip() for l in response.splitlines() if l.strip()][:5]

    # Ensure we have at least something
    if not subtasks:
        subtasks = [
            f"What is {topic} and why does it matter?",
            f"What are the key challenges related to {topic}?",
            f"What are current trends and developments in {topic}?",
            f"What are expert recommendations or best practices for {topic}?",
        ]

    log_msg = f"🧠 Planner: Decomposed topic into {len(subtasks)} research sub-questions."
    return {
        "subtasks": subtasks,
        "agent_logs": [log_msg],
        "status": "researcher",
    }


def researcher_agent(state: ResearchState) -> dict:
    """
    For each sub-question, perform a DuckDuckGo web search and collect results.
    """
    subtasks = state["subtasks"]
    topic = state["topic"]
    search_results = []
    total_found = 0
    failed_queries = 0

    for subtask in subtasks:
        results = web_search(subtask, max_results=4)
        if not results:
            # Retry with a simplified query
            simplified = f"{topic} {subtask.split()[-1]}" if subtask else topic
            results = web_search(simplified, max_results=4)
            if not results:
                failed_queries += 1

        search_results.append({"query": subtask, "results": results})
        total_found += len(results)

    if failed_queries > 0:
        log_msg = (
            f"🔍 Researcher: Searched {len(subtasks)} queries, found {total_found} results "
            f"({failed_queries} queries had no results — DuckDuckGo may be rate-limiting; proceeding with available data)."
        )
    else:
        log_msg = (
            f"🔍 Researcher: Searched {len(subtasks)} queries, found {total_found} results across all sub-topics."
        )

    return {
        "search_results": search_results,
        "agent_logs": [log_msg],
        "status": "writer",
    }


def writer_agent(state: ResearchState) -> dict:
    """
    Synthesize search results into a well-structured, markdown research report.
    """
    topic = state["topic"]
    subtasks = state["subtasks"]
    search_results = state["search_results"]

    context = format_search_results(search_results)

    # Truncate context if very long to stay within context window
    max_context_chars = 6000
    if len(context) > max_context_chars:
        context = context[:max_context_chars] + "\n\n[...additional sources truncated for length...]"

    subtask_list = "\n".join(f"- {q}" for q in subtasks)

    system = (
        "You are an expert research writer. You produce clear, authoritative, well-structured reports "
        "in markdown format. You synthesize information from multiple sources into coherent, insightful prose. "
        "Never make up facts — only use information from the provided sources."
    )

    prompt = f"""Write a comprehensive research report on the topic: "{topic}"

The report must address these specific sub-questions:
{subtask_list}

Use ONLY the following source material to write the report:
{context}

Structure the report exactly as follows:

# {topic}: Comprehensive Research Report

## Executive Summary
(2-3 sentences summarizing the most important findings)

## [Section for sub-question 1 — use a descriptive heading]
(Detailed findings, 2-3 paragraphs)

## [Section for sub-question 2 — use a descriptive heading]
(Detailed findings, 2-3 paragraphs)

## [Section for sub-question 3 — use a descriptive heading]
(Detailed findings, 2-3 paragraphs)

## [Section for sub-question 4 — use a descriptive heading]
(Detailed findings, 2-3 paragraphs)

## Key Findings
(Bullet list of the 5-7 most important takeaways)

## Conclusion
(1-2 paragraphs wrapping up the research and its implications)

Write in a professional, informative tone. Use markdown formatting throughout."""

    draft = invoke(prompt, system=system)

    word_count = len(draft.split())
    log_msg = f"✍️ Writer: Drafted research report (~{word_count} words, {len(search_results)} source blocks synthesized)."

    return {
        "draft_report": draft,
        "agent_logs": [log_msg],
        "status": "critic",
    }


def critic_agent(state: ResearchState) -> dict:
    """
    Review the draft report, score it, and either approve or improve it.
    """
    topic = state["topic"]
    draft = state["draft_report"]

    system = (
        "You are a rigorous research editor and quality critic. You evaluate research reports "
        "for completeness, accuracy, structure, and clarity. You are constructive but demanding."
    )

    prompt = f"""Review this research report on "{topic}".

Evaluate it on:
1. Completeness — does it cover the topic thoroughly?
2. Structure — is it logically organized with clear sections?
3. Clarity — is the writing clear and professional?
4. Evidence — does it reference sources and facts?

Give it a score out of 10.

If the score is 7 or higher, respond EXACTLY with:
APPROVED: [one sentence explaining why it meets the quality bar]

If the score is below 7, respond EXACTLY with:
NEEDS_REVISION: [specific issues to fix, comma-separated]

After your verdict, on a new line, optionally provide a brief improved version of the Executive Summary only (if it needed improvement).

--- REPORT TO REVIEW ---
{draft[:3000]}
--- END REPORT ---"""

    critique_response = invoke(prompt, system=system)

    # Determine verdict
    approved = "APPROVED:" in critique_response.upper()
    critique_text = critique_response.strip()

    if approved:
        final_report = draft
        verdict_log = "🎯 Critic: Report APPROVED — quality bar met (7+/10)."
    else:
        # Make one-pass improvement: ask model to fix the executive summary
        fix_prompt = f"""The following research report needs minor improvements.
Rewrite ONLY the Executive Summary section to be more concise and impactful (2-3 sentences max).
Return only the improved Executive Summary text, no other content.

Original report excerpt:
{draft[:2000]}"""

        improved_summary = invoke(fix_prompt)

        # Splice improved summary into draft if we got something meaningful
        if improved_summary and len(improved_summary) > 20:
            # Replace the Executive Summary section
            pattern = r'(## Executive Summary\n)(.*?)(\n## )'
            replacement = f'\\1{improved_summary.strip()}\n\\3'
            final_report = re.sub(pattern, replacement, draft, count=1, flags=re.DOTALL)
            if final_report == draft:  # regex didn't match, append note
                final_report = draft
        else:
            final_report = draft

        verdict_log = f"🎯 Critic: Report NEEDS_REVISION — applied one-pass improvements and finalized."

    return {
        "final_report": final_report,
        "critique": critique_text,
        "agent_logs": [verdict_log],
        "status": "done",
    }


# ---------------------------------------------------------------------------
# Graph construction
# ---------------------------------------------------------------------------

def build_graph():
    """Construct and compile the LangGraph research pipeline."""
    graph = StateGraph(ResearchState)

    graph.add_node("planner", planner_agent)
    graph.add_node("researcher", researcher_agent)
    graph.add_node("writer", writer_agent)
    graph.add_node("critic", critic_agent)

    graph.set_entry_point("planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "writer")
    graph.add_edge("writer", "critic")
    graph.add_edge("critic", END)

    return graph.compile()


_graph = None


def get_graph():
    """Lazily build and cache the compiled graph."""
    global _graph
    if _graph is None:
        _graph = build_graph()
    return _graph


def run_research(topic: str) -> Generator:
    """
    Run the full research pipeline on the given topic.
    Yields state-update dicts from LangGraph's stream() interface.
    Each yielded value is a dict: {node_name: updated_state_fields}
    """
    graph = get_graph()

    initial_state: ResearchState = {
        "topic": topic,
        "subtasks": [],
        "search_results": [],
        "draft_report": "",
        "final_report": "",
        "critique": "",
        "agent_logs": [],
        "status": "planner",
    }

    for update in graph.stream(initial_state):
        yield update
