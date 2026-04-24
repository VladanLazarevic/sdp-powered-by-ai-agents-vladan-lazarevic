# Rover Domain — User Stories

---

## [ROVER-STORY-1] Execute Movement Commands

**Original Story**: AS A Mission Controller I WANT the rover to process a sequence of L, R, and M commands SO THAT it turns and moves across the plateau and reports its final position and direction.

---

### Backend Sub-story: ROVER-BE-1.1

**Title**: Implement `Rover` aggregate — turn left, turn right, and move forward logic
**Traceability**: Architecture Section 4.2 (Rover aggregate root, Command value object), Section 1.1 (Core behaviour: L/R/M commands), ADR-002 (Pure Python domain layer)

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
**Traceability**: Architecture Section 4.2 (Direction value object), ADR-002 (Pure Python domain layer, no AWS imports)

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

**Title**: Configure CloudWatch Log Group with structured JSON retention for Mission Lambda
**Traceability**: Architecture Section 8.3 (Logging & Observability — CloudWatch Logs, structured JSON, command outcome fields), Section 7.2 (Mission Lambda resource)

**Scenario**: ROVER-INFRA-1.1-S1

```
GIVEN the SAM template defines an explicit CloudWatch Log Group for MissionFunction
  AND retention is set to 14 days
WHEN a mission executes commands
THEN each command produces a structured JSON log record in CloudWatch containing:
  timestamp, level, mission_id, command, and outcome (executed or blocked)
```

**Scenario**: ROVER-INFRA-1.1-S2

```
GIVEN the Log Group exists
WHEN sam deploy is run for a second time
THEN CloudFormation updates the stack without deleting existing log records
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
**Traceability**: Architecture Section 1.1 (boundary enforcement behaviour), Section 4.2 (Rover aggregate root enforces all invariants), Section 10.2 QS-01 (Correctness: Boundary enforcement)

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

**Title**: Create CloudWatch Metric Filter and Alarm for boundary-blocked commands
**Traceability**: Architecture Section 8.3 (every command outcome logged at INFO with `outcome: blocked`), Section 7.2 (Mission Lambda / CloudWatch Logs), ADR-005 (SAM IaC)

**Scenario**: ROVER-INFRA-2.1-S1

```
GIVEN the SAM template defines a CloudWatch Metric Filter on the MissionFunction Log Group
  AND the filter pattern matches structured JSON records where outcome = "blocked" AND reason = "boundary"
  AND a custom metric "RoverBoundaryBlocked" is emitted to namespace "MarsRover"
WHEN a mission produces at least one boundary-blocked command
THEN the metric count increments by the number of blocked commands within 60 seconds
```

**Scenario**: ROVER-INFRA-2.1-S2

```
GIVEN a CloudWatch Alarm is defined on the "RoverBoundaryBlocked" metric with threshold >= 10 in a 5-minute period
WHEN the alarm threshold is breached
THEN the alarm transitions to ALARM state
  AND an SNS notification is published to the configured ops topic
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
**Traceability**: Architecture Section 1.1 (obstacle enforcement behaviour), Section 4.2 (Plateau entity holds obstacle positions; Rover enforces invariants), Section 10.2 QS-02 (Correctness: Obstacle enforcement)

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
**Traceability**: Architecture Section 4.2 (Plateau domain entity, obstacle positions), Section 5.2 (Plateau component in Mission Lambda), ADR-002 (Pure Python, no AWS imports)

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

**Title**: Create CloudWatch Metric Filter and Alarm for obstacle-blocked commands
**Traceability**: Architecture Section 8.3 (structured JSON log per command with outcome and reason fields), Section 7.2 (Mission Lambda CloudWatch Logs), ADR-005 (SAM IaC)

**Scenario**: ROVER-INFRA-3.1-S1

```
GIVEN the SAM template defines a CloudWatch Metric Filter on the MissionFunction Log Group
  AND the filter pattern matches structured JSON records where outcome = "blocked" AND reason = "obstacle"
  AND a custom metric "RoverObstacleBlocked" is emitted to namespace "MarsRover"
WHEN a mission produces at least one obstacle-blocked command
THEN the metric count increments within 60 seconds of mission completion
```

**Scenario**: ROVER-INFRA-3.1-S2

```
GIVEN a CloudWatch Alarm on "RoverObstacleBlocked" with threshold >= 5 in a 5-minute period
WHEN the alarm threshold is breached
THEN the alarm transitions to ALARM state
  AND an SNS notification is published to the configured ops topic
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
