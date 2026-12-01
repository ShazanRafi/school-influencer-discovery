import json
import csv
import io
import unittest
from pathlib import Path

from backend.exports import to_csv_bytes, to_json_bytes
from backend.graph.workflow import run_discovery
from backend.schema import ProfileAssessment, SourceDataset

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = PROJECT_ROOT / "data" / "test_dataset.json"


class DiscoveryPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))

    def test_synthetic_fixture_has_no_real_profile_links(self):
        dataset = SourceDataset.model_validate(self.dataset)
        self.assertEqual(dataset.source_mode, "synthetic_test")
        self.assertEqual(len(dataset.posts), 5)
        self.assertTrue(
            all(
                commenter.profile_url is None
                for post in dataset.posts
                for commenter in post.commenters
            )
        )

    def test_graph_deduplicates_and_preserves_every_post_trace(self):
        result = run_discovery(
            "K12 B2B Sales",
            self.dataset,
            analyzer=_test_classifier,
        )

        self.assertEqual(result["post_count"], 5)
        self.assertEqual(result["commenter_count"], 4)
        self.assertEqual(result["source_mode"], "synthetic_test")
        contact_a = next(
            person
            for person in result["commenters"]
            if person["test_person_id"] == "TEST-A"
        )
        self.assertEqual(len(contact_a["commented_posts"]), 3)
        self.assertEqual(contact_a["rank"], 1)
        self.assertEqual(
            [post["post_url"] for post in result["posts"]],
            [
                "https://example.com/test-posts/k12-sales-001",
                "https://example.com/test-posts/k12-sales-002",
                "https://example.com/test-posts/k12-sales-003",
                "https://example.com/test-posts/k12-sales-004",
                "https://example.com/test-posts/k12-sales-005",
            ],
        )

    def test_phrase_must_match_source_data(self):
        with self.assertRaisesRegex(ValueError, "source_phrase"):
            run_discovery(
                "Another phrase",
                self.dataset,
                analyzer=_test_classifier,
            )

    def test_selects_only_the_five_newest_posts(self):
        data = json.loads(json.dumps(self.dataset))
        data["posts"].append(
            {
                "post_url": "https://example.com/test-posts/old",
                "author": "TEST PUBLISHER OLD (synthetic; not a profile)",
                "published_at": "2020-01-01",
                "snippet": "Older synthetic test post.",
                "commenters": [],
            }
        )
        result = run_discovery(
            "K12 B2B Sales",
            data,
            analyzer=_test_classifier,
        )
        self.assertEqual(result["post_count"], 5)
        self.assertNotIn(
            "https://example.com/test-posts/old",
            [post["post_url"] for post in result["posts"]],
        )

    def test_exports_keep_commenter_to_post_traceability(self):
        result = run_discovery(
            "K12 B2B Sales",
            self.dataset,
            analyzer=_test_classifier,
        )
        rows = list(
            csv.DictReader(io.StringIO(to_csv_bytes(result).decode("utf-8-sig")))
        )
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(row["post_url"] for row in rows))
        self.assertTrue(all(row["source_mode"] == "synthetic_test" for row in rows))
        json_result = json.loads(to_json_bytes(result))
        self.assertEqual(json_result["commenters"][0]["commented_posts"][0]["post_url"],
                         rows[0]["post_url"])

    def test_real_source_requires_linkedin_urls_and_profile_links(self):
        data = json.loads(json.dumps(self.dataset))
        data["source_mode"] = "user_supplied"
        data["posts"][0]["post_url"] = "https://www.linkedin.com/posts/example/"
        data["posts"][0]["commenters"][0]["profile_url"] = None
        with self.assertRaisesRegex(ValueError, "profile URL"):
            SourceDataset.model_validate(data)


def _test_classifier(profile: dict) -> ProfileAssessment:
    person_id = profile["test_person_id"]
    score = {"TEST-A": 92, "TEST-C": 84, "TEST-B": 72, "TEST-D": 18}[person_id]
    return ProfileAssessment(
        relevance_score=score,
        relevance_tier="high" if score >= 70 else "medium" if score >= 40 else "low",
        matched_roles=["synthetic test classification"],
        evidence=["Synthetic test-only context; not an assessment of a real person."],
        explanation="Synthetic test output verifies graph wiring only.",
    )


if __name__ == "__main__":
    unittest.main()
