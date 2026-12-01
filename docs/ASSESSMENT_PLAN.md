# EDXSO LinkedIn School Influencer Discovery — Implementation Plan

## Goal

Build a self-contained Python MVP in this folder, following the example
repository's separation of Streamlit UI, LangGraph orchestration, state,
schemas, prompts, and model setup. The MVP accepts a phrase and processes
lawfully supplied post/comment data; it does not automate access to LinkedIn.

## Compliance boundary

- LinkedIn phrase search and comment retrieval are not available through a
  public API suitable for this app. Do not scrape, automate sign-in, or bypass
  access controls, CAPTCHA, rate limits, or provider terms.
- Real mode accepts a user-supplied JSON export containing source post URLs,
  snippets, dates, authors, commenters and profile URLs. A licensed provider
  can be connected only after its authorization and schema are documented.
- The bundled fixture is conspicuously synthetic and contains only TEST labels,
  anonymous test IDs, reserved example links, and no real or fabricated LinkedIn
  profiles. It is for pipeline/UX testing, not outreach.
- The UI and exports must carry source mode/provenance, and must not present
  fixture records as real LinkedIn results.
- Persist no imported personal data by default; downloads are user-initiated.

## Execution steps

1. **Scaffold and plan** — create this standalone project structure and record
   the scope, acceptance criteria, and provider limitation.
2. **Data contract and validation** — define typed post/commenter records,
   validate supplied JSON, preserve per-post traceability, deduplicate
   commenters only by normalized profile URL, and enforce up to five recent
   relevant posts without inventing missing fields.
3. **LangGraph workflow** — implement ordered phrase validation, supplied-data
   discovery, commenter aggregation, LLM-based professional-context analysis,
   ranking, and result assembly. Use an explicit Gemini configuration error
   rather than a keyword-only or fabricated AI fallback.
4. **Streamlit frontend** — build a responsive, bright, accessible interface
   with CSS, phrase input, JSON upload, a clearly isolated synthetic demo,
   stage progress, ranked results, provenance, explanations, and CSV/JSON
   downloads.
5. **Supporting deliverables** — add setup/configuration documentation,
   technical note, demo guide, dependency list, safe sample data, and focused
   tests.
6. **Verification** — validate the fixture and schema, exercise graph stages
   with a stub classifier (no external calls), run focused tests and import /
   syntax checks, and inspect the final diff for unrelated changes.

## Acceptance criteria

- The phrase is user-editable in Streamlit.
- The workflow processes five supplied recent posts when available, and
  reports fewer than five rather than fabricating records.
- All supplied commenters are represented once per normalized profile URL,
  retaining every post they commented on and its URL.
- Rank/explanation use structured professional-context classification against
  EDXSO's stated target roles, not exact keyword matching alone.
- Exports include post-to-commenter traceability and source mode.
- The demo fixture is explicitly marked synthetic and contains no fake
  LinkedIn profile links or purported real people.
- Local setup and the lawful production data path are documented.
- No LinkedIn scraper, credential collection, or access-control bypass is
  implemented.

## Planned project layout

```text
linkedin-school-influencer-discovery/
├── .env.example
├── .streamlit/config.toml
├── README.md
├── requirements.txt
├── backend/
│   ├── schema.py
│   ├── state.py
│   ├── cli.py
│   ├── exports.py
│   ├── graph/
│   │   ├── nodes.py
│   │   └── workflow.py
│   └── llm/
│       ├── analyzer.py
│       └── client.py
├── data/test_dataset.json
├── docs/
│   ├── ASSESSMENT_PLAN.md
│   ├── DEMO_GUIDE.md
│   └── TECHNICAL_NOTE.md
├── frontend/frontend.py
├── prompts/profile_classification.md
├── scripts/validate_dataset.py
└── tests/test_pipeline.py
```

## Progress

- [x] Step 1 — plan and project structure.
- [x] Step 2 — data contract and validation.
- [x] Step 3 — LangGraph workflow.
- [x] Step 4 — Streamlit frontend.
- [x] Step 5 — documentation and tests.
- [x] Step 6 — verification and final diff review.

Verification completed: six unit tests pass; the fixture validates as five
synthetic posts and eight comment records; syntax compilation and dependency
checks pass; Streamlit renders and reports a clear missing-Gemini-key error;
the CLI rejects invalid export types before model invocation. No live LinkedIn
or Gemini request was made.
