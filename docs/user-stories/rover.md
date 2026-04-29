# Rover Domain — User Stories

---

## [ROVER-STORY-1] Execute Movement Commands

**Original Story**: AS A Mission Controller I WANT the rover to process a sequence of L, R, and M commands SO THAT it turns and moves across the plateau and reports its final position and direction.

---

### Backend Sub-story: ROVER-BE-1.1

**Title**: Implement `Rover` aggregate — turn left, turn right, and move forward logic
**Traceability**: Architecture Section 5.2 (Rover aggregate root, Command value object), Section 1.1 (Core behaviour: L/R/M commands)

**Scenario**: ROVER-BE-1.1-S1

```
GIVEN a Rover initialised at position (0, 0) facing North on a clear 5×5 plateau
WHEN the command sequence [L, M, L, M, L, M, L, M] is executed
THEN the rover's final position is (0, 0) facing North
```

**Scenario**: ROVER-BE-1.1-S2

```
GIVEN a Rover initialised at position (1, 2) facing North on a clear 5×5 plateau
WHEN the command sequence [L, M, L, M, L, M, M] is executed
THEN the rover's final position is (1, 3) facing North
```

**Scenario**: ROVER-BE-1.1-S3

```
GIVEN a Rover at any position
WHEN an unknown command character is supplied
THEN an InvalidCommandError is raised before any command is executed
```

---

### Backend Sub-story: ROVER-BE-1.2

**Title**: Implement `Direction` value object — cardinal rotation table
**Traceability**: Architecture Section 5.2 (Direction value object)

**Scenario**: ROVER-BE-1.2-S1

```
GIVEN the Direction value object with states N, E, S, W
WHEN turn_left is called on each cardinal direction in sequence
THEN the rotation cycle is N → W → S → E → N
```

**Scenario**: ROVER-BE-1.2-S2

```
GIVEN the Direction value object
WHEN turn_right is called on each cardinal direction in sequence
THEN the rotation cycle is N → E → S → W → N
```

---

### Infrastructure Sub-story: ROVER-INFRA-1.1

**Title**: Configure pytest execution inside Docker container with structured logging
**Traceability**: Architecture Section 8.3 (Logging & Observability — structured JSON, command outcome fields)

**Scenario**: ROVER-INFRA-1.1-S1

```
GIVEN the Dockerfile installs pytest and all dependencies
WHEN docker build -t mars-rover . is executed
THEN the build completes successfully
  AND pytest is available in the container PATH
```

**Scenario**: ROVER-INFRA-1.1-S2

```
GIVEN the Docker container is built
WHEN docker run mars-rover pytest tests/ is executed
THEN pytest discovers and runs all test files
  AND test results are printed to stdout
  AND the container exits with code 0 if all tests pass
```

**Scenario**: ROVER-INFRA-1.1-S3

```
GIVEN a mission executes commands inside the container
WHEN structured JSON logs are emitted
THEN each log record contains: timestamp, level, mission_id, command, and outcome (executed or blocked)
  AND logs are written to stdout for Docker log collection
```

---

### Frontend Sub-story: ROVER-FE-1.1

**Title**: Define direction enum and command array constraints in the API schema
**Traceability**: Architecture Section 3.3 (POST /v1/missions interface), Section 1.1 (valid commands: L, R, M; valid directions: N, S, E, W)

**Scenario**: ROVER-FE-1.1-S1

```
GIVEN the API schema for POST /v1/missions
WHEN the request body contains "commands": ["L", "R", "M"]
  AND "start": { "direction": "N" }
THEN the request is accepted and processed without a validation error
```

**Scenario**: ROVER-FE-1.1-S2

```
GIVEN the API schema for POST /v1/missions
WHEN the request body contains an invalid command value (e.g. "commands": ["X"])
  OR an invalid direction (e.g. "direction": "Z")
THEN the API returns HTTP 400 with body: {"error": "InvalidCommandError", "message": "Unknown command: X"}
```

---

## [ROVER-STORY-2] Enforce Plateau Boundary

**Original Story**: AS A Mission Controller I WANT the rover to ignore any move command that would take it outside the plateau boundary SO THAT the rover never leaves the defined grid and the mission still completes successfully.

---

### Backend Sub-story: ROVER-BE-2.1

**Title**: Implement boundary check in `Rover` aggregate before applying an `M` command
**Traceability**: Architecture Section 1.1 (boundary enforcement behaviour), Section 5.2 (Rover aggregate root enforces all invariants), Section 10.2 QS-01 (Correctness: Boundary enforcement)

**Scenario**: ROVER-BE-2.1-S1

```
GIVEN a Rover at position (4, 4) facing North on a 5×5 plateau (valid x: 0–4, y: 0–4)
WHEN command M is executed
THEN the move is skipped
  AND the rover remains at (4, 4) facing North
  AND the Rover aggregate appends { "index": <n>, "command": "M", "reason": "boundary" } to blocked_commands
```

**Scenario**: ROVER-BE-2.1-S2

```
GIVEN a Rover at position (0, 0) facing South on a 5×5 plateau
WHEN command M is executed
THEN the move is skipped
  AND the rover remains at (0, 0) facing South
  AND no exception is raised
```

**Scenario**: ROVER-BE-2.1-S3

```
GIVEN a Rover at position (2, 2) facing East on a 5×5 plateau
WHEN the command sequence [M, M, M] is executed
THEN the first two M commands execute (rover moves to (3,2) then (4,2))
  AND the third M is blocked (x=5 is out of bounds)
  AND blocked_commands contains exactly one entry
```

---

### Infrastructure Sub-story: ROVER-INFRA-2.1

**Title**: Verify pytest test discovery for boundary enforcement tests
**Traceability**: Architecture Section 8.3 (every command outcome logged at INFO with `outcome: blocked`)

**Scenario**: ROVER-INFRA-2.1-S1

```
GIVEN test files exist in tests/ directory covering boundary enforcement
WHEN docker run mars-rover pytest tests/ -v is executed
THEN pytest discovers all boundary test cases
  AND test names are displayed in verbose output
  AND all boundary tests pass
```

**Scenario**: ROVER-INFRA-2.1-S2

```
GIVEN a boundary-blocked command is executed during a test
WHEN the test runs inside the Docker container
THEN structured JSON logs show outcome = "blocked" AND reason = "boundary"
  AND the logs are visible in docker logs output
```

---

### Frontend Sub-story: ROVER-FE-2.1

**Title**: Expose boundary-blocked commands in the POST /v1/missions response schema
**Traceability**: Architecture Section 3.3 (POST /v1/missions response), Section 6.2 (Blocked Move sequence — blocked_commands in 201 response)

**Scenario**: ROVER-FE-2.1-S1

```
GIVEN a mission where the rover hits the plateau boundary on the last M command
WHEN the API returns HTTP 201
THEN the response body includes:
  {
    "mission_id": "<uuid>",
    "final_position": { "x": 4, "y": 4, "direction": "N" },
    "blocked_commands": [
      { "index": 2, "command": "M", "reason": "boundary" }
    ]
  }
```

**Scenario**: ROVER-FE-2.1-S2

```
GIVEN a mission where no commands are blocked
WHEN the API returns HTTP 201
THEN blocked_commands is an empty array []
  AND the field is always present in the response (never omitted)
```

---

## [ROVER-STORY-3] Enforce Obstacle Avoidance

**Original Story**: AS A Mission Controller I WANT the rover to skip any move command that would land it on an obstacle SO THAT the rover never collides with an obstacle and the mission still completes with a full record of skipped commands.

---

### Backend Sub-story: ROVER-BE-3.1

**Title**: Implement obstacle check in `Rover` aggregate using `Plateau` obstacle map
**Traceability**: Architecture Section 1.1 (obstacle enforcement behaviour), Section 5.2 (Plateau entity holds obstacle positions; Rover enforces invariants), Section 10.2 QS-02 (Correctness: Obstacle enforcement)

**Scenario**: ROVER-BE-3.1-S1

```
GIVEN a Rover at position (1, 1) facing North
  AND the plateau has an obstacle at (1, 2)
WHEN command M is executed
THEN the move is skipped
  AND the rover remains at (1, 1) facing North
  AND the Rover aggregate appends { "index": <n>, "command": "M", "reason": "obstacle" } to blocked_commands
```

**Scenario**: ROVER-BE-3.1-S2

```
GIVEN a Rover at position (0, 0) facing East
  AND the plateau has obstacles at (1, 0) and (2, 0)
WHEN the command sequence [M, M] is executed
THEN both M commands are blocked
  AND the rover remains at (0, 0)
  AND blocked_commands contains two entries, both with reason "obstacle"
```

**Scenario**: ROVER-BE-3.1-S3

```
GIVEN a plateau initialised with an obstacle at the rover's own starting position
WHEN Plateau or MissionService validates the mission input
THEN an InvalidPlateauError is raised before any command is executed
```

---

### Backend Sub-story: ROVER-BE-3.2

**Title**: Implement `Plateau` entity — store and query obstacle positions
**Traceability**: Architecture Section 5.2 (Plateau domain entity, obstacle positions)

**Scenario**: ROVER-BE-3.2-S1

```
GIVEN a Plateau constructed with width=5, height=5, obstacles=[(1,2),(3,3)]
WHEN is_obstacle(1, 2) is called
THEN it returns True
```

**Scenario**: ROVER-BE-3.2-S2

```
GIVEN the same Plateau
WHEN is_obstacle(0, 0) is called
THEN it returns False
```

---

### Infrastructure Sub-story: ROVER-INFRA-3.1

**Title**: Verify pytest test discovery for obstacle avoidance tests
**Traceability**: Architecture Section 8.3 (structured JSON log per command with outcome and reason fields)

**Scenario**: ROVER-INFRA-3.1-S1

```
GIVEN test files exist in tests/ directory covering obstacle avoidance
WHEN docker run mars-rover pytest tests/ -v is executed
THEN pytest discovers all obstacle test cases
  AND test names are displayed in verbose output
  AND all obstacle tests pass
```

**Scenario**: ROVER-INFRA-3.1-S2

```
GIVEN an obstacle-blocked command is executed during a test
WHEN the test runs inside the Docker container
THEN structured JSON logs show outcome = "blocked" AND reason = "obstacle"
  AND the logs are visible in docker logs output
```

---

### Frontend Sub-story: ROVER-FE-3.1

**Title**: Expose obstacle-blocked commands in the POST /v1/missions response schema
**Traceability**: Architecture Section 3.3 (POST /v1/missions response), Section 6.2 (blocked_commands carries full blocked list including reason)

**Scenario**: ROVER-FE-3.1-S1

```
GIVEN a mission where the rover's path is blocked by an obstacle
WHEN the API returns HTTP 201
THEN the response body includes:
  {
    "mission_id": "<uuid>",
    "final_position": { "x": 1, "y": 1, "direction": "N" },
    "blocked_commands": [
      { "index": 0, "command": "M", "reason": "obstacle" }
    ]
  }
```

**Scenario**: ROVER-FE-3.1-S2

```
GIVEN a mission with both a boundary-blocked and an obstacle-blocked command
WHEN the API returns HTTP 201
THEN blocked_commands contains one entry per blocked command
  AND each entry includes index, command, and reason ("boundary" or "obstacle")
  AND entries are ordered by command index ascending
```
