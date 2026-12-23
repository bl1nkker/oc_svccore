from oc_svccore.errors import ConflictError, NotFoundError


class NoteNotFoundError(NotFoundError):
    code = "NOTE_NOT_FOUND"


class NoteTitleTakenError(ConflictError):
    code = "NOTE_TITLE_TAKEN"
