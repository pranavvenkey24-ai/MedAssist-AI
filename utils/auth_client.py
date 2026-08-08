import requests


BACKEND_URL = "http://127.0.0.1:8000"


def register_user(name, email, password):

    response = requests.post(
        f"{BACKEND_URL}/register",
        json={
            "name": name,
            "email": email,
            "password": password
        }
    )

    if response.status_code == 200:
        return True, response.json()

    try:
        return False, response.json().get("detail", "Registration failed")
    except Exception:
        return False, "Registration failed"


def login_user(email, password):

    response = requests.post(
        f"{BACKEND_URL}/login",
        json={
            "email": email,
            "password": password
        }
    )

    if response.status_code == 200:
        return True, response.json()

    try:
        return False, response.json().get("detail", "Login failed")
    except Exception:
        return False, "Login failed"


def get_profile(token):

    response = requests.get(
        f"{BACKEND_URL}/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    if response.status_code == 200:
        return True, response.json()

    return False, "Authentication failed"