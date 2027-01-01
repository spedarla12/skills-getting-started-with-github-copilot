import pytest


def test_root_redirects_to_static_index(client):
    # Arrange
    # The client fixture provides the FastAPI test client.

    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_test_activity(client, test_activity):
    # Arrange
    # The test_activity fixture adds a predictable activity.

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json()["Test Activity"] == test_activity


def test_signup_adds_participant(client, test_activity):
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.post(
        "/activities/Test%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for Test Activity"
    }
    assert test_activity["participants"] == [email]


def test_signup_for_missing_activity_returns_404(client):
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.post(
        "/activities/Missing%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_duplicate_signup_returns_400(client, test_activity):
    # Arrange
    email = "student@mergington.edu"
    client.post(
        "/activities/Test%20Activity/signup",
        params={"email": email},
    )

    # Act
    response = client.post(
        "/activities/Test%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {"detail": "Student is already signed up"}
    assert test_activity["participants"].count(email) == 1


def test_unregister_removes_participant(client, test_activity):
    # Arrange
    email = "student@mergington.edu"
    test_activity["participants"].append(email)

    # Act
    response = client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from Test Activity"
    }
    assert email not in test_activity["participants"]


def test_unregister_from_missing_activity_returns_404(client):
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.delete(
        "/activities/Missing%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_unregister_missing_participant_returns_404(client, test_activity):
    # Arrange
    email = "missing@mergington.edu"

    # Act
    response = client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Participant not found"}


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("post", "/activities/Test%20Activity/signup"),
        ("delete", "/activities/Test%20Activity/signup"),
    ],
)
def test_missing_email_returns_422(client, test_activity, method, path):
    # Arrange
    # The test_activity fixture provides an existing activity.

    # Act
    response = getattr(client, method)(path)

    # Assert
    assert response.status_code == 422
    assert any(
        error["loc"] == ["query", "email"]
        for error in response.json()["detail"]
    )
