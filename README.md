# AI-First CRM HCP Module – Log Interaction Screen

A technical prototype for an AI-first life-sciences CRM module focused on logging Healthcare Professional (HCP) interactions. The solution includes a React + Redux frontend, a FastAPI backend, a LangGraph agent, Groq LLM integration using `gemma2-9b-it`, and a SQL persistence model.

## Key Capabilities

- **Dual logging modes**: field representatives can capture an HCP interaction through a structured form or a conversational assistant.
- **LangGraph orchestration**: agent workflow extracts structured CRM fields, validates compliance-sensitive data, suggests follow-ups, and persists the interaction.
- **Groq LLM support**: defaults to `gemma2-9b-it`, with optional `llama-3.3-70b-versatile` context model configuration.
- **SQL-ready data model**: SQLAlchemy models work with PostgreSQL or MySQL.
- **Life-sciences workflow**: materials, samples, attendee capture, sentiment, outcomes, next-best actions, and audit metadata.

## Architecture

```mermaid
flowchart LR
  Rep[Field Rep] --> UI[React Log Interaction Screen]
  UI --> Redux[Redux Toolkit State]
  Redux --> API[FastAPI API]
  API --> Agent[LangGraph HCP Interaction Agent]
  Agent --> Groq[Groq LLM: gemma2-9b-it]
  Agent --> Tools[CRM Tools]
  Tools --> DB[(Postgres/MySQL)]
```

## LangGraph Agent Role

The LangGraph agent manages HCP interaction capture as a governed workflow. It converts natural language chat or voice summaries into structured CRM records, validates missing and compliance-sensitive fields, recommends follow-up actions, and routes the finalized record to SQL persistence. It is designed for field representatives who need fast capture immediately after a call while preserving auditability and promotional compliance.

### Agent Tools

1. **Log Interaction**: extracts HCP, date/time, attendees, topics, materials, samples, sentiment, outcomes, and follow-ups from free text, summarizes notes with the LLM, and creates the CRM record.
2. **Edit Interaction**: applies representative-approved updates to existing logged data while preserving an audit trail.
3. **Suggest Follow-ups**: recommends next-best actions such as scheduling a follow-up, sending clinical material, or adding an HCP to an advisory list.
4. **Validate Compliance**: flags missing consent, sample-distribution constraints, off-label risk phrases, and incomplete required fields.
5. **Search HCP**: resolves an HCP name or NPI-like identifier to known CRM HCP profile candidates.
6. **Summarize Voice Note**: converts a transcript into concise discussion topics, outcomes, and sentiment.

## Project Layout

```text
frontend/   React UI, Redux store, Inter font styling
backend/    FastAPI app, LangGraph workflow, Groq client, SQLAlchemy models
```

## Environment

Create `backend/.env` from `backend/.env.example`:

```bash
GROQ_API_KEY=your_new_groq_api_token
GROQ_MODEL=gemma2-9b-it
GROQ_CONTEXT_MODEL=llama-3.3-70b-versatile
DATABASE_URL=postgresql+psycopg://crm:crm@localhost:5432/crm
```

## Run Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Run Login Site Preview

A dependency-free login preview is available for environments where npm registry access is blocked:

```bash
cd frontend
python3 -m http.server 4173
# open http://localhost:4173/login.html
```

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```
