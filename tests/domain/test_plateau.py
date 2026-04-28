def test_plateau_construction_valid_dims():
    """
    ID: PLATEAU-BE-1-S1
    GIVEN: Valid dimensions for a plateau (5x5)
    WHEN: The Plateau is initialized
    THEN: It should store the correct width and height
    """
    # GIVEN
    width = 5
    height = 5

    # WHEN
    from src.domain.plateau import Plateau

    plateau = Plateau(width, height)

    # THEN
    assert plateau.width == 5  # nosec
    assert plateau.height == 5  # nosec
