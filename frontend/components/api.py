import requests

API_BASE_URL = "http://127.0.0.1:5000/api"


def api_request(method, endpoint, token=None, data=None):
    url = f"{API_BASE_URL}{endpoint}"

    headers = {}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        response = requests.request(
            method=method,
            url=url,
            json=data,
            headers=headers,
            timeout=10
        )

        try:
            result = response.json()
        except ValueError:
            result = {"message": "Invalid server response."}

        return response.status_code, result

    except requests.exceptions.ConnectionError:
        return None, {
            "success": False,
            "message": "Cannot connect to the backend. Please start Flask."
        }

    except requests.exceptions.Timeout:
        return None, {
            "success": False,
            "message": "The server took too long to respond."
        }

    except requests.exceptions.RequestException:
        return None, {
            "success": False,
            "message": "An unexpected connection error occurred."
        }


def register(name, email, password):
    return api_request(
        "POST",
        "/auth/register",
        data={
            "name": name,
            "email": email,
            "password": password
        }
    )


def login(email, password):
    return api_request(
        "POST",
        "/auth/login",
        data={
            "email": email,
            "password": password
        }
    )


def get_current_user(token):
    return api_request(
        "GET",
        "/auth/me",
        token=token
    )