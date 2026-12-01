# EDXSO School Influencer Discovery

A Python MVP that accepts a phrase and an authorized JSON dataset of LinkedIn
posts and commenters, then uses LangGraph and Gemini to classify professional
context and rank commenters against EDXSO's school-ecosystem target roles.
Streamlit provides the UI; a CLI supports the same workflow.

> **Important access limitation:** this project does not search LinkedIn, log in,
> scrape pages, or retrieve comments. LinkedIn has no public phrase-search and
> comment-retrieval API for this use. The current retrieval path is user-supplied
> JSON or data from a provider whose access and terms your organization has
> verified. Do not bypass authentication, CAPTCHA, rate limits, or other
> controls. The bundled fixture is synthetic test data, not real posts or
> people, and must never be used for outreach.

## What works

- Editable phrase input, defaulting to **K12 B2B Sales**.
- Six ordered stages: phrase validation, supplied-post selection, commenter
  aggregation, Gemini professional-context classification, ranking, and
  results.
- Newest five supplied posts are selected; fewer than five are reported rather
  than filled with invented posts.
- Commenters are deduplicated by normalized LinkedIn profile URL, with every
  selected post retained for traceability. Synthetic test records use an
  explicitly namespaced test ID and have no profile URL.
- Contextual LLM classification (not exact keyword matching), relevance score,
  tier, evidence, and explanation.
- CSV and JSON downloads retain each commenter-to-post relationship.
- Streamlit UI and command-line interface use the same LangGraph pipeline.
- No imported data is persisted by the application; results remain in the
  current Streamlit session unless explicitly downloaded.

## Project layout

```text
linkedin-school-influencer-discovery/
├── .env.example
├── .streamlit/config.toml
├── backend/
│   ├── cli.py
│   ├── graph/
│   │   ├── nodes.py
│   │   └── workflow.py
│   ├── llm/
│   │   ├── analyzer.py
│   │   └── client.py
│   ├── exports.py
│   ├── schema.py
│   └── state.py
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

## Local setup (Windows PowerShell)

From this directory:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Add a Google Gemini API key to `.env`:

```env
GOOGLE_API_KEY=your_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Run the app:

```powershell
python -m streamlit run frontend\frontend.py
```

Open the local Streamlit URL it prints (normally `http://localhost:8501`). A
model API key is required to run the classification stage. In a deployment, set
`GOOGLE_API_KEY` in the hosting environment's secret environment variables. Do not commit credentials. The app checks this project's `.env` first, then
the containing workspace's `.env`, then environment variables. Existing
environment variables take precedence.

## Input data contract

You supply the phrase in the **Search phrase** field; the form starts with
`K12 B2B Sales` as an editable example from the assignment. The app does not
suggest phrases or independently search LinkedIn. Select **Upload JSON
dataset**. You can upload `data/test_dataset.json` to test the upload path; it is
synthetic, needs no authorization confirmation, and is not real LinkedIn data.
For real data, confirm the authorization statement. The UTF-8 JSON object must
include:

```json
{
  "source_mode": "user_supplied",
  "source_phrase": "K12 B2B Sales",
  "source_description": "User-supplied export; source and collection date",
  "posts": [
    {
      "post_url": "https://www.linkedin.com/posts/...",
      "author": "Post author",
      "published_at": "2026-11-28",
      "snippet": "Short supplied post text",
      "commenters": [
        {
          "display_name": "Commenter name",
          "profile_url": "https://www.linkedin.com/in/...",
          "headline": "Supplied professional headline",
          "professional_context": "Minimal, supplied professional context"
        }
      ]
    }
  ]
}
```

Supported `source_mode` values are `user_supplied` and `licensed_provider`.
Supply only authorized data, use HTTPS LinkedIn post and `/in/` commenter URLs,
and keep descriptions limited to professional context needed for this ranking.
`source_phrase` must match the phrase entered in the UI. The source must provide
its own post/commenter records; this application does not verify the truth,
completeness, or collection rights of an upload.

Validate a dataset without making model or network calls:

```powershell
python scripts\validate_dataset.py path\to\authorized-data.json
```

Run discovery from the command line (Gemini key required):

```powershell
python -m backend.cli --phrase "K12 B2B Sales" --dataset path\to\authorized-data.json --confirm-authorized --output results.json
python -m backend.cli --phrase "K12 B2B Sales" --dataset path\to\authorized-data.json --confirm-authorized --output results.csv
```

For real datasets, include `--confirm-authorized` after verifying that the
source and use are permitted. Synthetic test data does not require the flag.

To explore the UI, select **Synthetic demo fixture** or upload
`data/test_dataset.json` using **Upload JSON dataset**. It uses reserved
`example.com` links and `TEST CONTACT` records only; it is not evidence of
LinkedIn discovery. Model output for those test contexts is also illustrative,
not an assessment of real people.

## Tests

```powershell
python -m unittest discover -s tests -v
```

Tests inject a deterministic classifier stub and make no external calls. That
stub verifies graph wiring and ranking order; it is not the production AI
method. Production uses Gemini structured classification.

## Responsible handling

- Use the lawful access path approved by your organization (for example,
  a licensed provider, an authorized export, or manually supplied URLs and
  details).
- Keep API keys private. Gemini receives the professional context submitted
  for classification; review the provider's data terms before sending personal
  data.
- The app stores no uploaded data or run history on disk. Browser/session
  memory is temporary; CSV/JSON downloads are controlled by the user.
- Apply purpose limitation, access controls, retention limits, and applicable
  privacy/consent requirements before outreach. Ranking is a research aid, not
  evidence of consent, lead quality, or a recommendation to contact someone.

See [the technical note](docs/TECHNICAL_NOTE.md), [demo guide](docs/DEMO_GUIDE.md),
and [implementation plan](docs/ASSESSMENT_PLAN.md).
