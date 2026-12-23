from typing import Any

_KEY_PREFIX = "_err_msg_"


class BaseError(Exception):
    code = "ERROR"
    message: str | None = None
    detail: str | None = None

    def __init__(
        self,
        message: str | None = None,
        *,
        code: str | None = None,
        detail: str | None = None,
        data: dict[str, Any] | None = None,
        errors: list[dict[str, str]] | None = None,
    ):
        self.code = code or self.code
        self.message = message or self.message or f"{_KEY_PREFIX}{self.code.lower()}"
        self.detail = detail or self.detail or text_of(self.message)
        self.data = data or {}
        self.errors = errors or []
        super().__init__(self.message)


def text_of(message_key: str) -> str:
    return message_key.removeprefix(_KEY_PREFIX).replace("_", " ").capitalize()
