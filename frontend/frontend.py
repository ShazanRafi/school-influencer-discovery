from __future__ import annotations

import html
import json
import sys
from pathlib import Path

import streamlit as st
from pydantic import ValidationError

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.graph.workflow import run_discovery
from backend.exports import to_csv_bytes, to_json_bytes
from backend.schema import SourceDataset

FIXTURE_PATH = PROJECT_ROOT / "data" / "test_dataset.json"
STAGES = [
    "Phrase input",
    "Post discovery",
    "Commenter extraction",
    "AI analysis",
    "Ranking",
    "Results",
]

st.set_page_config(
    page_title="School Signal | Influencer Discovery",
    page_icon="✳",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .block-container { max-width: 1180px; padding-top: 2rem; padding-bottom: 4rem; }
    .hero {
        background: linear-gradient(115deg, #e1f3eb 0%, #f7f8e9 58%, #fff4e8 100%);
        border: 1px solid #d5e8de; border-radius: 24px; padding: 2rem 2.2rem;
        margin-bottom: 1.4rem;
    }
    .eyebrow { color: #397c67; font-size: .78rem; font-weight: 750;
        letter-spacing: .12em; text-transform: uppercase; }
    .hero h1 { color: #183b32; font-size: clamp(2rem, 5vw, 3.2rem);
        line-height: 1.05; letter-spacing: -.045em; margin: .55rem 0; }
    .hero p { color: #47665d; max-width: 720px; margin: 0; font-size: 1.04rem; }
    .step {
        border: 1px solid #e2eae6; border-radius: 999px; padding: .5rem .85rem;
        background: #fff; color: #537067; font-size: .83rem; text-align: center;
        margin: .2rem 0;
    }
    .source-banner {
        background: #fff9e9; border: 1px solid #f1dfab; border-radius: 12px;
        padding: .8rem 1rem; color: #735a18; margin: .6rem 0 1rem;
    }
    .post-card {
        padding: 1rem 1.1rem; margin: .65rem 0; background: #fff;
        border: 1px solid #e3ebe7; border-radius: 16px;
    }
    .post-card p { color: #526861; margin-bottom: .35rem; }
    .post-meta { color: #758780; font-size: .85rem; }
    div.stButton > button[kind="primary"] {
        background: #176b54; border-color: #176b54; border-radius: 10px;
        font-weight: 700; min-height: 2.8rem;
    }
    </style>
    <section class="hero">
      <div class="eyebrow">EDXSO · School ecosystem research</div>
      <h1>Find the people behind<br>the conversation.</h1>
      <p>Turn an authorized set of LinkedIn posts and comments into a traceable,
      AI-prioritized view of school-network professionals.</p>
    </section>
    """,
    unsafe_allow_html=True,
)

st.markdown("#### Six clear steps")
step_columns = st.columns(6)
for column, stage in zip(step_columns, STAGES):
    column.markdown(
        f'<div class="step">{html.escape(stage)}</div>',
        unsafe_allow_html=True,
    )

phrase = st.text_input(
    "Search phrase (choose your phrase)",
    value="K12 B2B Sales",
    max_chars=160,
    help=(
        "You choose the phrase. K12 B2B Sales is a prefilled example. "
        "The app does not search LinkedIn; your supplied dataset must match."
    ),
)
source_choice = st.radio(
    "Choose a data source",
    ["Synthetic demo fixture", "Upload JSON dataset"],
    horizontal=True,
)
uploaded_file = st.file_uploader(
    "Post/comment JSON",
    type=["json"],
    disabled=source_choice != "Upload JSON dataset",
    help="Expected schema and source limitations are documented in the README.",
)
authorized = st.checkbox(
    "If this is real LinkedIn data, I am authorized to process it and obtained it without bypassing LinkedIn controls.",
    disabled=source_choice != "Upload JSON dataset",
)
run_clicked = st.button("Analyze supplied data", type="primary")
st.download_button(
    "Download synthetic JSON for upload testing",
    data=FIXTURE_PATH.read_bytes(),
    file_name="test_dataset.json",
    mime="application/json",
)

if source_choice == "Synthetic demo fixture":
    st.markdown(
        '<div class="source-banner"><strong>Demo mode:</strong> the fixture is '
        'synthetic. It contains no real LinkedIn posts, people, or profile links. '
        'Do not use it for outreach.</div>',
        unsafe_allow_html=True,
    )
else:
    st.info(
        "This app does not search LinkedIn or collect comments. Upload authorized "
        "real data, or use a clearly labeled synthetic_test dataset to test JSON upload."
    )

if run_clicked:
    try:
        st.session_state.pop("discovery_result", None)
        st.session_state.pop("discovery_selection", None)
        if source_choice == "Synthetic demo fixture":
            dataset = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        else:
            if uploaded_file is None:
                raise ValueError("Choose a JSON dataset to analyze.")
            if uploaded_file.size > 5 * 1024 * 1024:
                raise ValueError("Dataset must be 5 MB or smaller.")
            dataset = json.loads(uploaded_file.getvalue().decode("utf-8"))
        validated = SourceDataset.model_validate(dataset)
        if (
            source_choice == "Synthetic demo fixture"
            and validated.source_mode != "synthetic_test"
        ):
            raise ValueError("The bundled demo file must be marked synthetic_test.")
        if (
            source_choice == "Upload JSON dataset"
            and validated.source_mode != "synthetic_test"
            and not authorized
        ):
            raise ValueError(
                "Confirm lawful authorization before analyzing real LinkedIn data."
            )
        with st.spinner("Running the LangGraph workflow and classifying professional context..."):
            st.session_state["discovery_result"] = run_discovery(
                phrase,
                validated.model_dump(mode="json"),
            )
            st.session_state["discovery_selection"] = (phrase, source_choice)
    except (OSError, UnicodeError, json.JSONDecodeError, ValidationError, ValueError, RuntimeError) as error:
        st.session_state.pop("discovery_result", None)
        st.session_state.pop("discovery_selection", None)
        st.error(f"Could not complete discovery: {error}")

result = st.session_state.get("discovery_result")
if st.session_state.get("discovery_selection") != (phrase, source_choice):
    result = None
if result:
    completed = len(STAGES)
    st.progress(completed / len(STAGES), text="Workflow complete")
    st.markdown(
        '<div class="source-banner"><strong>Data provenance:</strong> '
        f'{html.escape(result["notice"])} '
        f'{html.escape(result["source_description"])}</div>',
        unsafe_allow_html=True,
    )
    if result["post_count"] < 5:
        st.warning(
            f"Only {result['post_count']} post(s) were supplied. The app does not "
            "invent posts to reach five."
        )

    metric_cols = st.columns(3)
    metric_cols[0].metric("Phrase", result["phrase"])
    metric_cols[1].metric("Posts analyzed", result["post_count"])
    metric_cols[2].metric("Unique commenters", result["commenter_count"])

    posts_tab, people_tab, export_tab = st.tabs(
        ["Supplied posts", "Ranked commenters", "Export"]
    )
    with posts_tab:
        st.caption("Posts are selected from the supplied data and sorted newest first.")
        for index, post in enumerate(result["posts"], start=1):
            st.markdown(
                f"""
                <article class="post-card">
                  <div class="eyebrow">Post {index} · {html.escape(post["published_at"])}</div>
                  <p>{html.escape(post["snippet"])}</p>
                  <div class="post-meta">Author: {html.escape(post["author"])}</div>
                  <a href="{html.escape(post["post_url"], quote=True)}" target="_blank"
                     rel="noopener noreferrer">Open supplied post link ↗</a>
                </article>
                """,
                unsafe_allow_html=True,
            )
    with people_tab:
        if not result["commenters"]:
            st.info("No commenter records were present in the supplied posts.")
        for person in result["commenters"]:
            with st.container(border=True):
                title = f"#{person['rank']} · {person['display_name']}"
                st.markdown(f"#### {title}")
                if person["profile_url"]:
                    st.link_button("Open LinkedIn profile", person["profile_url"])
                else:
                    st.caption("Synthetic test contact - no profile link exists.")
                st.markdown(
                    f"**Relevance:** {person['relevance_score']}/100 · "
                    f"{person['relevance_tier'].title()}"
                )
                st.text(person["explanation"])
                if person["matched_roles"]:
                    st.text("Relevant context: " + ", ".join(person["matched_roles"]))
                with st.expander("Evidence and post trace"):
                    for evidence in person["evidence"]:
                        st.text(f"- {evidence}")
                    for post in person["commented_posts"]:
                        st.link_button(
                            f"Commented on {post['published_at']}",
                            post["post_url"],
                        )
    with export_tab:
        st.caption(
            "Exports contain a row for each commenter–post relationship so the "
            "source trail remains intact. Download only when appropriate."
        )
        st.download_button(
            "Download traceable JSON",
            data=to_json_bytes(result),
            file_name="school-influencer-discovery.json",
            mime="application/json",
        )
        st.download_button(
            "Download traceable CSV",
            data=to_csv_bytes(result),
            file_name="school-influencer-discovery.csv",
            mime="text/csv",
        )
