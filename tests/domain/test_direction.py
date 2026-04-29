from src.domain.direction import Direction


def test_rover_be_1_2_s1_given_north_when_turn_left_then_west():
    """
    ID: ROVER-BE-1.2-S1
    GIVEN: Direction N
    WHEN: turn_left is called
    THEN: result is W
    """
    # GIVEN
    direction = Direction.N

    # WHEN
    result = direction.turn_left()

    # THEN
    assert result == Direction.W  # nosec


def test_rover_be_1_2_s2_given_north_when_turn_right_then_east():
    """
    ID: ROVER-BE-1.2-S2
    GIVEN: Direction N
    WHEN: turn_right is called
    THEN: result is E
    """
    # GIVEN
    direction = Direction.N

    # WHEN
    result = direction.turn_right()

    # THEN
    assert result == Direction.E  # nosec


def test_rover_be_1_2_s1_full_left_rotation_cycle():
    """
    ID: ROVER-BE-1.2-S1
    GIVEN: Direction value object
    WHEN: turn_left is called on each cardinal direction in sequence
    THEN: the rotation cycle is N -> W -> S -> E -> N
    """
    # GIVEN / WHEN / THEN
    assert Direction.N.turn_left() == Direction.W  # nosec
    assert Direction.W.turn_left() == Direction.S  # nosec
    assert Direction.S.turn_left() == Direction.E  # nosec
    assert Direction.E.turn_left() == Direction.N  # nosec


def test_rover_be_1_2_s2_full_right_rotation_cycle():
    """
    ID: ROVER-BE-1.2-S2
    GIVEN: Direction value object
    WHEN: turn_right is called on each cardinal direction in sequence
    THEN: the rotation cycle is N -> E -> S -> W -> N
    """
    # GIVEN / WHEN / THEN
    assert Direction.N.turn_right() == Direction.E  # nosec
    assert Direction.E.turn_right() == Direction.S  # nosec
    assert Direction.S.turn_right() == Direction.W  # nosec
    assert Direction.W.turn_right() == Direction.N  # nosec
