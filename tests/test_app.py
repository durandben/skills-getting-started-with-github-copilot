from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def client(monkeypatch):
    activity_name = "Chess Club"
    monkeypatch.setattr(
        app_module,
        "activities",
        {
            activity_name: {
                "description": "Practice chess",
                "schedule": "Fridays",
                "max_participants": 12,
                "participants": ["existing@student.edu"],
            }
        },
    )
    return TestClient(app_module.app)


def test_get_activities_returns_activity_details(client):
    # Arrange
    expected_activities = {
        "Chess Club": {
            "description": "Practice chess",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": ["existing@student.edu"],
        }
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected_activities


def test_signup_adds_participant(client):
    # Arrange
    activity_path = quote("Chess Club", safe="")
    email = "new@student.edu"

    # Act
    response = client.post(
        f"/activities/{activity_path}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Chess Club"}
    assert app_module.activities["Chess Club"]["participants"] == [
        "existing@student.edu",
        email,
    ]


def test_signup_returns_not_found_for_unknown_activity(client):
    # Arrange
    activity_path = quote("Unknown Club", safe="")

    # Act
    response = client.post(
        f"/activities/{activity_path}/signup",
        params={"email": "new@student.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_signup_rejects_duplicate_participant(client):
    # Arrange
    activity_path = quote("Chess Club", safe="")

    # Act
    response = client.post(
        f"/activities/{activity_path}/signup",
        params={"email": "existing@student.edu"},
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student is already signed up for this activity"
    }
    assert app_module.activities["Chess Club"]["participants"] == [
        "existing@student.edu"
    ]


def test_unregister_removes_participant(client):
    # Arrange
    activity_path = quote("Chess Club", safe="")
    email = "existing@student.edu"

    # Act
    response = client.delete(
        f"/activities/{activity_path}/unregister",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Chess Club"}
    assert app_module.activities["Chess Club"]["participants"] == []


def test_unregister_returns_not_found_for_unknown_activity(client):
    # Arrange
    activity_path = quote("Unknown Club", safe="")

    # Act
    response = client.delete(
        f"/activities/{activity_path}/unregister",
        params={"email": "existing@student.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_unregister_rejects_non_participant(client):
    # Arrange
    activity_path = quote("Chess Club", safe="")

    # Act
    response = client.delete(
        f"/activities/{activity_path}/unregister",
        params={"email": "not-registered@student.edu"},
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student is not signed up for this activity"
    }
