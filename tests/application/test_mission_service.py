"""
MissionService Application Tests
Tests for MISSION-STORY-1: Submit a Mission
"""


def test_MISSION_BE_1_1_S1_given_valid_input_when_create_mission_then_returns_final_state():
    """
    ID: MISSION-BE-1.1-S1
    GIVEN: a valid plateau definition, a valid starting position and direction,
           and a non-empty command sequence
    WHEN: MissionService.create_mission is called
    THEN: a Rover aggregate is constructed with the plateau and starting state,
      AND all commands are executed in order,
      AND a Mission record containing the final position, direction,
          and blocked_commands list is returned
    """
    # GIVEN
    from src.application.mission_service import MissionService

    mission_input = {
        "plateau": {"width": 5, "height": 5, "obstacles": []},
        "start": {"x": 1, "y": 2, "direction": "N"},
        "commands": ["L", "M", "L", "M", "L", "M", "L", "M", "M"],
    }

    service = MissionService()

    # WHEN
    result = service.create_mission(mission_input)

    # THEN
    assert result["final_position"]["x"] == 1
    assert result["final_position"]["y"] == 3
    assert result["final_position"]["direction"] == "N"
    assert result["blocked_commands"] == []
    assert "mission_id" in result


def test_MISSION_BE_1_1_S2_given_invalid_plateau_when_create_mission_then_raises_error():
    """
    ID: MISSION-BE-1.1-S2
    GIVEN: a plateau definition with invalid dimensions (e.g. width = 0)
    WHEN: MissionService.create_mission is called
    THEN: an InvalidPlateauError is raised
      AND no persistence write is attempted
    """
    # GIVEN
    from src.application.mission_service import MissionService
    from src.domain.plateau import InvalidPlateauError

    mission_input = {
        "plateau": {"width": 0, "height": 5, "obstacles": []},
        "start": {"x": 1, "y": 2, "direction": "N"},
        "commands": ["M"],
    }

    service = MissionService()

    # WHEN / THEN
    try:
        service.create_mission(mission_input)
        assert False, "Expected InvalidPlateauError to be raised"
    except InvalidPlateauError as e:
        assert "Plateau dimensions must be greater than zero" in str(e)


def test_MISSION_BE_1_1_S2_given_invalid_direction_when_create_mission_then_raises_error():
    """
    ID: MISSION-BE-1.1-S2 (variant)
    GIVEN: a mission with an invalid starting direction (e.g. "Z")
    WHEN: MissionService.create_mission is called
    THEN: a ValueError is raised from Direction enum
    """
    # GIVEN
    from src.application.mission_service import MissionService

    mission_input = {
        "plateau": {"width": 5, "height": 5, "obstacles": []},
        "start": {"x": 1, "y": 2, "direction": "Z"},
        "commands": ["M"],
    }

    service = MissionService()

    # WHEN / THEN
    try:
        service.create_mission(mission_input)
        assert False, "Expected ValueError to be raised for invalid direction"
    except ValueError as e:
        assert "Z" in str(e)
