import pytest

from oc_svccore.testing import assert_problem

NOTES = "/rest/api/1/notes"


def test_unknown_path_is_a_problem(client):
    assert_problem(client.get("/rest/api/1/no-such-path"), 404, "NOT_FOUND")


def test_wrong_method_is_a_problem(client, writer):
    assert_problem(client.delete(NOTES, headers=writer), 405, "METHOD_NOT_ALLOWED")


def test_malformed_json_is_a_problem(client, writer):
    r = client.post(NOTES, data="{", content_type="application/json", headers=writer)
    assert_problem(r, 400, "BAD_REQUEST")


def test_missing_token_is_a_problem(client):
    assert_problem(client.get(NOTES), 401, "UNAUTHORIZED")


def test_service_errors_are_problems_with_a_text_and_a_translation_key(client, writer):
    r = client.get(f"{NOTES}/999999", headers=writer)
    assert_problem(r, 404, "NOTE_NOT_FOUND")
    assert (r.json["detail"], r.json["messageKey"]) == ("Note not found", "_err_msg_note_not_found")


@pytest.mark.parametrize("query", ["page=-1", "size=0", "size=501"])
def test_page_and_size_out_of_range_are_rejected(client, writer, query):
    assert_problem(client.get(f"{NOTES}?{query}", headers=writer), 400, "VALIDATION")
