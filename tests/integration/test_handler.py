"""
Handler Integration Tests
Tests for MISSION-STORY-1: Submit a Mission via HTTP
"""

import json


def test_MISSION_BE_1_2_S1_given_valid_request_when_post_missions_then_returns_201():
    """
    ID: MISSION-BE-1.2-S1
    GIVEN: a valid HTTP request with a JSON body containing plateau, start, and commands
    WHEN: the Handler invokes MissionService.create_mission
    THEN: the handler returns HTTP 201 with a JSON body containing mission_id,
          final_position, and blocked_commands
    """
    # GIVEN
    from src.infrastructure.handler import app

    client = app.test_client()

    request_body = {
        "plateau": {"width": 5, "height": 5, "obstacles": []},
        "start": {"x": 1, "y": 2, "direction": "N"},
        "commands": ["L", "M", "L", "M", "L", "M", "L", "M", "M"],
    }

    # WHEN
    response = client.post(
        "/v1/missions",
        data=json.dumps(request_body),
        content_type="application/json",
    )

    # THEN
    assert response.status_code == 201
    data = json.loads(response.data)
    assert "mission_id" in data
    assert data["final_position"]["x"] == 1
    assert data["final_position"]["y"] == 3
    assert data["final_position"]["direction"] == "N"
    assert data["blocked_commands"] == []
