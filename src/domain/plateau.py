class InvalidPlateauError(Exception):
    pass


class Plateau:
    def __init__(self, width: int, height: int, obstacles: list = None):
        if width <= 0 or height <= 0:
            raise InvalidPlateauError("Plateau dimensions must be greater than zero")
        self.width = width
        self.height = height
        self._obstacles = set(map(tuple, obstacles or []))
        for x, y in self._obstacles:
            if not self.is_within_bounds(x, y):
                raise InvalidPlateauError(
                    f"Obstacle ({x},{y}) is outside plateau bounds"
                )

    def is_within_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def is_obstacle(self, x: int, y: int) -> bool:
        return (x, y) in self._obstacles
