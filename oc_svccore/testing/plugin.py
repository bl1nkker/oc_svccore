from importlib.util import find_spec

import pytest
from flask import Flask
from flask.testing import FlaskClient
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider

from oc_svccore.testing.issuer import Issuer

if find_spec("sqlalchemy"):
    from oc_svccore.testing.db import db_engine, db_migrations, db_session  # noqa: F401


# A service gets its tracer from logging.setup, which tests do not call. Without one there is no X-Request-ID.
@pytest.fixture(scope="session", autouse=True)
def _tracer() -> None:
    if not isinstance(trace.get_tracer_provider(), TracerProvider):
        trace.set_tracer_provider(TracerProvider())


@pytest.fixture(scope="session")
def issuer() -> Issuer:
    return Issuer()


@pytest.fixture
def client(app: Flask) -> FlaskClient:
    app.testing = True
    return app.test_client()
