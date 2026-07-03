"""
LangGraph wiring for the research pipeline:

    researcher -> critic -> supervisor --revise--> (back to researcher)
                                        --approve-> writer -> END

This is what the sidebar's "Supervisor-Based Architecture" label refers
to. run_workflow(topic) is the single entry point app.py calls.
"""

from typing import TypedDict, Callable, Optional

from langgraph.graph import StateGraph, END

from agents.researcher import research_agent
from agents.critic import critic_agent
from agents.writer import writer_agent
from graph.supervisior import supervisor_decide


class ResearchState(TypedDict):
    topic: str
    notes: str
    critique: str
    final_report: str
    revisions: int


def _research_node(state: ResearchState) -> dict:
    return {"notes": research_agent(state["topic"])}


def _critic_node(state: ResearchState) -> dict:
    return {"critique": critic_agent(state["notes"])}


def _writer_node(state: ResearchState) -> dict:
    return {"final_report": writer_agent(state["notes"], state["critique"])}


def _bump_revisions(state: ResearchState) -> dict:
    return {"revisions": state.get("revisions", 0) + 1}


def _route_after_critic(state: ResearchState) -> str:
    return supervisor_decide(state)


def build_graph():
    graph = StateGraph(ResearchState)

    graph.add_node("researcher", _research_node)
    graph.add_node("critic", _critic_node)
    graph.add_node("bump_revisions", _bump_revisions)
    graph.add_node("writer", _writer_node)

    graph.set_entry_point("researcher")
    graph.add_edge("researcher", "critic")

    graph.add_conditional_edges(
        "critic",
        _route_after_critic,
        {
            "revise": "bump_revisions",
            "approve": "writer",
        },
    )
    graph.add_edge("bump_revisions", "researcher")
    graph.add_edge("writer", END)

    return graph.compile()


_compiled_graph = None


def run_workflow(topic: str, progress_callback: Optional[Callable[[str], None]] = None) -> dict:
    """
    Runs the full researcher -> critic -> supervisor -> writer pipeline.

    Returns {"topic", "notes", "critique", "final_report", "revisions"}.

    progress_callback(node_name) is optional, called after each node
    finishes, so a Streamlit UI can show live status (e.g. update a
    spinner's label or an st.status block).
    """
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()

    state: ResearchState = {
        "topic": topic,
        "notes": "",
        "critique": "",
        "final_report": "",
        "revisions": 0,
    }

    final_state = dict(state)
    for step in _compiled_graph.stream(state):
        for node_name, node_output in step.items():
            final_state.update(node_output)
            if progress_callback:
                progress_callback(node_name)

    return final_state
