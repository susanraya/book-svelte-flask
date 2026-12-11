"""The baseline tests the scaffold ships with.

The platform installs this tree and runs `pytest` against it, so there has to be
something green to run before an agent has written anything.
"""

import importlib
import pkgutil

from flask import Blueprint

import app.routes
from app import create_app

client = create_app().test_client()


def test_health_reports_ok() -> None:
    """A failure here means the application does not import or does not start."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_the_openapi_document_builds() -> None:
    """The frontend's typed client is generated from this document."""
    assert "paths" in client.application.api_doc


def test_every_blueprint_is_registered() -> None:
    """A blueprint that `create_app()` never registers answers 404 on every route."""
    registered = client.application.blueprints
    for module in pkgutil.iter_modules(app.routes.__path__):
        routes = importlib.import_module(f"app.routes.{module.name}")
        for name, value in vars(routes).items():
            if isinstance(value, Blueprint):
                assert value.name in registered, (
                    f"app/routes/{module.name}.py: {name} is not registered in create_app()"
                )
