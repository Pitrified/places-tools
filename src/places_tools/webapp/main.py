"""FastAPI application factory for places_tools."""

from fastapi import FastAPI
from fastapi_tools import create_app

from places_tools.params.places_tools_params import get_places_tools_paths
from places_tools.params.places_tools_params import get_webapp_params
from places_tools.webapp.routers.ingest_router import router as ingest_router
from places_tools.webapp.routers.lists_router import router as lists_router
from places_tools.webapp.routers.pages_router import router as pages_router
from places_tools.webapp.routers.places_router import router as places_router
from places_tools.webapp.routers.search_router import router as search_router


def build_app() -> FastAPI:
    """Build the FastAPI application using fastapi-tools.

    Returns:
        Configured FastAPI application instance.
    """
    params = get_webapp_params()
    config = params.to_config()
    paths = get_places_tools_paths()

    paths.webapp_data_fol.mkdir(parents=True, exist_ok=True)
    paths.static_fol.mkdir(parents=True, exist_ok=True)
    paths.templates_fol.mkdir(parents=True, exist_ok=True)

    return create_app(
        config=config,
        extra_routers=[
            pages_router,
            ingest_router,
            lists_router,
            places_router,
            search_router,
        ],
        static_dir=paths.static_fol,
        templates_dir=paths.templates_fol,
    )
