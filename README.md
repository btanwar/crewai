# NewsGenie (LangGraph + CrewAI)

NewsGenie is an AI-powered information and news assistant.

It supports:
- **General Q&A** (optionally grounded with web search)
- **Real-time news updates** for **technology**, **finance**, and **sports**
- **Misinformation/credibility filtering** (lightweight heuristics + corroboration)
- **Workflow orchestration** via **LangGraph**
- **Multi-agent collaboration** via **CrewAI**
- **UI** via **Streamlit**

## 1) Prerequisites (Windows)

- Install Python 3.10+ from https://python.org
- Verify in PowerShell:
  - `python --version`
  - If `python` is not found, try `py --version`

Why your `python3 -m venv ...` failed: on Windows, the launcher is usually `python` or `py`, not `python3`.

## 2) Setup

Create a virtual environment (recommended):

```powershell
cd g:\Workspace\git-bhut\genai-training\course4\crewai
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## 3) Configure environment

Copy `.env.example` to `.env` and fill values:

- `OPENAI_API_KEY` (required)
- `OPENAI_BASE_URL` (optional; only if using an OpenAI-compatible proxy/gateway)
- `NEWS_API_KEY` (recommended for real-time news)

If your lab setup uses **Azure OpenAI**, also set:
- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_API_VERSION`
- `AZURE_OPENAI_DEPLOYMENT`

If your lab gives you a **single full chat/completions URL** (often via Azure API Management), set:
- `OPENAI_CHAT_COMPLETIONS_URL`

## 4) Run

```powershell
streamlit run app.py
```

Open the URL Streamlit prints (usually http://localhost:8501).

## 5) What to submit (course requirements)

The docs in `docs/` map directly to the required submission sections:
- Chatbot design: [docs/CHATBOT_DESIGN.md](docs/CHATBOT_DESIGN.md)
- Real-time news integration + sample outputs: [docs/SAMPLE_OUTPUTS.md](docs/SAMPLE_OUTPUTS.md)
- Workflow + error handling: [docs/WORKFLOW_AND_ERROR_HANDLING.md](docs/WORKFLOW_AND_ERROR_HANDLING.md)
- Architecture + roadmap: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/ROADMAP.md](docs/ROADMAP.md)

## 6) Repo layout

- `app.py` — Streamlit UI
- `newsgenie/` — LangGraph workflow, CrewAI agents, tools
- `docs/` — report-ready documentation

## Notes

- If `NEWS_API_KEY` is missing or the News API fails, NewsGenie falls back to web search.
- Credibility filtering is heuristic by design (you can extend it with a real fact-check pipeline later).
