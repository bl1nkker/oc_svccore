from oc_svccore.errors.base_error import BaseError


class InvalidDataError(BaseError):
    code = "INVALID_DATA"


class NotFoundError(BaseError):
    code = "NOT_FOUND"


class ConflictError(BaseError):
    code = "CONFLICT"


class UnauthorizedError(BaseError):
    code = "UNAUTHORIZED"


class PermissionDeniedError(BaseError):
    code = "FORBIDDEN"

    def __init__(self, permission: str):
        super().__init__(data={"permission": permission})
        self.permission = permission


class UpstreamError(BaseError):
    code = "UPSTREAM_ERROR"


class UpstreamUnavailableError(UpstreamError):
    code = "UPSTREAM_UNAVAILABLE"
