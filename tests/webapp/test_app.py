"""Smoke tests for the FastAPI app boot + key routes."""

from __future__ import annotations

import importlib
from pathlib import Path

import pytest

# These imports may fail if the `webapp` extra is not installed; skip in that case.
fastapi_tools = pytest.importorskip("fastapi_tools")
TestClient = pytest.importorskip("fastapi.testclient").TestClient

from places_tools.metaclasses.singleton import Singleton  # noqa: E402
from places_tools.params.places_tools_params import PlacesToolsParams  # noqa: E402
from places_tools.webapp.core import dependencies as deps_mod  # noqa: E402


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> object:
    """Build the app against a tmp data folder and return a TestClient."""
    monkeypatch.setenv("ENV_STAGE_TYPE", "dev")
    monkeypatch.setenv("ENV_LOCATION_TYPE", "local")
    monkeypatch.setenv("WEBAPP_DEBUG", "true")

    # Reset singletons so paths pick up the test env.
    Singleton._instances.pop(PlacesToolsParams, None)  # type: ignore[arg-type]
    deps_mod.get_storage_service.cache_clear()

    # Redirect webapp data folder to tmp.
    params = PlacesToolsParams()
    params.paths.webapp_data_fol = tmp_path / "webapp"
    params.paths.webapp_data_fol.mkdir(parents=True, exist_ok=True)

    main_mod = importlib.import_module("places_tools.webapp.main")
    app = main_mod.build_app()
    with TestClient(app) as c:
        yield c

    Singleton._instances.pop(PlacesToolsParams, None)  # type: ignore[arg-type]
    deps_mod.get_storage_service.cache_clear()


def test_health(client: object) -> None:
    resp = client.get("/health")  # type: ignore[attr-defined]
    assert resp.status_code == 200


def test_home_page(client: object) -> None:
    resp = client.get("/")  # type: ignore[attr-defined]
    assert resp.status_code == 200
    assert "Stored lists" in resp.text


def test_ingest_csv(client: object) -> None:
    csv_body = (
        b"Title,Note,URL,Comment\n"
        b'"Duomo","tip","https://maps.google.com/?cid=123",""\n'
    )
    files = {"file": ("places.csv", csv_body, "text/csv")}
    resp = client.post(  # type: ignore[attr-defined]
        "/api/ingest/takeout",
        files=files,
        data={"list_name": "Test"},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["name"] == "Test"
    assert body["place_count"] >= 1


def test_search_empty(client: object) -> None:
    resp = client.get("/api/search", params={"q": "nothing"})  # type: ignore[attr-defined]
    assert resp.status_code == 200
    assert resp.json()["count"] == 0
