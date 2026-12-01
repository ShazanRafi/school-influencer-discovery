from pathlib import Path

from backend.llm.client import get_chat_model
from backend.schema import ProfileAssessment

PROMPT_PATH = Path(__file__).resolve().parents[2] / "prompts" / "profile_classification.md"


def analyze_profile(profile: dict) -> ProfileAssessment:
    prompt = PROMPT_PATH.read_text(encoding="utf-8")
    model = get_chat_model().with_structured_output(ProfileAssessment)
    response = model.invoke(
        [
            ("system", prompt),
            (
                "human",
                "Classify this supplied professional-context record:\n"
                f"{profile['display_name']}\n"
                f"Headline: {profile.get('headline', '')}\n"
                f"Context: {profile.get('professional_context', '')}\n"
                f"Commented on {len(profile.get('commented_posts', []))} selected post(s).",
            ),
        ]
    )
    return ProfileAssessment.model_validate(response)
