"""MissionService - Application layer orchestration"""

import uuid

from src.domain.plateau import Plateau
from src.domain.rover import Rover


class MissionService:
    def create_mission(self, mission_input: dict) -> dict:
        # Parse plateau
        plateau_data = mission_input["plateau"]
        plateau = Plateau(
            width=plateau_data["width"],
            height=plateau_data["height"],
            obstacles=plateau_data.get("obstacles", []),
        )

        # Parse start position
        start = mission_input["start"]
        rover = Rover(
            x=start["x"],
            y=start["y"],
            direction=start["direction"],
            plateau=plateau,
        )

        # Execute commands
        commands = mission_input["commands"]
        rover.execute_commands(commands)

        # Return mission result
        return {
            "mission_id": str(uuid.uuid4()),
            "final_position": {
                "x": rover.x,
                "y": rover.y,
                "direction": rover.direction,
            },
            "blocked_commands": rover.blocked_commands,
        }
