def register_and_login(client, name, email):
    client.post("/api/auth/register", json={
        "name": name,
        "email": email,
        "password": "StrongPass123"
    })

    response = client.post("/api/auth/login", json={
        "email": email,
        "password": "StrongPass123"
    })

    return response.get_json()["access_token"]


def test_create_course(client):
    token = register_and_login(
        client, "Areeba", "areeba@example.com"
    )

    response = client.post(
        "/api/courses/",
        json={
            "course_name": "Software Engineering",
            "course_code": "CS501"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 201
    assert response.get_json()["success"] is True


def test_get_courses(client):
    token = register_and_login(
        client, "Areeba", "areeba@example.com"
    )

    client.post(
        "/api/courses/",
        json={"course_name": "Database Systems"},
        headers={"Authorization": f"Bearer {token}"}
    )

    response = client.get(
        "/api/courses/",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert len(response.get_json()["courses"]) == 1


def test_update_course(client):
    token = register_and_login(
        client, "Areeba", "areeba@example.com"
    )

    create_response = client.post(
        "/api/courses/",
        json={"course_name": "Old Course"},
        headers={"Authorization": f"Bearer {token}"}
    )

    course_id = create_response.get_json()["course_id"]

    response = client.put(
        f"/api/courses/{course_id}",
        json={
            "course_name": "Updated Course",
            "course_code": "CS502"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_delete_course(client):
    token = register_and_login(
        client, "Areeba", "areeba@example.com"
    )

    create_response = client.post(
        "/api/courses/",
        json={"course_name": "Temporary Course"},
        headers={"Authorization": f"Bearer {token}"}
    )

    course_id = create_response.get_json()["course_id"]

    response = client.delete(
        f"/api/courses/{course_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_create_course_without_token(client):
    response = client.post(
        "/api/courses/",
        json={"course_name": "Unauthorized Course"}
    )

    assert response.status_code == 401


def test_user_cannot_access_another_users_course(client):
    token_a = register_and_login(
        client, "Areeba", "areeba@example.com"
    )

    token_b = register_and_login(
        client, "Tooba", "tooba@example.com"
    )

    create_response = client.post(
        "/api/courses/",
        json={"course_name": "Areeba's Course"},
        headers={"Authorization": f"Bearer {token_a}"}
    )

    course_id = create_response.get_json()["course_id"]

    response = client.put(
        f"/api/courses/{course_id}",
        json={"course_name": "Unauthorized Update"},
        headers={"Authorization": f"Bearer {token_b}"}
    )

    assert response.status_code == 404

    response = client.delete(
        f"/api/courses/{course_id}",
        headers={"Authorization": f"Bearer {token_b}"}
    )

    assert response.status_code == 404
