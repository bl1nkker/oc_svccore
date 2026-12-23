from pathlib import Path

from oc_svccore.testing import assert_spec

SPEC = Path(__file__).resolve().parent.parent / "spec" / "openapi.yaml"


def test_without_a_session_notes_and_me_are_401(bff):
    client = bff.test_client()
    for path in ("/rest/api/1/notes", "/auth/me"):
        r = client.get(path)
        assert r.status_code == 401, path
        assert r.json["messageKey"] == "_err_msg_no_session"


def test_signed_in_user_sees_notes_read_by_the_service_account(user, notes):
    assert user.get("/auth/me").json["username"] == "someone"
    r = user.get("/rest/api/1/notes")
    assert r.status_code == 200
    assert r.json["seenBy"] == "svc-notes-bff"
    assert notes.calls == [{"page": "0", "size": "50"}]


def test_page_and_sort_reach_notes(user, notes):
    user.get("/rest/api/1/notes?page=2&size=10&sort=createdAt,desc&other=x")
    assert notes.calls == [{"page": "2", "size": "10", "sort": "createdAt,desc"}]


def test_page_size_over_the_limit_stops_in_the_bff(user, notes):
    r = user.get("/rest/api/1/notes?size=501")
    assert r.status_code == 400
    assert r.json["errors"][0]["field"] == "size"
    assert notes.calls == []


def test_a_wrong_sort_comes_back_as_notes_answered(user):
    r = user.get("/rest/api/1/notes?sort=author,asc")
    assert r.status_code == 400
    assert (r.json["errorCode"], r.json["messageKey"]) == ("INVALID_SORT", "_err_msg_invalid_sort")
    assert r.json["data"] == {"sort": "author,asc", "allowed": ["createdAt", "id", "title"]}


def test_fields_notes_refused_come_back_in_errors(user):
    r = user.get("/rest/api/1/notes?search=refused")
    assert r.status_code == 400
    assert (r.json["errorCode"], r.json["detail"]) == ("VALIDATION", "Bad search")
    assert r.json["errors"] == [{"field": "search", "detail": "Too vague", "messageKey": "_err_msg_too_vague"}]


def test_notes_down_is_503(make_bff, signed_in):
    r = signed_in(make_bff("http://127.0.0.1:1")).get("/rest/api/1/notes")
    assert r.status_code == 503
    assert r.json["messageKey"] == "_err_msg_notes_unavailable"


def test_notes_refusing_the_bff_is_502(make_bff, signed_in, foreign_notes):
    r = signed_in(make_bff(foreign_notes.url)).get("/rest/api/1/notes")
    assert r.status_code == 502
    assert (r.json["messageKey"], r.json["data"]) == ("_err_msg_notes_rejected", {"status": 401})


def test_health_checks_notes(make_bff, notes):
    assert make_bff(notes.url).test_client().get("/health").json == {"status": "UP", "checks": {"notes": "UP"}}
    r = make_bff("http://127.0.0.1:1").test_client().get("/health")
    assert r.status_code == 503 and r.json["checks"] == {"notes": "DOWN"}


def test_routes_match_the_spec(bff):
    assert_spec(bff, SPEC)
