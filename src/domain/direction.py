from enum import Enum


class Direction(Enum):
    N = "N"
    E = "E"
    S = "S"
    W = "W"

    def turn_left(self) -> "Direction":
        order = [Direction.N, Direction.W, Direction.S, Direction.E]
        return order[(order.index(self) + 1) % 4]

    def turn_right(self) -> "Direction":
        order = [Direction.N, Direction.E, Direction.S, Direction.W]
        return order[(order.index(self) + 1) % 4]
