"""Application instance for uvicorn.

Entry point: ``uvicorn places_tools.webapp.app:app``.
"""

from places_tools.webapp.main import build_app

app = build_app()


if __name__ == "__main__":
    import uvicorn

    from places_tools.params.places_tools_params import get_webapp_params

    params = get_webapp_params()
    uvicorn.run(
        "places_tools.webapp.app:app",
        host=params.host,
        port=params.port,
        reload=params.debug,
    )
