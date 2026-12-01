from typing import TypedDict


class DiscoveryState(TypedDict, total=False):
    phrase: str
    dataset: dict
    source_mode: str
    posts: list[dict]
    commenters: list[dict]
    assessments: list[dict]
    ranked_results: list[dict]
    result: dict
    stages: list[str]
