# 5–10 Minute Demo Guide

## Before the demo

1. Follow the local Windows setup in the README.
2. Add a Google Gemini key to `.env`; verify the key and model can make a
   structured-output request.
3. Start Streamlit with `python -m streamlit run frontend\frontend.py`.
4. For a live-data demo, prepare an authorized JSON export containing five or
   more posts and their commenter profile links. Do not use scraped or
   unauthorized data. If no lawful dataset is available, show the synthetic
   fixture and say clearly that it contains no real posts or people.

## Walkthrough (5–10 minutes)

1. **Phrase input (30 sec):** show the editable `K12 B2B Sales` field and the
   six-stage workflow.
2. **Access boundary (45 sec):** explain that LinkedIn search/comments are not
   fetched by this app; the operator supplies data gathered through an
   authorized path.
3. **Dataset selection (1 min):** choose the synthetic fixture, download and
   upload `data/test_dataset.json` to demonstrate the upload flow, or upload
   authorized real data and confirm authorization. The data's phrase must match
   the entered search phrase. Synthetic data is explicitly labeled and makes
   no claim about real posts or people.
4. **Post discovery (1 min):** run analysis and show the five newest supplied
   posts, their author/date/snippet, and source URLs. Explain fewer than five
   are reported as-is.
5. **Commenter extraction (1 min):** open a commenter and show that repeated
   appearances are deduplicated while every post URL remains attached.
6. **AI analysis and ranking (2–3 min):** show the context-based Gemini
   relevance score, role labels, evidence and explanation. Contrast evidence
   from school-network responsibilities with keyword-only similarity; clarify
   that a comment is not consent or proof of a relationship.
7. **Exports (1 min):** download JSON and CSV and show one traceable CSV row
   per commenter/post relationship. Keep any personal-data export private.
8. **Close (30 sec):** recap ranking limitations and the production requirement
   for an authorized, contractually permitted provider/export.

## No API key / no real data

Use the synthetic fixture only to present validation, ordering, aggregation,
traceability, and UI. For automated tests the graph uses an injected
deterministic classifier stub. The live UI requires Gemini for the AI stage;
the stub is not presented as AI analysis or real-person ranking.
