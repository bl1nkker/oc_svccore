from pydantic import ValidationError

from oc_svccore.errors import InvalidDataError


class ValidationFailedError(InvalidDataError):
    code = "VALIDATION"
    detail = "Some fields are not valid"

    @classmethod
    def from_pydantic(cls, e: ValidationError) -> "ValidationFailedError":
        return cls(errors=[
            {"field": _field(err["loc"]), "detail": err["msg"], "messageKey": f"_err_msg_{err['type']}"}
            for err in e.errors()
        ])


def _field(loc: tuple[int | str, ...]) -> str:
    return "".join(f"[{part}]" if isinstance(part, int) else f".{part}" for part in loc).lstrip(".")
