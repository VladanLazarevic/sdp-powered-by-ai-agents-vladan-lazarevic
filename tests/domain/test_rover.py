"""
Rover Domain Tests
Tests for ROVER-STORY-1: Execute Movement Commands
Tests for ROVER-STORY-2: Enforce Plateau Boundary
Tests for ROVER-STORY-3: Enforce Obstacle Avoidance
"""


def test_ROVER_BE_1_1_S1_given_rover_at_origin_facing_north_when_executing_square_path_then_returns_to_origin():
    """
    ID: ROVER-BE-1.1-S1
    GIVEN: a Rover initialised at position (1, 1) facing North on a clear 5×5 plateau
    WHEN: the command sequence [L, M, L, M, L, M, L, M] is executed
    THEN: the rover's final position is (1, 1) facing North
    """
    # GIVEN
    from src.domain.plateau import Plateau
    from src.domain.rover import Rover

    plateau = Plateau(width=5, height=5, obstacles=[])
    rover = Rover(x=1, y=1, direction="N", plateau=plateau)

    # WHEN
    rover.execute_commands(["L", "M", "L", "M", "L", "M", "L", "M"])

    # THEN
    assert rover.x == 1
    assert rover.y == 1
    assert rover.direction == "N"


def test_ROVER_BE_1_1_S2_given_rover_at_1_2_north_when_executing_commands_then_ends_at_1_3_north():
    """
    ID: ROVER-BE-1.1-S2
    GIVEN: a Rover initialised at position (1, 2) facing North on a clear 5×5 plateau
    WHEN: the command sequence [L, M, L, M, L, M, L, M, M] is executed
    THEN: the rover's final position is (1, 3) facing North
    """
    # GIVEN
    from src.domain.plateau import Plateau
    from src.domain.rover import Rover

    plateau = Plateau(width=5, height=5, obstacles=[])
    rover = Rover(x=1, y=2, direction="N", plateau=plateau)

    # WHEN
    rover.execute_commands(["L", "M", "L", "M", "L", "M", "L", "M", "M"])

    # THEN
    assert rover.x == 1
    assert rover.y == 3
    assert rover.direction == "N"


def test_ROVER_BE_2_1_S1_given_rover_at_edge_facing_out_when_move_then_blocked_and_recorded():
    """
    ID: ROVER-BE-2.1-S1
    GIVEN: a Rover at position (4, 4) facing North on a 5×5 plateau (valid x: 0–4, y: 0–4)
    WHEN: command M is executed
    THEN: the move is skipped
      AND the rover remains at (4, 4) facing North
      AND the Rover aggregate appends {"index": <n>, "command": "M", "reason": "boundary"} to blocked_commands
    """
    # GIVEN
    from src.domain.plateau import Plateau
    from src.domain.rover import Rover

    plateau = Plateau(width=5, height=5, obstacles=[])
    rover = Rover(x=4, y=4, direction="N", plateau=plateau)

    # WHEN
    rover.execute_commands(["M"])

    # THEN
    assert rover.x == 4
    assert rover.y == 4
    assert rover.direction == "N"
    assert len(rover.blocked_commands) == 1
    assert rover.blocked_commands[0] == {
        "index": 0,
        "command": "M",
        "reason": "boundary",
    }


def test_ROVER_BE_3_1_S1_given_obstacle_ahead_when_move_then_blocked_and_recorded():
    """
    ID: ROVER-BE-3.1-S1
    GIVEN: a Rover at position (1, 1) facing North
      AND the plateau has an obstacle at (1, 2)
    WHEN: command M is executed
    THEN: the move is skipped
      AND the rover remains at (1, 1) facing North
      AND the Rover aggregate appends {"index": <n>, "command": "M", "reason": "obstacle"} to blocked_commands
    """
    # GIVEN
    from src.domain.plateau import Plateau
    from src.domain.rover import Rover

    plateau = Plateau(width=5, height=5, obstacles=[(1, 2)])
    rover = Rover(x=1, y=1, direction="N", plateau=plateau)

    # WHEN
    rover.execute_commands(["M"])

    # THEN
    assert rover.x == 1
    assert rover.y == 1
    assert rover.direction == "N"
    assert len(rover.blocked_commands) == 1
    assert rover.blocked_commands[0] == {
        "index": 0,
        "command": "M",
        "reason": "obstacle",
    }
