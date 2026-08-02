import requests

API_BASE = "http://127.0.0.1:8000"


def create_user(username, email, password, confirm_password):
    username = (username or "").strip()
    email = (email or "").strip()
    password = password or ""
    confirm_password = confirm_password or ""

    if not username or not email or not password or not confirm_password:
        return False, "Please fill in every field."

    if password != confirm_password:
        return False, "Passwords do not match."

    try:
        response = requests.post(
            f"{API_BASE}/auth/signup",
            json={"username": username, "email": email, "password": password},
            timeout=10,
        )
    except requests.exceptions.ConnectionError:
        return False, (
            "Could not connect to the backend. Please make sure your FastAPI "
            "backend is running on http://127.0.0.1:8000."
        )

    if response.status_code == 200:
        return True, "Account created. You can now log in."

    try:
        detail = response.json().get("detail", "Signup failed.")
    except Exception:
        detail = "Signup failed."

    return False, detail


def authenticate_user(identifier, password):
    identifier = (identifier or "").strip()
    password = password or ""

    if not identifier or not password:
        return False, None, "Please enter your username/email and password."

    try:
        response = requests.post(
            f"{API_BASE}/auth/login",
            json={"identifier": identifier, "password": password},
            timeout=10,
        )
    except requests.exceptions.ConnectionError:
        return False, None, (
            "Could not connect to the backend. Please make sure your FastAPI "
            "backend is running on http://127.0.0.1:8000."
        )

    if response.status_code == 200:
        data = response.json()
        user = {
            "username": data["user"]["username"],
            "email": data["user"]["email"],
            "token": data["access_token"],
        }
        return True, user, None

    try:
        detail = response.json().get("detail", "Login failed.")
    except Exception:
        detail = "Login failed."

    return False, None, detail