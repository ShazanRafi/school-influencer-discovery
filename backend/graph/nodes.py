from __future__ import annotations

from collections.abc import Callable
from urllib.parse import urlparse

from backend.llm.analyzer import analyze_profile
from backend.schema import ProfileAssessment, SourceDataset
from backend.state import DiscoveryState

Analyzer = Callable[[dict], ProfileAssessment]
MAX_POSTS = 5


def validate_phrase(state: DiscoveryState) -> dict:
    phrase = " ".join(state["phrase"].split())
    if not phrase:
        raise ValueError("Enter a search phrase before starting discovery.")
    if len(phrase) > 160:
        raise ValueError("Search phrases must be 160 characters or fewer.")
    dataset = SourceDataset.model_validate(state["dataset"])
    if _normalize_phrase(dataset.source_phrase) != _normalize_phrase(phrase):
        raise ValueError(
            "The supplied dataset's source_phrase must match the phrase entered "
            "in the app. Supply data collected for this exact search phrase."
        )
    return {
        "phrase": phrase,
        "dataset": dataset.model_dump(mode="json"),
        "source_mode": dataset.source_mode,
        "stages": [*state.get("stages", []), "Phrase validated"],
    }


def discover_posts(state: DiscoveryState) -> dict:
    dataset = SourceDataset.model_validate(state["dataset"])
    posts = sorted(
        dataset.posts,
        key=lambda post: post.published_at,
        reverse=True,
    )[:MAX_POSTS]
    return {
        "posts": [post.model_dump(mode="json") for post in posts],
        "stages": [*state.get("stages", []), "Supplied posts selected"],
    }


def extract_commenters(state: DiscoveryState) -> dict:
    commenters: dict[str, dict] = {}
    for post in state["posts"]:
        for commenter in post["commenters"]:
            profile_url = commenter.get("profile_url")
            key = (
                _normalize_profile_url(profile_url)
                if profile_url
                else f"test:{commenter['test_person_id']}"
            )
            person = commenters.setdefault(
                key,
                {
                    "display_name": commenter["display_name"],
                    "profile_url": profile_url,
                    "test_person_id": commenter.get("test_person_id"),
                    "headlines": [],
                    "professional_contexts": [],
                    "commented_posts": [],
                },
            )
            _append_unique(person["headlines"], commenter.get("headline"))
            _append_unique(
                person["professional_contexts"],
                commenter.get("professional_context"),
            )
            person["commented_posts"].append(
                {
                    "post_url": post["post_url"],
                    "published_at": post["published_at"],
                    "snippet": post["snippet"],
                }
            )
    results = []
    for person in commenters.values():
        person["headline"] = " | ".join(person.pop("headlines"))
        person["professional_context"] = " | ".join(
            person.pop("professional_contexts")
        )
        person["post_urls"] = [post["post_url"] for post in person["commented_posts"]]
        results.append(person)
    return {
        "commenters": results,
        "stages": [*state.get("stages", []), "Commenters deduplicated and traced"],
    }


def analyze_commenters(
    state: DiscoveryState,
    analyzer: Analyzer | None = None,
) -> dict:
    analyze = analyzer or analyze_profile
    assessments = []
    for commenter in state["commenters"]:
        assessment = analyze(commenter)
        if not isinstance(assessment, ProfileAssessment):
            assessment = ProfileAssessment.model_validate(assessment)
        assessments.append(
            {
                **commenter,
                "relevance_score": assessment.relevance_score,
                "relevance_tier": assessment.relevance_tier,
                "matched_roles": assessment.matched_roles,
                "evidence": assessment.evidence,
                "explanation": assessment.explanation,
            }
        )
    return {
        "assessments": assessments,
        "stages": [*state.get("stages", []), "Professional context classified"],
    }


def rank_commenters(state: DiscoveryState) -> dict:
    ranked = sorted(
        state["assessments"],
        key=lambda person: (
            -person["relevance_score"],
            -len(person["commented_posts"]),
            person["display_name"].casefold(),
        ),
    )
    for rank, person in enumerate(ranked, start=1):
        person["rank"] = rank
    return {
        "ranked_results": ranked,
        "stages": [*state.get("stages", []), "Commenters ranked"],
    }


def assemble_results(state: DiscoveryState) -> dict:
    source_description = SourceDataset.model_validate(
        state["dataset"]
    ).source_description
    return {
        "result": {
            "phrase": state["phrase"],
            "source_mode": state["source_mode"],
            "source_description": source_description,
            "posts": state["posts"],
            "commenters": state["ranked_results"],
            "post_count": len(state["posts"]),
            "commenter_count": len(state["ranked_results"]),
            "notice": (
                "Synthetic test data - not real LinkedIn content or real people."
                if state["source_mode"] == "synthetic_test"
                else "User-supplied data; accuracy and authorization depend on the source."
            ),
        },
        "stages": [*state.get("stages", []), "Results assembled"],
    }


def _normalize_phrase(value: str) -> str:
    return " ".join(value.casefold().split())


def _normalize_profile_url(value: str) -> str:
    parsed = urlparse(value)
    return f"https://www.linkedin.com{parsed.path.rstrip('/').casefold()}"


def _append_unique(values: list[str], value: str | None) -> None:
    if value and value not in values:
        values.append(value)
