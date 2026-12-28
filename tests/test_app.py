from copy import deepcopy
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def restore_activities():
    original_activities = deepcopy(activities)
    yield
    activities.clear()
    activities.update(original_activities)


def activity_path(activity_name):
    return f"/activities/{quote(activity_name, safe='')}"


def test_get_activities_returns_activity_and_participant_data(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json()["Chess Club"]["participants"] == [
        "michael@mergington.edu",
        "daniel@mergington.edu",
    ]


def test_signup_adds_new_participant(client):
    email = "new.student@mergington.edu"

    response = client.post(
        f"{activity_path('Chess Club')}/signup",
        params={"email": email},
    )

    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Chess Club"}
    assert email in client.get("/activities").json()["Chess Club"]["participants"]


def test_signup_rejects_duplicate_participant(client):
    email = "michael@mergington.edu"

    response = client.post(
        f"{activity_path('Chess Club')}/signup",
        params={"email": email},
    )

    assert response.status_code == 400
    assert email in client.get("/activities").json()["Chess Club"]["participants"]


def test_signup_returns_not_found_for_unknown_activity(client):
    response = client.post(
        f"{activity_path('Unknown Club')}/signup",
        params={"email": "new.student@mergington.edu"},
    )

    assert response.status_code == 404


def test_unregister_removes_participant(client):
    email = "michael@mergington.edu"

    response = client.delete(
        f"{activity_path('Chess Club')}/participants",
        params={"email": email},
    )

    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Chess Club"}
    assert email not in client.get("/activities").json()["Chess Club"]["participants"]


def test_unregister_returns_not_found_for_unknown_activity(client):
    response = client.delete(
        f"{activity_path('Unknown Club')}/participants",
        params={"email": "new.student@mergington.edu"},
    )

    assert response.status_code == 404


def test_unregister_returns_not_found_for_unregistered_participant(client):
    response = client.delete(
        f"{activity_path('Chess Club')}/participants",
        params={"email": "new.student@mergington.edu"},
    )

    assert response.status_code == 404
