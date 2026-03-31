# First tasks for places_tools

This file contains the first tasks to do after renaming the template project.
Read it alongside `README_POST_CREATE.md`.

## Update the Copilot instructions

- [x] Replaced generic description with Google Maps / Places API library description.
- [x] Removed template / webapp references.
- [x] Updated architecture layers table to reflect models, takeout, cache, places, geo structure.
- [x] Kept style rules, testing, and linting sections intact.

## Review `docs/`

- [x] `docs/index.md` - replaced template overview with library description.
- [x] `docs/getting-started.md` - updated setup steps (GOOGLE_MAPS_API_KEY, no webapp).

## Decide which optional features to keep

### Webapp (FastAPI)

**Decision: No** - `places-tools` is a library, not a webapp.

Removed:
- `src/places_tools/webapp/`
- `src/places_tools/params/webapp/`
- webapp optional dependency group in `pyproject.toml`
- `tests/config/webapp/`, `tests/webapp/`
- `render.yaml`
- `static/`, `templates/`
- `docs/guides/webapp_setup.md`

### MkDocs documentation site

**Decision: Yes** - kept for library documentation.

### Google OAuth and rate limiting

**Decision: No** - removed with webapp above.

### Haystack / AI layer

**Decision: No** - replaced with `httpx` and `pydantic` (Places API HTTP client).

## Update `nokeys.env`

- [x] Replaced template vars with `GOOGLE_MAPS_API_KEY`.

## Update `.github/agents/`

- [x] Updated `AGENTS.md` tech stack reference.
- [x] Updated tech stack strings in all agent `.md` files (removed Haystack/OpenAI, added httpx/Pydantic, bumped to Python 3.14+).

## Clean up scratch_space

`scratch_space/` kept as-is; stale notebooks will be cleaned up as new work begins.

## Update `README.md`

- [x] Replaced template boilerplate with real library description, correct env var, and install steps.

## Set up pre-commit hooks

```bash
uv run pre-commit install
```

## Run the verification suite

```bash
uv run pytest && uv run ruff check . && uv run pyright
```
