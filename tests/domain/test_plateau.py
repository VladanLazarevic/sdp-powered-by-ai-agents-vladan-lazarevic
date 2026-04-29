import pytest

from src.domain.plateau import InvalidPlateauError, Plateau


def test_plateau_be_1_1_s1_given_valid_dimensions_when_constructed_then_initialized():
    """
    ID: PLATEAU-BE-1.1-S1
    GIVEN: width=5, height=5, obstacles=[(1,2),(3,3)]
    WHEN: Plateau is constructed
    THEN: is_within_bounds returns correct values
    """
    # GIVEN / WHEN
    plateau = Plateau(width=5, height=5, obstacles=[(1, 2), (3, 3)])

    # THEN
    assert plateau.is_within_bounds(0, 0) is True  # nosec
    assert plateau.is_within_bounds(4, 4) is True  # nosec
    assert plateau.is_within_bounds(5, 0) is False  # nosec


def test_plateau_be_1_1_s2_given_zero_dimensions_when_constructed_then_raises_error():
    """
    ID: PLATEAU-BE-1.1-S2
    GIVEN: width=0 or height=0
    WHEN: Plateau is constructed
    THEN: InvalidPlateauError is raised
    """
    # GIVEN / WHEN / THEN
    with pytest.raises(InvalidPlateauError):
        Plateau(width=0, height=5)

    with pytest.raises(InvalidPlateauError):
        Plateau(width=5, height=0)


def test_plateau_be_1_1_s3_given_obstacle_out_of_bounds_when_constructed_then_raises():
    """
    ID: PLATEAU-BE-1.1-S3
    GIVEN: An obstacle position outside the plateau bounds (e.g. (6,6) on a 5x5 grid)
    WHEN: Plateau is constructed
    THEN: InvalidPlateauError is raised
    """
    # GIVEN / WHEN / THEN
    with pytest.raises(InvalidPlateauError):
        Plateau(width=5, height=5, obstacles=[(6, 6)])


def test_plateau_be_1_2_s1_given_obstacle_at_position_when_queried_then_returns_true():
    """
    ID: PLATEAU-BE-1.2-S1
    GIVEN: A Plateau with obstacles=[(1,2),(3,3)]
    WHEN: is_obstacle(1, 2) is called
    THEN: it returns True
    """
    # GIVEN
    plateau = Plateau(width=5, height=5, obstacles=[(1, 2), (3, 3)])

    # WHEN / THEN
    assert plateau.is_obstacle(1, 2) is True  # nosec


def test_plateau_be_1_2_s2_given_no_obstacle_when_queried_then_returns_false():
    """
    ID: PLATEAU-BE-1.2-S2
    GIVEN: A Plateau with obstacles=[(1,2),(3,3)]
    WHEN: is_obstacle(0, 0) is called
    THEN: it returns False
    """
    # GIVEN
    plateau = Plateau(width=5, height=5, obstacles=[(1, 2), (3, 3)])

    # WHEN / THEN
    assert plateau.is_obstacle(0, 0) is False  # nosec
