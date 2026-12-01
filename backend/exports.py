import csv
import io
import json


def to_json_bytes(result: dict) -> bytes:
    return json.dumps(result, indent=2, ensure_ascii=False).encode("utf-8")


def to_csv_bytes(result: dict) -> bytes:
    fields = [
        "source_mode",
        "phrase",
        "rank",
        "display_name",
        "profile_url",
        "relevance_score",
        "relevance_tier",
        "matched_roles",
        "evidence",
        "explanation",
        "post_url",
        "post_published_at",
    ]
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for person in result["commenters"]:
        for post in person["commented_posts"]:
            writer.writerow(
                {
                    "source_mode": result["source_mode"],
                    "phrase": result["phrase"],
                    "rank": person["rank"],
                    "display_name": person["display_name"],
                    "profile_url": person["profile_url"] or "",
                    "relevance_score": person["relevance_score"],
                    "relevance_tier": person["relevance_tier"],
                    "matched_roles": "; ".join(person["matched_roles"]),
                    "evidence": "; ".join(person["evidence"]),
                    "explanation": person["explanation"],
                    "post_url": post["post_url"],
                    "post_published_at": post["published_at"],
                }
            )
    return output.getvalue().encode("utf-8-sig")
