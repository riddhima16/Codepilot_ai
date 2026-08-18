# CodePilot AI

An AI software engineering assistant that takes a GitHub issue and walks it through a full development workflow — planning, coding, review, testing, and documentation — using a pipeline of specialized AI agents built on Google Gemini, with human approval gates at the key decision points.

## How it works

Each task moves through a state machine, driven by five agents:

```mermaid
flowchart TD
    A["Task created<br/>POST /tasks"] --> B["Planner agent<br/>Gemini - builds plan"]
    B --> C{"Approval gate<br/>Human approves plan"}
    C -->|approved| D["Coder agent<br/>Gemini - writes code"]
    C -->|rejected| B
    D --> E{"Approval gate<br/>Human approves code"}
    E -->|approved| F["Reviewer agent<br/>Gemini - flags issues"]
    E -->|rejected| D
    F --> G["Tester agent<br/>Gemini - PASS/FAIL call"]
    G --> H["Documentation agent<br/>Compiles final summary"]
    H --> I["Completed"]
```

- **Planner** analyzes the issue and produces a structured implementation plan (problem understanding, affected components, steps, risks, testing approach).
- **Coder** generates the actual code changes for the approved plan.
- **Reviewer** performs an automated code review, flagging issues by severity (CRITICAL/HIGH/MEDIUM/LOW).
- **Tester** determines a testing strategy and gives a PASS/FAIL assessment (analysis only — it does not execute tests).
- **Documentation** compiles everything (plan, code, review, test results) into a final implementation summary.

A task only advances past the plan and code stages once a human explicitly approves it via the `/approvals` endpoint. Rejecting a stage halts the workflow with feedback instead of continuing.

## Tech stack

- **FastAPI** — HTTP API
- **Pydantic** — data models / validation
- **google-genai** — Gemini API client (agents use the `gemini-3.6-flash` model)
- **uv** — dependency management and packaging
- **pytest** — testing

## Project structure

```
src/codepilot_ai/
├── main.py                  # FastAPI app + task endpoints
├── config.py                 # loads GEMINI_API_KEY from .env
├── task_store.py              # in-memory task storage
├── models/
│   └── task.py                # Task, TaskStatus, ApprovalStatus
├── orchestrator/
│   └── workflow.py            # decides which agent runs next
├── agents/
│   ├── base.py                 # abstract agent interface
│   ├── planner.py
│   ├── coder.py
│   ├── reviewer.py
│   ├── tester.py
│   └── documentation.py
└── api/
    └── approvals.py            # approve/reject/continue endpoints
tests/                          # pytest suite
```

> **Note:** Task storage is in-memory (`TaskStore`), so all tasks are lost when the server restarts. There's no database yet.

## Setup

### Prerequisites
- Python 3.12 or 3.13
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- A [Gemini API key](https://aistudio.google.com/apikey)

### Install

```bash
uv sync
```

### Configure environment

```bash
cp .env.example .env
```

Add your key to `.env`:
```
GEMINI_API_KEY=your_actual_key_here
```

### Run

```bash
uv run uvicorn codepilot_ai.main:app --reload
```

The API is now live at `http://127.0.0.1:8000`. Interactive docs (Swagger UI) are at `http://127.0.0.1:8000/docs`.

### Run tests

```bash
uv run --with pytest pytest -q
```

## API reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/tasks` | Create a new task (`repository`, `issue_number`, `description`) |
| `GET` | `/tasks/{task_id}` | Fetch a task by ID |
| `POST` | `/tasks/{task_id}/run` | Advance the task's workflow by one step |
| `POST` | `/approvals/{task_id}` | Approve or reject a task at an approval gate (`approved`, optional `feedback`) |
| `POST` | `/approvals/continue/{task_id}` | Continue a task that's in the `TESTING` state |

### Example: creating and running a task

```bash
# 1. Create a task
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"repository": "myorg/myrepo", "issue_number": 42, "description": "Fix null pointer in login handler"}'

# 2. Run the planner (task must be PENDING)
curl -X POST http://127.0.0.1:8000/tasks/{task_id}/run

# 3. Approve the plan to trigger the coder
curl -X POST http://127.0.0.1:8000/approvals/{task_id} \
  -H "Content-Type: application/json" \
  -d '{"approved": true}'

# 4. Approve the code to trigger review + testing + docs
curl -X POST http://127.0.0.1:8000/approvals/{task_id} \
  -H "Content-Type: application/json" \
  -d '{"approved": true}'
```

## Known limitations

- **Single external API.** All agents currently call Gemini only. No GitHub API integration, code execution, or linting tool yet — `task.repository`/`task.issue_number` are stored but not used to fetch real issue data.
- **Documentation agent is not AI-driven.** It compiles the plan/code/review/test fields into a summary via string formatting, not a Gemini call.
- **In-memory storage only.** Tasks are lost on server restart; there's no database.
- **No authentication.** The API is open — fine for a local demo, not production-ready.

## Status

Prototype / submission project — see Known limitations above for what's intentionally out of scope for now.

## Author

**Riddhima Raj** 