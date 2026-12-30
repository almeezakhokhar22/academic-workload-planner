def register_and_login(client, email):
    client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": email,
            "password": "password123"
        }
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": email,
            "password": "password123"
        }
    )

    return response.get_json()["access_token"]


def create_course(client, token):
    response = client.post(
        "/api/courses/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "course_name": "Software Engineering",
            "course_code": "SE101"
        }
    )

    return response.get_json()["course_id"]


def create_task(client, token, course_id):
    return client.post(
        "/api/tasks/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "course_id": course_id,
            "title": "Complete project",
            "description": "Finish the project assignment",
            "deadline": "2027-01-15",
            "importance": 8,
            "estimated_hours": 5
        }
    )


def test_create_task(client):
    token = register_and_login(client, "task1@example.com")
    course_id = create_course(client, token)

    response = create_task(client, token, course_id)

    assert response.status_code == 201
    assert response.get_json()["success"] is True


def test_get_all_tasks(client):
    token = register_and_login(client, "task2@example.com")
    course_id = create_course(client, token)

    create_task(client, token, course_id)

    response = client.get(
        "/api/tasks/",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert len(response.get_json()["tasks"]) == 1


def test_update_task(client):
    token = register_and_login(client, "task3@example.com")
    course_id = create_course(client, token)

    task_response = create_task(client, token, course_id)
    task_id = task_response.get_json()["task_id"]

    response = client.put(
        f"/api/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Updated project",
            "description": "Updated description",
            "deadline": "2027-01-20",
            "importance": 7,
            "estimated_hours": 4
        }
    )

    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_update_task_status(client):
    token = register_and_login(client, "task4@example.com")
    course_id = create_course(client, token)

    task_response = create_task(client, token, course_id)
    task_id = task_response.get_json()["task_id"]

    response = client.patch(
        f"/api/tasks/{task_id}/status",
        headers={"Authorization": f"Bearer {token}"},
        json={"status": "In Progress"}
    )

    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_delete_task(client):
    token = register_and_login(client, "task5@example.com")
    course_id = create_course(client, token)

    task_response = create_task(client, token, course_id)
    task_id = task_response.get_json()["task_id"]

    response = client.delete(
        f"/api/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200


def test_create_task_without_token(client):
    response = client.post(
        "/api/tasks/",
        json={}
    )

    assert response.status_code == 401


def test_reject_invalid_importance(client):
    token = register_and_login(client, "task6@example.com")
    course_id = create_course(client, token)

    response = client.post(
        "/api/tasks/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "course_id": course_id,
            "title": "Invalid task",
            "deadline": "2027-01-15",
            "importance": 9,
            "estimated_hours": 3
        }
    )

    assert response.status_code == 400


def test_reject_invalid_estimated_hours(client):
    token = register_and_login(client, "task7@example.com")
    course_id = create_course(client, token)

    response = client.post(
        "/api/tasks/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "course_id": course_id,
            "title": "Invalid task",
            "deadline": "2027-01-15",
            "importance": 5,
            "estimated_hours": -2
        }
    )

    assert response.status_code == 400


def test_user_cannot_create_task_in_another_users_course(client):
    token_a = register_and_login(client, "owner@example.com")
    token_b = register_and_login(client, "other@example.com")

    course_id = create_course(client, token_a)

    response = create_task(client, token_b, course_id)

    assert response.status_code == 404


def test_user_cannot_update_another_users_task(client):
    token_a = register_and_login(client, "owner2@example.com")
    token_b = register_and_login(client, "other2@example.com")

    course_id = create_course(client, token_a)
    task_id = create_task(client, token_a, course_id).get_json()["task_id"]

    response = client.put(
        f"/api/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token_b}"},
        json={
            "title": "Unauthorized update",
            "description": "",
            "deadline": "2027-01-20",
            "importance": 5,
            "estimated_hours": 2
        }
    )

    assert response.status_code == 404


def test_user_cannot_delete_another_users_task(client):
    token_a = register_and_login(client, "owner3@example.com")
    token_b = register_and_login(client, "other3@example.com")

    course_id = create_course(client, token_a)
    task_id = create_task(client, token_a, course_id).get_json()["task_id"]

    response = client.delete(
        f"/api/tasks/{task_id}",
        headers={"Authorization": f"Bearer {token_b}"}
    )

    assert response.status_code == 404
