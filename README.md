\# BriefReady — Project Brief Review



\### From vague project requests to clear, actionable briefs.



BriefReady transforms incomplete client project requests into structured, evidence-grounded project briefs.



Its central principle:



\*\*Never turn an assumption into a confirmed requirement.\*\*



\## Features



\- Requirement classification into Confirmed, Unclear and Missing.

\- Evidence extraction from original project requests.

\- Identification of vague and underspecified requirements.

\- Separate functionality requirement detection.

\- Editable project brief generation.

\- Deliverables checklist.

\- Prioritised client clarification questions.

\- Optional local AI assistance through Ollama.



\## Technology Stack



\- Python

\- Streamlit

\- HTTPX

\- Ollama (optional)

\- Regular expressions and deterministic evidence validation



\## Architecture



\- `app.py` — Streamlit user interface.

\- `briefready/pipeline.py` — Requirement extraction, classification, validation and question generation.

\- `briefready/render.py` — Editable project brief generation.

\- `tests/` — Automated pipeline tests.



\## Run Locally



\### 1. Clone the repository



```bash

git clone YOUR\_REPOSITORY\_URL

cd BriefReady

