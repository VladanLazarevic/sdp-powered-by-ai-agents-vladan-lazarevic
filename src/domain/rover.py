"""Rover aggregate root"""

from src.domain.direction import Direction


class Rover:
    _DELTAS = {
        Direction.N: (0, 1),
        Direction.E: (1, 0),
        Direction.S: (0, -1),
        Direction.W: (-1, 0),
    }

    def __init__(self, x: int, y: int, direction: str, plateau):
        self.x = x
        self.y = y
        self._direction = Direction(direction)
        self.plateau = plateau
        self.blocked_commands = []
        self._command_index = 0

    @property
    def direction(self) -> str:
        return self._direction.value

    def execute_commands(self, commands: list):
        self._command_index = 0
        for cmd in commands:
            if cmd == "L":
                self._direction = self._direction.turn_left()
            elif cmd == "R":
                self._direction = self._direction.turn_right()
            elif cmd == "M":
                self._move(cmd)
            self._command_index += 1

    def _move(self, cmd: str):
        dx, dy = self._DELTAS[self._direction]
        new_x = self.x + dx
        new_y = self.y + dy

        if not self.plateau.is_within_bounds(new_x, new_y):
            self.blocked_commands.append(
                {"index": self._command_index, "command": cmd, "reason": "boundary"}
            )
        elif self.plateau.is_obstacle(new_x, new_y):
            self.blocked_commands.append(
                {"index": self._command_index, "command": cmd, "reason": "obstacle"}
            )
        else:
            self.x = new_x
            self.y = new_y
