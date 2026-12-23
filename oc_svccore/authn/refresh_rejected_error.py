from oc_svccore.errors import UnauthorizedError


class RefreshRejectedError(UnauthorizedError):
    code = "SESSION_ENDED"
