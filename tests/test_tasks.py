from tests.helpers import auth_headers

TASK = {"title": "Buy milk", "description": "Two bottles"}


def assert_not_found(response, task_id):
    assert response.status_code == 404
    assert response.json() == {
        "error": "NotFoundError",
        "message": f"Task {task_id} not found",
        "status_code": 404,
    }


def test_create_task(client, capsys):
    headers = auth_headers(client)

    response = client.post("/tasks/", json=TASK, headers=headers)

    assert response.status_code == 201
    assert response.json() == {"id": 1, **TASK, "completed": False, "owner_id": 1}
    # The background task has run
    assert "[notification] sara created task 1: Buy milk" in capsys.readouterr().out


def test_list_and_get_tasks(client):
    headers = auth_headers(client)
    first = client.post("/tasks/", json=TASK, headers=headers).json()
    second = client.post("/tasks/", json={"title": "Study"}, headers=headers).json()

    tasks = client.get("/tasks/", headers=headers)
    assert tasks.status_code == 200
    assert tasks.json() == [first, second]

    task = client.get(f"/tasks/{second['id']}", headers=headers)
    assert task.status_code == 200
    assert task.json() == second


def test_patch_changes_only_the_fields_sent(client):
    headers = auth_headers(client)
    task = client.post("/tasks/", json=TASK, headers=headers).json()

    response = client.patch("/tasks/1", json={"completed": True}, headers=headers)
    assert response.status_code == 200
    assert response.json() == {**task, "completed": True}

    response = client.patch("/tasks/1", json={"description": None}, headers=headers)
    assert response.json() == {**task, "completed": True, "description": None}


def test_invalid_task_data_returns_422(client):
    headers = auth_headers(client)
    client.post("/tasks/", json=TASK, headers=headers)

    for body in (
        {},
        {"title": ""},
        {"title": "   "},
        {"title": "x" * 201},
        {"title": "ok", "description": "x" * 501},
    ):
        assert client.post("/tasks/", json=body, headers=headers).status_code == 422

    for body in ({"title": None}, {"completed": None}, {"title": " "}):
        assert client.patch("/tasks/1", json=body, headers=headers).status_code == 422


def test_delete_task(client):
    headers = auth_headers(client)
    client.post("/tasks/", json=TASK, headers=headers)

    response = client.delete("/tasks/1", headers=headers)

    assert response.status_code == 200
    assert response.json() == {"message": "Task 1 deleted"}
    assert_not_found(client.get("/tasks/1", headers=headers), 1)


def test_suggest(client):
    headers = auth_headers(client)
    client.post("/tasks/", json=TASK, headers=headers)

    response = client.get("/tasks/1/suggest", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"task_id", "task_title", "suggestion", "source", "note"}
    assert body["task_id"] == 1
    assert body["task_title"] == "Buy milk"
    assert body["source"] == "mock-ai"


def test_every_task_endpoint_requires_a_token(client):
    responses = [
        client.post("/tasks/", json=TASK),
        client.get("/tasks/"),
        client.get("/tasks/1"),
        client.patch("/tasks/1", json={"completed": True}),
        client.delete("/tasks/1"),
        client.get("/tasks/1/suggest"),
    ]
    assert [response.status_code for response in responses] == [401] * 6


def test_users_cannot_access_each_others_tasks(client):
    sara = auth_headers(client, "sara")
    ali = auth_headers(client, "ali")
    task = client.post("/tasks/", json=TASK, headers=sara).json()

    assert client.get("/tasks/", headers=ali).json() == []
    # The same answer as for a task that does not exist
    assert_not_found(client.get("/tasks/1", headers=ali), 1)
    assert_not_found(client.get("/tasks/1/suggest", headers=ali), 1)
    assert_not_found(client.patch("/tasks/1", json={"title": "x"}, headers=ali), 1)
    assert_not_found(client.delete("/tasks/1", headers=ali), 1)

    # Sara's task was not changed
    assert client.get("/tasks/1", headers=sara).json() == task
