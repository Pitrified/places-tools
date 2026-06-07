# Webapp

## Draft

assess what we have as functionalities in the `places-tools` repo

plan and create a webapp, propose features

- ingest places
- search places - leverage the search engine we have built and some vector searches
- visualize places on a map
- ...

note: no google auth in dev mode, but we can use it in production mode
webapp samples in fastapi-tools and lang-tools (lang tools mostly just shows the no auth approach)

---

## Inventory: what `places-tools` already provides

Reusable building blocks the webapp can wire up directly (no new domain logic required up front):

- **Models** (`src/places_tools/models/`): `Place`, `SavedPlace`, `SavedList`, `LatLng`, `Neighbourhood`, `AddressComponent`, `OpeningHours`. Pydantic-first; safe to serialize to JSON for API responses.
- **Takeout ingestion** (`src/places_tools/takeout/`): `parse_takeout`, CSV + GeoJSON parsers, URL utils. Turns a Google Takeout export into typed `SavedList` objects.
- **Places API clients** (`src/places_tools/places/`): sync + async `FindPlaceClient` / `PlaceDetailsClient`, `enrich_saved_places()`, `EnrichResult`, retryable `http` layer, typed exceptions, `PlaceField` enum, factories.
- **Cache** (`src/places_tools/cache/`): generic `CacheStore[T]` with TTL plus `PlaceCache` / `FindPlaceCache` wrappers - reuse so repeated lookups stay free.
- **Geo utilities** (`src/places_tools/geo/`): `haversine`, `bbox` filtering, `clustering` (neighbourhoods), `distance_matrix`.
- **Params / paths** (`src/places_tools/params/`): `PlacesToolsParams` singleton with env-aware paths; `~/cred/places-tools/.env` already wired for `GOOGLE_MAPS_API_KEY`.

What is **not** present yet and would be new for the webapp:

- No `webapp/` package at all (no FastAPI app factory, routers, templates, static).
- No vector / semantic search component (mentioned in the draft as desired).
- No persistence layer for ingested places beyond JSON cache files.
- No `WebappParams` / `WebappConfig` in `params/` and `config/`.

---

## Proposed webapp plan

### Goals

1. Single FastAPI app that exposes the existing `places-tools` capabilities through HTTP + a light HTMX/Jinja UI.
2. Mirror the architecture conventions of `lang-tools` (no-auth dev path) and `fastapi-tools` (Google OAuth in prod), keeping `BaseModelKwargs`-based configs and the `Singleton` params pattern.
3. Stay personal-scale: SQLite for persistence, file-backed cache reused as-is, map rendering via Leaflet + OpenStreetMap tiles (no extra API key needed for the UI layer).

### Architecture (target tree)

```
src/places_tools/
  config/webapp/                  # CORSConfig, SessionConfig, RateLimitConfig, GoogleOAuthConfig, WebappConfig
  params/webapp_params.py         # WebappParams - dev: no auth, prod: OAuth
  webapp/
    app.py                        # uvicorn entry point: `from .main import create_app; app = create_app()`
    main.py                       # create_app() factory, middleware, routers, static, templates
    core/                         # auth dependency (optional user), settings access
    routers/
      health_router.py
      pages_router.py             # HTMX pages: home, map, list, place detail, ingest
      ingest_router.py            # POST upload Takeout zip/csv/geojson
      places_router.py            # CRUD-ish: list, get by id, enrich, delete
      search_router.py            # text + geo + (later) semantic
      lists_router.py             # SavedList browsing
    services/
      ingest_service.py           # wraps takeout.parse_takeout + enrich pipeline
      places_service.py           # wraps PlaceDetailsClient + PlaceCache
      search_service.py           # text (FTS5), geo (bbox + haversine), vector (phase 2)
      storage_service.py          # SQLite repo for Place / SavedPlace / SavedList
    schemas/                      # request/response Pydantic models (thin wrappers over core models)
  static/                         # Leaflet CSS/JS, app.css, htmx.min.js
  templates/                      # base.html, index.html, map.html, place_detail.html, ingest.html
```

### Phased feature roadmap

**Phase 0 - Scaffolding**
- Add `WebappConfig` + `WebappParams` (dev = no auth, prod = Google OAuth) following the lang-tools / fastapi-tools split.
- Add `webapp/main.py` with `create_app()`, CORS + Session + optional rate limit + Jinja2 + static mount.
- `/health` + base `index.html` template + Leaflet asset wiring.
- Uvicorn entry: `uvicorn places_tools.webapp.app:app --reload`.

**Phase 1 - Ingest**
- `POST /api/ingest/takeout` - accepts a Takeout `.zip`, `.csv`, or `.geojson`; runs `parse_takeout`; stores parsed `SavedList` + `SavedPlace`s in SQLite.
- `POST /api/ingest/enrich?list_id=...` - background-runs `enrich_saved_places()` with the async client + cache; streams progress via SSE or returns a job id.
- HTMX page `/ingest` with drag-and-drop upload + progress bar.

**Phase 2 - Browse + map**
- `GET /api/lists`, `GET /api/lists/{id}`, `GET /api/places/{id}` JSON endpoints.
- `/` home: list of `SavedList`s with counts.
- `/lists/{id}` map view: Leaflet map + sidebar list, markers clustered via `geo/clustering.py`, bbox auto-fit, click a marker to open a detail panel.
- `/places/{id}` detail page: photos (if any), address, opening hours, raw Place JSON tab.

**Phase 3 - Search**
- `GET /api/search?q=...&bbox=...&near=lat,lng&radius_m=...&types=...` combining:
  - text match (name / address / notes) via SQLite FTS5,
  - geo filter via `geo/bbox.py` + `geo/haversine.py`,
  - optional type filter.
- Search bar on every page; results render both as a list and on the map (HTMX-swap).

**Phase 4 - Semantic / vector search (opt-in)**
- Add a `places_tools.embeddings` module (likely depending on `llm-core` `EmbeddingsConfig` so we do not duplicate provider wiring).
- Embed `Place.name + address + notes + types` into a local store (Chroma via `llm-core` `CChroma`, or sqlite-vss to stay zero-service).
- `GET /api/search/semantic?q=...` returning top-k with similarity score; toggle in the search UI to blend keyword + semantic.

**Phase 5 - Quality of life**
- Saved searches / pinned places per user (only meaningful once OAuth is on).
- Export filtered selection back to GeoJSON / CSV.
- Distance-matrix view: pick 2..N places, show pairwise distances via `geo/distance_matrix.py`.
- Neighbourhood view: cluster places via `geo/clustering.py` and render polygons/labels.

### Auth model

- Dev (`ENV_STAGE_TYPE=dev`): no auth, all routes open, a single implicit "local" user owns everything. Mirrors `lang-tools` exactly.
- Prod (`ENV_STAGE_TYPE=prod`): Google OAuth via `GoogleOAuthConfig`, session cookie, allow-list of emails read from env. Mirrors `fastapi-tools`.
- A single `get_current_user()` FastAPI dependency returns either the OAuth user or a fixed local user, so route code is identical in both modes.

### Persistence

- SQLite file under `paths.data_fol / "webapp.db"` (env-aware via `PlacesToolsPaths`).
- Tables: `saved_list`, `saved_place`, `place` (1:1 with enriched Place), `enrich_job`, optional `embedding`.
- Keep the existing `PlaceCache` JSON cache for raw Places API responses (it already works and is independent of the DB).
- Alembic only if/when schemas need to evolve; start with `SQLModel.metadata.create_all()` for speed.

### External dependencies to add

- `fastapi`, `uvicorn[standard]`, `jinja2`, `python-multipart` (uploads), `itsdangerous` (sessions), `authlib` (OAuth, prod only).
- `sqlmodel` (or `sqlalchemy` + `pydantic`); `sqlite-utils` optional for FTS5 setup.
- Phase 4 only: `llm-core` (already in the ecosystem) + `chromadb` or `sqlite-vss`.
- Frontend: vendored `leaflet`, `htmx`, `marker-cluster` plugin in `static/` - no build step.

### Confirmed decisions (from `#askQuestions` round 1)

- **Scope to build now**: Phases 0, 1, 2, 3. Skip Phase 4 (semantic) and Phase 5 (QoL).
- **Persistence**: JSON files on disk, no DB. Reuse the `CacheStore[T]` style under `paths.data_fol / "webapp"`. One JSON file per `SavedList`, one JSON file per `Place` (keyed by `place_id`), plus a small index file. Keep it boring; revisit if/when it hurts.
- **UI stack**: Jinja2 + HTMX + Leaflet (matches `lang-tools`).
- **Map tiles**: OpenStreetMap (no key, attribution required).
- **Vector / semantic search**: skipped for now. Search service stays keyword + geo only.
- **Auth**: both modes from day one. `ENV_STAGE_TYPE=dev` -> implicit local user, all routes open. `ENV_STAGE_TYPE=prod` -> Google OAuth + session cookie + email allow-list. Single `get_current_user()` dependency abstracts the two.

### Implications of "JSON instead of SQLite"

- `services/storage_service.py` becomes a small JSON repo: read/write `SavedList` and `Place` Pydantic models with atomic write (write to `*.tmp`, then `os.replace`).
- Search service loads the index into memory at startup (with `mtime`-based invalidation) and performs:
  - keyword: case-folded substring + token match over `name`, `address`, `notes`, `types`.
  - geo: `geo/bbox.py` then `geo/haversine.py` for `near + radius_m`.
- No FTS5, no migrations, no transactions; perfectly fine at personal scale.
- An upgrade path to SQLite/SQLModel later only touches `storage_service.py` + `search_service.py`.


