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
