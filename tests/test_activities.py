"""
Tests for GET /activities endpoint.
Uses AAA (Arrange-Act-Assert) pattern to structure test cases.
"""

import pytest


def test_root_redirect(client):
    """
    Test that root endpoint redirects to static index.html.
    
    AAA:
    - Arrange: Client is ready
    - Act: Make GET request to root /
    - Assert: Returns redirect status and correct location
    """
    # Arrange (implicit with client fixture)
    
    # Act
    response = client.get("/", follow_redirects=False)
    
    # Assert
    assert response.status_code == 307
    assert "/static/index.html" in response.headers["location"]


def test_get_activities_success(client):
    """
    Test that GET /activities returns all activities.
    
    AAA:
    - Arrange: Client is ready with predefined activities
    - Act: Make GET request to /activities
    - Assert: Status is 200 and response contains all activities
    """
    # Arrange
    expected_activities = ["Chess Club", "Programming Class", "Gym Class"]
    
    # Act
    response = client.get("/activities")
    activities = response.json()
    
    # Assert
    assert response.status_code == 200
    assert set(activities.keys()) == set(expected_activities)


def test_get_activities_structure(client):
    """
    Test that each activity has the correct data structure.
    
    AAA:
    - Arrange: Client is ready
    - Act: Get activities and check first activity structure
    - Assert: Activity has all required fields with correct types
    """
    # Arrange
    required_fields = ["description", "schedule", "max_participants", "participants"]
    
    # Act
    response = client.get("/activities")
    activities = response.json()
    first_activity = activities["Chess Club"]
    
    # Assert
    assert response.status_code == 200
    for field in required_fields:
        assert field in first_activity
    assert isinstance(first_activity["description"], str)
    assert isinstance(first_activity["schedule"], str)
    assert isinstance(first_activity["max_participants"], int)
    assert isinstance(first_activity["participants"], list)


def test_get_activities_participants_list(client):
    """
    Test that each activity returns correct participants.
    
    AAA:
    - Arrange: Know expected participants for Chess Club
    - Act: Get activities and extract Chess Club participants
    - Assert: Participants list matches expected values
    """
    # Arrange
    expected_participants = ["michael@mergington.edu", "daniel@mergington.edu"]
    
    # Act
    response = client.get("/activities")
    activities = response.json()
    chess_participants = activities["Chess Club"]["participants"]
    
    # Assert
    assert response.status_code == 200
    assert chess_participants == expected_participants


def test_get_activities_max_participants(client):
    """
    Test that max_participants values are correct.
    
    AAA:
    - Arrange: Know expected max participants for each activity
    - Act: Get activities
    - Assert: All activities have correct max_participants value
    """
    # Arrange
    expected_limits = {
        "Chess Club": 12,
        "Programming Class": 20,
        "Gym Class": 30
    }
    
    # Act
    response = client.get("/activities")
    activities = response.json()
    
    # Assert
    assert response.status_code == 200
    for activity_name, expected_limit in expected_limits.items():
        assert activities[activity_name]["max_participants"] == expected_limit
