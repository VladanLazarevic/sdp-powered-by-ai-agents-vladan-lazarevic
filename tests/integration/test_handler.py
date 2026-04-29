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


def test_MISSION_BE_1_2_S2_given_invalid_plateau_when_post_missions_then_returns_400():
    """
    ID: MISSION-BE-1.2-S2
    GIVEN: an HTTP request with a malformed or invalid body field (invalid plateau)
    WHEN: the Handler attempts to parse the request
    THEN: the handler returns HTTP 400 with an error response body:
          {"error": "<ErrorType>", "message": "<detail>"}
    """
    # GIVEN
    from src.infrastructure.handler import app

    client = app.test_client()

    request_body = {
        "plateau": {"width": 0, "height": 5, "obstacles": []},
        "start": {"x": 1, "y": 2, "direction": "N"},
        "commands": ["M"],
    }

    # WHEN
    response = client.post(
        "/v1/missions",
        data=json.dumps(request_body),
        content_type="application/json",
    )

    # THEN
    assert response.status_code == 400
    data = json.loads(response.data)
    assert "error" in data
    assert "message" in data
    assert "InvalidPlateauError" in data["error"]
    assert "Plateau dimensions must be greater than zero" in data["message"]

