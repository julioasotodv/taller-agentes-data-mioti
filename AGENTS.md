# Project instructions

## Purpose

This repository is the working project for an introductory workshop on building
agents with Python and Pydantic AI. The audience knows some n8n and has a
high-level understanding of LLMs and agents, but should not need prior
experience with agent frameworks.

The project is intentionally built as a sequence of working applications that
students can inspect backwards. The teaching method is:

1. Build a complete, useful version.
2. Run it and demonstrate the behavior.
3. Let students reverse-engineer the request flow and the framework concepts.
4. Add one new capability at a time.

Prefer code that is explicit and easy to trace over abstractions that would be
appropriate in a larger production system. Keep the application runnable after
each change.

The teaching strategy and workshop packaging decisions are documented in
[`TEACHING_PLAN.md`](TEACHING_PLAN.md). Read it when modifying stage structure,
README exercises, TODO placeholders, tests, hints, or instructor/student
variants. Preserve the educational scaffold approach: keep the frontend and
contracts visible, remove only deliberate function-level exercises, and provide
checks that make each stage independently verifiable.

## Project roadmap

The workshop has five implemented stages. Stage 5 is located in
`stage_05_guardrails_observability_eval`:

### Stage 1 — Basic chatbot, users and conversations

Current implementation: `stage_01_basic`.

It provides:

- A framework-free HTML/CSS/JavaScript chat frontend.
- A FastAPI backend.
- A simple demo user scope through `/u/{user_id}`.
- SQLite persistence.
- Conversation creation, selection and deletion.
- Pydantic AI message history loaded from and saved to SQLite.
- Markdown rendering, including tables, code blocks and lists.
- A single conversational agent; no subagents or tools yet.

The URL user ID is deliberately only a teaching mechanism for scoping data. It
is not authentication or authorization.

### Stage 2 — Subagent-as-a-tool

This stage is implemented in `stage_02_subagent_as_tool`.

The specialist is exposed as a typed tool of the orchestrator. The specialist
executes in its own run, receives explicit context and returns a typed result
to the orchestrator. The orchestrator remains responsible for the final answer.
The current example is a joke specialist.

### Stage 3 — Handoff and multi-agent context

Introduce the second delegation pattern: the orchestrator can hand the
conversation directly to a conceptual data specialist, whose response can be
returned to the user without going back through the original orchestrator.
Stage 3 includes bidirectional handoff, `active_agent`, context projection,
system-prompt reinjection and persisted execution events. It does not include
DuckDB, Text-to-SQL, RAG, file profiling or an independent router.

### Stage 4 — Subagents with deterministic data tools

Stage 4 is the current data-tools stage. It includes:

- The joke specialist as a tool, including JokeAPI for random jokes.
- A `data_agent` with Text-to-SQL over `allanamientos.parquet`.
- A second `municipios.parquet` source and JOINs between the two views.
- DuckDB read-only execution with basic SQL and file-scope restrictions.
- Result truncation, usage limits and persisted execution traces.
- Source and SQL metadata in tool events.

Stage 4 does not include an independent router, documentation/RAG specialist,
file-profiling specialist, complete input/output guardrails, systematic
evaluation datasets or cost observability.

Tools should perform deterministic operations. Agents should interpret requests,
choose tools or specialists, and explain results.

### Stage 5 — Guardrails, observability and evaluation

Stage 5 will build on the working Stage 4 application and focus primarily on
application-level guardrails:

- Input and output validation.
- Stronger SQL, table, file and result-size restrictions.
- Clear handling of uncertainty and failures.
- Source and SQL attribution in final answers.
- Lightweight application-owned tracing and usage visibility.
- Tool, agent and routing tests.
- Small evaluation datasets and representative failure cases.

Do not turn every guardrail into another LLM call. Prefer deterministic checks
where a normal Python validator is sufficient.

## Technical shape

This is one Python project managed by `uv`. The current runnable application is:

```text
stage_01_basic.app.main:app
```

The root contains the shared `pyproject.toml`, `uv.lock`, environment example
and workshop documentation. Each future stage should remain easy to run and
compare with the previous stage. Avoid introducing a shared framework package
too early if it makes the progression harder to follow.

Current Stage 1 layout:

```text
stage_01_basic/
├── app/
│   ├── main.py          # FastAPI routes and request flow
│   ├── config.py        # .env-backed configuration
│   ├── database.py      # SQLite connection, schema and migrations
│   ├── models.py        # API input/output models
│   ├── repositories.py  # User, conversation and message persistence
│   ├── rendering.py     # Safe Markdown-to-HTML rendering
│   ├── agents/
│   │   ├── orchestrator_agent.py  # Pydantic AI orchestrator
│   │   └── model.py               # Model/provider construction
│   ├── templates/
│   │   └── chat.html
│   └── static/
│       ├── app.js
│       └── styles.css
└── data/
    └── chatbot.db       # generated, ignored by Git
```

Stages with multi-agent execution keep the same convention:

```text
app/
├── agents/              # orchestrators and specialist agents
└── execution/           # execution events, traces and context projection
```

`execution/` is introduced only in the stages that need it; it is not a shared
framework package between stages. This keeps each workshop step independently
readable.

## Request and persistence flow

Keep the main Stage 1 flow understandable:

```text
Browser
  → FastAPI route
  → resolve user from /u/{user_id}
  → load the owned conversation from SQLite
  → decode history_json as Pydantic AI messages
  → agent.run(message, message_history=history)
  → persist the complete updated history_json and display messages
  → return the assistant message to the browser
```

`main.py` owns the HTTP request flow. Persistence changes must stay aligned
across:

- `database.py`: schema, connection and startup migrations.
- `repositories.py`: ownership checks and database operations.
- `models.py`: API response contracts.

The database has two representations of a conversation:

- `conversations.history_json` is the serialized Pydantic AI history used for
  the next model run.
- `messages` is a display-friendly record used by the UI.

Do not replace the model history with the display rows unless the implications
for provider-specific Pydantic AI message parts have been considered.

All conversation reads, writes, message sends and deletes must be scoped by the
requested user. Never trust a conversation ID without checking its `user_id`.

## Frontend conventions

The frontend deliberately has no framework or build step:

- HTML belongs in `app/templates`.
- Browser behavior belongs in `app/static/app.js`.
- CSS belongs in `app/static/styles.css`.

Preserve these interaction conventions:

- `/` redirects to `/u/julio`.
- `/u/{user_id}` displays the isolated demo space for that user.
- `Enter` sends a message.
- `Shift+Enter` inserts a newline.
- Conversation deletion requires confirmation.
- Empty, loading and error states should be visible to the user.

Markdown is rendered on the server with raw HTML disabled before being sent as
`content_html`. Do not insert untrusted raw message text into the DOM with
`innerHTML`. If the rendering approach changes, preserve the same safety
property.

## Setup and running

Use Python `>=3.11` and run project commands through `uv`:

```bash
uv sync
uv run uvicorn stage_01_basic.app.main:app --reload
```

The app is served at:

```text
http://127.0.0.1:8000
```

Copy `.env.example` to `.env` and provide a Gemini API key:

```env
GEMINI_API_KEY=...
PYDANTIC_AI_MODEL=google:gemini-3.1-flash-lite
```

Never commit `.env`, API keys, generated SQLite databases or other credentials.
Never repeat a secret in source code, documentation, logs or final responses.

`PYDANTIC_AI_INSECURE_SSL=true` disables TLS verification for the Gemini HTTP
client. This exists only as a development workaround for the corporate proxy.
Keep it `false` unless the local network requires it, and do not present this
setting as a production security practice.

## Pydantic AI guidance

- Use the current Pydantic AI documentation and API rather than copying old
  examples from `google-gla:`-based versions.
- The current Gemini Developer API model format is `google:model-name`.
- All model-facing prompts must be written in Spanish in every workshop stage:
  system instructions, agent instructions, specialist prompts, orchestrator
  prompts, tool descriptions and guardrail prompts. Keep code identifiers and
  framework API names in their original form.
- Keep provider configuration in environment variables.
- Prefer typed Pydantic inputs, outputs and dependencies.
- Keep tools narrow, deterministic and independently testable.
- Treat conversation history as application state; Pydantic AI does not provide
  the application's user/session database for this project.
- Do not introduce Pydantic AI Harness, durable execution or a vector database
  before the workshop stage where that capability is explicitly being taught.

## Verification after changes

There is currently no formal repository test suite, CI workflow or configured
test command. At minimum:

1. Run `python -m compileall -q stage_01_basic`.
2. Run `uv sync` if dependencies changed.
3. Start the app and check:

   ```text
   GET /health → {"status": "ok"}
   ```

4. For persistence changes, verify two user IDs have isolated conversations.
5. For chat changes, run one real Gemini turn when a valid key is available.
6. For frontend changes, use a browser check for the relevant interaction.

Ad hoc checks may use FastAPI's `TestClient` and Pydantic AI's test model, but
do not mistake them for a committed test suite. Do not add `chatbot.db` to
source control.

Ruff is configured with a 100-character line length, but it is not currently a
project dependency. Do not assume `uv run ruff` is available unless it has been
installed or explicitly added.

## Scope and security boundaries

This is a local educational application, not a production identity or chat
platform. It currently has no real login, cookies, CSRF protection, rate
limiting, tenant management or production database setup.

When adding functionality:

- Keep the demo limitations documented.
- Do not silently turn URL identifiers into a claim of authentication.
- Do not expose secrets in code or logs.
- Validate user-controlled IDs and message lengths.
- Keep SQL, filesystem and tool access constrained when Stage 3 begins.
- Prefer a clear error to silently returning another user's data.
