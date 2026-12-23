import json
import logging
from http import HTTPStatus

from flask import Flask, Response
from werkzeug.exceptions import HTTPException

from oc_svccore.errors import (
    BaseError,
    ConflictError,
    InvalidDataError,
    NotFoundError,
    PermissionDeniedError,
    UnauthorizedError,
    UpstreamError,
    UpstreamUnavailableError,
)

log = logging.getLogger(__name__)

DEFAULT_STATUSES: dict[type[BaseError], int] = {
    BaseError: 400,
    InvalidDataError: 400,
    UnauthorizedError: 401,
    PermissionDeniedError: 403,
    NotFoundError: 404,
    ConflictError: 409,
    UpstreamError: 502,
    UpstreamUnavailableError: 503,
}


def register_error_handlers(app: Flask, errors_mapping: dict[type[BaseError], int] | None = None) -> None:
    statuses = {**DEFAULT_STATUSES, **(errors_mapping or {})}
    app.register_error_handler(BaseError, _base_error_handler(statuses))
    app.register_error_handler(HTTPException, _http_exception_handler)
    app.register_error_handler(Exception, _unhandled_error_handler)


def _problem(exc: BaseError, status: int) -> Response:
    body = {
        "type": "about:blank",
        "title": HTTPStatus(status).phrase,
        "status": status,
        "detail": exc.detail,
        "errorCode": exc.code,
        "messageKey": exc.message,
    }
    if exc.errors:
        body["errors"] = exc.errors
    if exc.data:
        body["data"] = exc.data
    return Response(json.dumps(body), status=status, mimetype="application/problem+json")


def _status_for(exc: BaseError, statuses: dict[type[BaseError], int]) -> int:
    for cls in type(exc).__mro__:
        if cls in statuses:
            return statuses[cls]
    return 400


def _base_error_handler(statuses: dict[type[BaseError], int]):
    def handle(exc: BaseError):
        status = _status_for(exc, statuses)
        if status >= 500:
            log.error(exc.message, exc_info=exc)
        return _problem(exc, status)

    return handle


def _http_exception_handler(exc: HTTPException):
    if exc.code >= 500:
        log.error(exc.description or exc.name, exc_info=exc)
    response = _problem(BaseError(code=HTTPStatus(exc.code).name), exc.code)
    response.headers.extend((name, value) for name, value in exc.get_headers() if name != "Content-Type")
    return response


def _unhandled_error_handler(exc: Exception):
    log.error("unhandled error", exc_info=exc)
    return _problem(BaseError(code="INTERNAL", detail="Internal error"), 500)
