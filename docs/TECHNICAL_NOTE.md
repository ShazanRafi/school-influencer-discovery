# Technical Note

## Architecture

The app is a self-contained Python project. Streamlit (`frontend/frontend.py`)
accepts a user-chosen phrase (prefilled with the assignment example, `K12 B2B
Sales`) and a user-uploaded JSON dataset or the clearly labeled test fixture.
It does not invent a phrase or search LinkedIn. The frontend calls a compiled LangGraph workflow
(`backend/graph/workflow.py`). Pydantic schemas validate source records before
they enter the graph. The graph's six ordered nodes validate the phrase, select
posts, deduplicate commenters, classify context, rank results, and assemble
traceable output. The CLI uses the same graph.

```mermaid
flowchart LR
  U[Phrase and authorized JSON] --> V[Phrase validation]
  V --> P[Select five newest supplied posts]
  P --> C[Deduplicate commenters and trace posts]
  C --> A[LangChain Gemini classification]
  A --> R[Rank and explain]
  R --> O[Streamlit results and CSV/JSON]
```

## Data retrieval and compliance

No LinkedIn network calls are made. The public LinkedIn API does not provide
general phrase-based post search and comment retrieval for this use case. An
authorized user/provider must perform retrieval outside the MVP and supply the
records. The app does not automate login, scrape LinkedIn, work around rate
limits/CAPTCHA, or request credentials.

The dataset includes a source mode and description. Real modes require HTTPS
LinkedIn post links and commenter `/in/` profile links; synthetic mode rejects
profile links and requires `TEST-`-prefixed IDs. These checks help prevent
fixture confusion but are not proof of authorization or data accuracy. An
organization can add a licensed provider adapter after reviewing its contract,
terms, and permitted fields.

## AI/ML and ranking

For each unique commenter, LangChain calls Gemini with a structured Pydantic
response. The prompt asks the model to classify semantic professional context
against the stated audience: advisors, school leaders/owners/trustees,
education entrepreneurs and network professionals, multi-school workers, and
people with decision-maker relationships. It requires a 0–100 score, tier,
role labels, evidence, and a concise explanation. The prompt specifically
prohibits relying on exact keyword matches, inferring from names, treating
engagement as proof of fit, and guessing missing facts.

Ranking sorts by model relevance score, then number of distinct selected posts
commented on, then display name for deterministic ties. A score is a
prioritization aid, not verified qualification or consent. Tiers are high
(70–100), medium (40–69), and low (0–39), validated against the returned score.
Test runs inject a
deterministic stub only to exercise graph behavior; it is clearly separate from
the production Gemini method and makes no claim about real candidates.

## Traceability and exports

Commenters are deduplicated only on canonicalized profile URL. Every commenter
keeps the selected post URL, date, and snippet for each engagement. The
synthetic-only ID path exists strictly for fixture testing. JSON keeps the
structured result; CSV emits one row per commenter/post relationship and
includes source mode, phrase, rank, assessment, and post link. Both frontends
use shared export helpers to keep the downloadable formats consistent.

## Limitations

- Post/comment completeness, recency, accuracy, and lawful collection depend on
  the supplied source. The tool cannot independently verify them.
- If fewer than five posts are provided, it returns fewer; no data is invented.
- Gemini output can be inaccurate or biased and must be reviewed by a person.
- Commenting does not establish a relationship or willingness to be contacted.
- The demo fixture is synthetic and provides no profile links. It is not a
  substitute for the requested real-data run.
- No deployed URL is provided. Local setup is documented in the README; public
  deployment requires controlled access and a reviewed privacy/provider setup.

## Data protection and operations

Imported records are held in Streamlit memory for the active session and are
not written to an application database or disk. User-triggered downloads
create a local copy. Professional context is sent to Google Gemini when the
model is used. Before production, configure an approved provider, minimize
fields, establish access and deletion controls, and apply applicable retention,
consent, and outreach rules. The MVP's client-side confirmation is not a legal
authorization check.

## Setup and demo

Follow the Windows setup and authorized JSON schema in the root README. The
5–10 minute walkthrough is in [DEMO_GUIDE.md](DEMO_GUIDE.md). Run
`python -m unittest discover -s tests -v` to validate the local graph without
external calls.
