def create(client, headers, title):
    return client.post("/rest/api/1/notes", json={"title": title}, headers=headers)


def test_create_note_as_writer_returns_201_with_author(client, writer):
    r = create(client, writer, "first")
    assert r.status_code == 201
    assert set(r.json) == {"id", "title", "author", "createdAt"}
    assert r.json["title"] == "first"
    assert r.json["author"] == "writer"


def test_create_note_without_token_returns_401(client):
    r = client.post("/rest/api/1/notes", json={"title": "first"})
    assert r.status_code == 401
    assert r.json["messageKey"] == "_err_msg_missing_token"


def test_create_note_without_permission_returns_403(client, reader):
    r = create(client, reader, "first")
    assert r.status_code == 403
    assert r.json["data"] == {"permission": "notes.write"}
    assert r.json["messageKey"] == "_err_msg_forbidden"


def test_create_note_with_taken_title_returns_409(client, writer):
    create(client, writer, "dup")
    r = create(client, writer, "dup")
    assert r.status_code == 409
    assert r.json["errorCode"] == "NOTE_TITLE_TAKEN"
    assert r.json["messageKey"] == "_err_msg_note_title_taken"


def test_create_note_with_empty_title_returns_400(client, writer):
    r = create(client, writer, "")
    assert r.status_code == 400
    assert r.json["errorCode"] == "VALIDATION"
    assert r.json["messageKey"] == "_err_msg_validation"
    assert r.json["errors"] == [{"field": "title", "detail": "String should have at least 1 character", "messageKey": "_err_msg_string_too_short"}]


def test_get_note_returns_it(client, writer, reader):
    created = create(client, writer, "first").json
    r = client.get(f"/rest/api/1/notes/{created['id']}", headers=reader)
    assert r.status_code == 200
    assert r.json == created


def test_get_missing_note_returns_404(client, reader):
    r = client.get("/rest/api/1/notes/999999", headers=reader)
    assert r.status_code == 404
    assert r.json["errorCode"] == "NOTE_NOT_FOUND"
    assert r.json["messageKey"] == "_err_msg_note_not_found"


def test_list_notes_is_paged_and_sorted(client, writer, reader):
    for title in ("b", "c", "a"):
        create(client, writer, title)
    r = client.get("/rest/api/1/notes", query_string={"sort": "title,desc", "page": 0, "size": 2}, headers=reader)
    assert r.status_code == 200
    assert (r.json["number"], r.json["size"], r.json["totalElements"], r.json["totalPages"]) == (0, 2, 3, 2)
    assert [n["title"] for n in r.json["content"]] == ["c", "b"]
    r = client.get("/rest/api/1/notes", query_string={"sort": "title,desc", "page": 1, "size": 2}, headers=reader)
    assert [n["title"] for n in r.json["content"]] == ["a"]


def test_list_notes_rejects_an_unknown_sort_field(client, reader):
    r = client.get("/rest/api/1/notes", query_string={"sort": "author,asc"}, headers=reader)
    assert r.status_code == 400
    assert r.json["errorCode"] == "INVALID_SORT"
    assert r.json["data"] == {"sort": "author,asc", "allowed": ["createdAt", "id", "title"]}
