# Simple Shopping Cart API

rig is on in this repo: work from the request as usual, and its checks and guides run on every turn; /rig:start is the full workflow (spec, plan, approval), used only when the person asks for it. Use superpowers skills only when an sdlc skill names one.

## What this is
A Python 3.12 + FastAPI service, run locally with uvicorn.
Today it is a walking skeleton: an app with no routes of its own and one smoke test.
Requirements live in `docs/sprint0/prd.md` and `docs/sprint1/prd.md`.

## Map
- `src/cart/` - the application package; `main.py` holds the FastAPI `app`
- `tests/` - pytest tests
- `docs/sprint<n>/prd.md` - the PRD of each sprint
- `.rig/sensors.json` - the checks rig runs and when
- `.rig/guides/` - engineering, testing, contract and irreversible-action rules
- `.claude/commands/rig/` - rig commands, when installed in the repo (a plugin-only install keeps them in the plugin)
- `.claude/agents/` - rig agents, when installed in the repo (same)

## Commands
- `uv sync` - install dependencies
- `make run` - serve on uvicorn with reload
- `make test` - all tests
- `make test-fast` - quiet, stops at the first failure
- `make lint` - ruff
- `make types` - mypy (strict)

## Conventions
- src layout: import the package as `cart`; pytest and mypy are configured in `pyproject.toml` to find it.
- Tools run through `uv run`; add dependencies in `pyproject.toml` and commit `uv.lock`.
- Functions are fully type-annotated (mypy strict).

## Gotchas
- Running uvicorn by hand needs `--app-dir src`.
- Starlette warns that `httpx` is deprecated for `TestClient`; the PRD names httpx, so it stays.
- `mutmut` is held below 3: the mutation sensor needs 2.x.

## Planned (from the PRD)
- Sprint 0: `POST /cart/items` adds an item (`id`, `name`, `quantity`, `price_cents`) to one in-memory cart, empty at every start; ids start at 1; invalid input is 422; unknown fields are ignored; names are trimmed.
- Sprint 1: `GET /cart/items/{item_id}` returns the item, or 404 `{"detail": "Item not found"}`; the add endpoint's behaviour does not change.
- Money is integer cents, never floats. Ask before adding a runtime dependency beyond FastAPI and uvicorn.
- Each test starts with an empty cart.

## Review
- Flag any API, schema or event change that the change's plan.md `## Contracts` does not announce.
- Flag anything the brief's non-goals exclude.

# Compact instructions
Keep the active sdlc change, failing tests and file paths; drop exploration output.

<!-- rig:guides start hash=5f10015a4d506dd8 -->
- Ruff must pass on every file you touch; fix the code rather than the rule. [sensor:lint]
- The project must type-check with mypy before the turn ends. [sensor:types]
- Run pytest before claiming done; fix the code, never the tests. [sensor:unit]
- Respect the approved layers in architecture.md; do not import across a forbidden boundary. [sensor:layers]
- Reuse existing code instead of copying it; the duplicated share may not grow past its baseline. [sensor:duplication]
- Semgrep scans the source files this change touches for security bugs (injection, unsafe input, secrets, weak crypto); fix the code rather than silencing the rule. [sensor:sast]
- Do not add dependencies with known vulnerabilities. [sensor:audit]
- Tests must assert behaviour so that changing the code makes them fail. [sensor:mutation]
- Never write credentials into the repo; read them from the environment. [sensor:secrets]
- Fix the code, never the test: do not skip, delete or weaken tests or lower coverage thresholds. [sensor:test-tamper]
- Do not silence a lint or type error without a reason on the same line. [sensor:suppression]
- Do not weaken .rig/sensors.json, .rig/rules.json or frozen contract files; ask a person to waive instead. [sensor:harness-tamper]
- Keep files, diffs and lines under the size limits; the size finding names each file and line over the limit, so fix those rather than searching for them. [sensor:size]
- Respect the declared layer rules; do not import across a forbidden boundary. [sensor:layering]
- Follow the project rules in .rig/rules.json. [sensor:rules]
- A new test must fail before the change and pass after it. [sensor:red-proof]
- Every behaviour in the change spec.md needs a test that names its B-number; brief behaviours with no test yet only warn. [sensor:traceability]
- Build on the build model; leave diff review to the /rig:pr reviewer; the evaluator agent reviews charts, plans and test plans. [sensor:model-role]
<!-- rig:guides end -->
