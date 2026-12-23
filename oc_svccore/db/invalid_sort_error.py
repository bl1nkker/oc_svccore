from oc_svccore.errors import InvalidDataError


class InvalidSortError(InvalidDataError):
    code = "INVALID_SORT"
    detail = "Sort must be <field>,asc or <field>,desc by an allowed field"
