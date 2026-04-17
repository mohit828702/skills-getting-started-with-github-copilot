"""
Tests for DELETE /activities/{activity_name}/participant endpoint.
Uses AAA (Arrange-Act-Assert) pattern to structure test cases.
"""

import pytest


def test_remove_participant_success(client):
    """
    Test successful removal of participant from an activity.
    
    AAA:
    - Arrange: Use participant already in activity
    - Act: Delete participant
    - Assert: Status is 200 and participant is removed
    """
    # Arrange
    email = "michael@mergington.edu"  # Already in Chess Club
    activity_name = "Chess Club"
    initial_count = len(client.get("/activities").json()[activity_name]["participants"])
    
    # Act
    response = client.delete(
        f"/activities/{activity_name}/participant?email={email}",
        params={"email": email}
    )
    
    # Assert
    assert response.status_code == 200
    assert "Removed" in response.json()["message"]
    
    # Verify participant was removed
    activities_response = client.get("/activities")
    activities = activities_response.json()
    assert email not in activities[activity_name]["participants"]
    assert len(activities[activity_name]["participants"]) == initial_count - 1


def test_remove_participant_activity_not_found(client):
    """
    Test removal fails with 404 when activity doesn't exist.
    
    AAA:
    - Arrange: Use invalid activity name
    - Act: Delete request with invalid activity
    - Assert: Returns 404 and error message
    """
    # Arrange
    email = "student@mergington.edu"
    activity_name = "Non-Existent Activity"
    
    # Act
    response = client.delete(
        f"/activities/{activity_name}/participant?email={email}",
        params={"email": email}
    )
    
    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_remove_participant_not_registered(client):
    """
    Test removal fails with 400 when student is not registered.
    
    AAA:
    - Arrange: Use email not in participants list
    - Act: Try to remove email that's not registered
    - Assert: Returns 400 and error message
    """
    # Arrange
    email = "notregistered@mergington.edu"
    activity_name = "Chess Club"
    initial_count = len(client.get("/activities").json()[activity_name]["participants"])
    
    # Act
    response = client.delete(
        f"/activities/{activity_name}/participant?email={email}",
        params={"email": email}
    )
    
    # Assert
    assert response.status_code == 400
    assert "not signed up" in response.json()["detail"]
    
    # Verify participant count hasn't changed
    final_count = len(client.get("/activities").json()[activity_name]["participants"])
    assert final_count == initial_count


def test_remove_participant_updates_availability(client):
    """
    Test that removing participant increases available spots.
    
    AAA:
    - Arrange: Note initial availability
    - Act: Remove a participant
    - Assert: Availability increases by 1
    """
    # Arrange
    email = "daniel@mergington.edu"
    activity_name = "Chess Club"
    activities_before = client.get("/activities").json()
    max_participants = activities_before[activity_name]["max_participants"]
    participants_before = len(activities_before[activity_name]["participants"])
    spots_before = max_participants - participants_before
    
    # Act
    response = client.delete(
        f"/activities/{activity_name}/participant?email={email}",
        params={"email": email}
    )
    
    # Assert
    assert response.status_code == 200
    activities_after = client.get("/activities").json()
    participants_after = len(activities_after[activity_name]["participants"])
    spots_after = max_participants - participants_after
    assert spots_after == spots_before + 1


def test_remove_multiple_participants_sequentially(client):
    """
    Test removing multiple participants from same activity.
    
    AAA:
    - Arrange: Note initial participants in Chess Club (Michael and Daniel)
    - Act: Remove both participants
    - Assert: Both are removed
    """
    # Arrange
    email1 = "michael@mergington.edu"
    email2 = "daniel@mergington.edu"
    activity_name = "Chess Club"
    
    # Act
    response1 = client.delete(
        f"/activities/{activity_name}/participant?email={email1}",
        params={"email": email1}
    )
    response2 = client.delete(
        f"/activities/{activity_name}/participant?email={email2}",
        params={"email": email2}
    )
    
    # Assert
    assert response1.status_code == 200
    assert response2.status_code == 200
    
    activities_response = client.get("/activities")
    participants = activities_response.json()[activity_name]["participants"]
    assert email1 not in participants
    assert email2 not in participants
    assert len(participants) == 0


def test_remove_and_readd_same_participant(client):
    """
    Test that participant can be removed and added back.
    
    AAA:
    - Arrange: Use participant already in activity
    - Act: Remove participant, then add them back
    - Assert: Participant is back in the list
    """
    # Arrange
    email = "michael@mergington.edu"
    activity_name = "Chess Club"
    
    # Act - Remove
    response_delete = client.delete(
        f"/activities/{activity_name}/participant?email={email}",
        params={"email": email}
    )
    
    # Verify removed
    activities_check = client.get("/activities").json()
    assert email not in activities_check[activity_name]["participants"]
    
    # Act - Re-add
    response_readd = client.post(
        f"/activities/{activity_name}/signup?email={email}",
        params={"email": email}
    )
    
    # Assert
    assert response_delete.status_code == 200
    assert response_readd.status_code == 200
    
    activities_final = client.get("/activities").json()
    assert email in activities_final[activity_name]["participants"]
