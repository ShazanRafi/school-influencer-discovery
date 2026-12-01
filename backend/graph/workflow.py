from langgraph.graph import END, START, StateGraph

from backend.graph.nodes import (
    Analyzer,
    analyze_commenters,
    assemble_results,
    discover_posts,
    extract_commenters,
    rank_commenters,
    validate_phrase,
)
from backend.state import DiscoveryState


def build_workflow(analyzer: Analyzer | None = None):
    graph = StateGraph(DiscoveryState)
    graph.add_node("validate_phrase", validate_phrase)
    graph.add_node("discover_posts", discover_posts)
    graph.add_node("extract_commenters", extract_commenters)
    graph.add_node(
        "analyze_commenters",
        lambda state: analyze_commenters(state, analyzer),
    )
    graph.add_node("rank_commenters", rank_commenters)
    graph.add_node("assemble_results", assemble_results)

    graph.add_edge(START, "validate_phrase")
    graph.add_edge("validate_phrase", "discover_posts")
    graph.add_edge("discover_posts", "extract_commenters")
    graph.add_edge("extract_commenters", "analyze_commenters")
    graph.add_edge("analyze_commenters", "rank_commenters")
    graph.add_edge("rank_commenters", "assemble_results")
    graph.add_edge("assemble_results", END)
    return graph.compile()


def run_discovery(
    phrase: str,
    dataset: dict,
    analyzer: Analyzer | None = None,
) -> dict:
    workflow = build_workflow(analyzer)
    result = workflow.invoke(
        {
            "phrase": phrase,
            "dataset": dataset,
            "stages": [],
        }
    )
    return result["result"]
