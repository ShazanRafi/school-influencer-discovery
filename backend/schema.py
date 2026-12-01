from __future__ import annotations

from datetime import date
from typing import Literal
from urllib.parse import urlparse

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

SourceMode = Literal["user_supplied", "licensed_provider", "synthetic_test"]


class CommenterRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    display_name: str = Field(min_length=1, max_length=160)
    profile_url: str | None = None
    headline: str | None = Field(default=None, max_length=500)
    professional_context: str | None = Field(default=None, max_length=4000)
    test_person_id: str | None = Field(default=None, max_length=80)

    @field_validator("profile_url")
    @classmethod
    def valid_profile_url(cls, value: str | None) -> str | None:
        if value is None:
            return None
        parsed = urlparse(value)
        if parsed.scheme != "https" or parsed.hostname not in {
            "linkedin.com",
            "www.linkedin.com",
        }:
            raise ValueError("Profile URLs must be HTTPS linkedin.com URLs.")
        if not parsed.path.startswith("/in/"):
            raise ValueError("Commenter profile URLs must use a LinkedIn /in/ path.")
        return value


class PostRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    post_url: str = Field(min_length=1, max_length=2048)
    author: str = Field(min_length=1, max_length=200)
    published_at: date
    snippet: str = Field(min_length=1, max_length=1200)
    commenters: list[CommenterRecord] = Field(default_factory=list, max_length=5000)

    @field_validator("post_url")
    @classmethod
    def valid_post_url(cls, value: str) -> str:
        parsed = urlparse(value)
        if parsed.scheme != "https" or not parsed.hostname:
            raise ValueError("Post URLs must be absolute HTTPS URLs.")
        return value


class SourceDataset(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_mode: SourceMode
    source_phrase: str = Field(min_length=1, max_length=160)
    source_description: str = Field(min_length=1, max_length=500)
    posts: list[PostRecord] = Field(min_length=1, max_length=500)

    @model_validator(mode="after")
    def validate_source_records(self) -> SourceDataset:
        seen_posts: set[str] = set()
        for post in self.posts:
            normalized_url = post.post_url.rstrip("/").casefold()
            if normalized_url in seen_posts:
                raise ValueError("A source dataset must not contain duplicate post URLs.")
            seen_posts.add(normalized_url)

            if self.source_mode == "synthetic_test":
                if urlparse(post.post_url).hostname not in {
                    "example.com",
                    "example.org",
                    "example.net",
                }:
                    raise ValueError(
                        "Synthetic test post URLs must use a reserved example domain."
                    )
                if not post.author.startswith("TEST "):
                    raise ValueError(
                        "Synthetic test post authors must be clearly labeled TEST."
                    )
                if any(commenter.profile_url for commenter in post.commenters):
                    raise ValueError(
                        "Synthetic test contacts must not include profile URLs."
                    )
                if any(
                    not commenter.display_name.startswith("TEST ")
                    or not commenter.test_person_id
                    or not commenter.test_person_id.startswith("TEST-")
                    for commenter in post.commenters
                ):
                    raise ValueError(
                        "Synthetic contacts must be labeled TEST and use a TEST- ID."
                    )
                continue

            if not _is_linkedin_host(urlparse(post.post_url).hostname):
                raise ValueError(
                    "User-supplied and licensed-provider post URLs must point to LinkedIn."
                )
            for commenter in post.commenters:
                if commenter.profile_url is None:
                    raise ValueError(
                        "Every real commenter record needs its LinkedIn /in/ profile URL."
                    )
                if commenter.test_person_id is not None:
                    raise ValueError(
                        "test_person_id is reserved for the synthetic test dataset."
                    )
        return self


class ProfileAssessment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    relevance_score: int = Field(ge=0, le=100)
    relevance_tier: Literal["high", "medium", "low"]
    matched_roles: list[str] = Field(max_length=8)
    evidence: list[str] = Field(min_length=1, max_length=6)
    explanation: str = Field(min_length=1, max_length=900)

    @model_validator(mode="after")
    def tier_matches_score(self) -> ProfileAssessment:
        expected = (
            "high"
            if self.relevance_score >= 70
            else "medium"
            if self.relevance_score >= 40
            else "low"
        )
        if self.relevance_tier != expected:
            raise ValueError(
                "relevance_tier must be high (70-100), medium (40-69), or low (0-39)."
            )
        return self


def _is_linkedin_host(hostname: str | None) -> bool:
    return hostname is not None and (
        hostname == "linkedin.com" or hostname.endswith(".linkedin.com")
    )
