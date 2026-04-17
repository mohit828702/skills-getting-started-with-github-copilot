"""
Tests for POST /activities/{activity_name}/signup endpoint.
Uses AAA (Arrange-Act-Assert) pattern to structure test cases.
"""

import pytest


def test_signup_success(client):
    """
    Test successful signup for an activity.
    
    AAA:
    - Arrange: Prepare test email and activity name
    - Act: Post signup request
    - Assert: Status is 200 and email is added to participants
    """
    # Arrange
    email = "newstudent@mergington.edu"
    activity_name = "Chess Club"
    
    # Act
    response = client.post(
        f"/activities/{activity_name}/signup?email={email}",
        params={"email": email}
    )
    
    # Assert
    assert response.status_code == 200
    assert "Signed up" in response.json()["message"]
    
    # Verify participant was added
    activities_response = client.get("/activities")
    activities = activities_response.json()
    assert email in activities[activity_name]["participants"]


def test_signup_activity_not_found(client):
    """
    Test signup fails with 404 when activity doesn't exist.
    
    AAA:
    - Arrange: Use invalid activity name
    - Act: Post signup request
    - Assert: Returns 404 and error message
    """
    # Arrange
    email = "student@mergington.edu"
    activity_name = "Non-Existent Activity"
    
    # Act
    response = client.post(
        f"/activities/{activity_name}/signup?email={email}",
        params={"email": email}
    )
    
    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_duplicate_registration(client):
    """
    Test signup fails with 400 when student is already registered.
    This validates the bug fix for duplicate registrations.
    
    AAA:
    - Arrange: Use email already in participants list
    - Act: Try to signup same email again
    - Assert: Returns 400 and prevents duplicate
    """
    # Arrange
    email = "michael@mergington.edu"  # Already in Chess Club
    activity_name = "Chess Club"
    initial_count = len(client.get("/activities").json()[activity_name]["participants"])
    
    # Act
    response = client.post(
        f"/activities/{activity_name}/signup?email={email}",
        params={"email": email}
    )
    
    # Assert
    assert response.status_code == 400
    assert "already signed up" in response.json()["detail"]
    
    # Verify participant count hasn't changed
    final_count = len(client.get("/activities").json()[activity_name]["participants"])
    assert final_count == initial_count


def test_signup_multiple_students_same_activity(client):
    """
    Test that multiple different students can signup for the same activity.
    
    AAA:
    - Arrange: Prepare two different emails
    - Act: Signup first student, then second student
    - Assert: Both are in participants list
    """
    # Arrange
    email1 = "student1@mergington.edu"
    email2 = "student2@mergington.edu"
    activity_name = "Programming Class"
    initial_count = len(client.get("/activities").json()[activity_name]["participants"])
    
    # Act
    response1 = client.post(
        f"/activities/{activity_name}/signup?email={email1}",
        params={"email": email1}
    )
    response2 = client.post(
        f"/activities/{activity_name}/signup?email={email2}",
        params={"email": email2}
    )
    
    # Assert
    assert response1.status_code == 200
    assert response2.status_code == 200
    
    activities_response = client.get("/activities")
    participants = activities_response.json()[activity_name]["participants"]
    assert email1 in participants
    assert email2 in participants
    assert len(participants) == initial_count + 2


def test_signup_same_student_different_activities(client):
    """
    Test that same student can signup for multiple different activities.
    
    AAA:
    - Arrange: Use same email for two different activities
    - Act: Signup for Chess Club, then signup for Gym Class
    - Assert: Email appears in both activities
    """
    # Arrange
    email = "versatile@mergington.edu"
    activity1 = "Chess Club"
    activity2 = "Gym Class"
    
    # Act
    response1 = client.post(
        f"/activities/{activity1}/signup?email={email}",
        params={"email": email}
    )
    response2 = client.post(
        f"/activities/{activity2}/signup?email={email}",
        params={"email": email}
    )
    
    # Assert
    assert response1.status_code == 200
    assert response2.status_code == 200
    
    activities_response = client.get("/activities")
    activities = activities_response.json()
    assert email in activities[activity1]["participants"]
    assert email in activities[activity2]["participants"]
