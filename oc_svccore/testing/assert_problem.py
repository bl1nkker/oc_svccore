import re
from http import HTTPStatus

from werkzeug.test import TestResponse

_ERROR_CODE = re.compile(r"[A-Z][A-Z0-9_]*")
_TRACE_ID = re.compile(r"[0-9a-f]{32}")


def assert_problem(response: TestResponse, status: int, error_code: str) -> None:
    body = response.get_json(silent=True)
    assert response.status_code == status, f"status is {response.status_code}, not {status}: {body}"
    assert response.mimetype == "application/problem+json", f"Content-Type is {response.mimetype}"
    assert body["status"] == status, f"status in the body is {body['status']}, not {status}"
    assert body["title"] == HTTPStatus(status).phrase, f"title is {body['title']!r}"
    assert body["type"], "type is empty"
    assert body["detail"], "detail is empty"
    assert body["errorCode"] == error_code, f"errorCode is {body['errorCode']}, not {error_code}"
    assert _ERROR_CODE.fullmatch(error_code), f"errorCode {error_code!r} is not a name in UPPER_SNAKE_CASE"
    assert "traceId" not in body, "the trace id belongs in X-Request-ID, not in the body"
    request_id = response.headers.get("X-Request-ID", "")
    assert _TRACE_ID.fullmatch(request_id), f"X-Request-ID is {request_id!r}, not a trace id"
