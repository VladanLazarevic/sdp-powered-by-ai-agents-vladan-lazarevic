# Observability Domain — User Stories

## [OBS-STORY-1] Structured Command Audit Logging

**Original Story**: AS A developer I WANT structured JSON logs for every command execution SO THAT I can trace mission outcomes and debug blocked moves in Docker logs.

---

### Backend Sub-story: OBS-BE-1.1

**Title**: Implement Structured JSON Logger with Mission Context
**Traceability**: Architecture Section 8.3 (Logging & Observability)

**Scenario**: OBS-BE-1.1-S1
**GIVEN** the Handler receives a mission creation request
**WHEN** the MissionService creates a mission
**THEN** a structured JSON log record is emitted with fields: `timestamp`, `level=INFO`, `mission_id`, `event=mission_created`

**Scenario**: OBS-BE-1.1-S2
**GIVEN** the Rover executes a command sequence
**WHEN** each command is processed
**THEN** a structured JSON log record is emitted with fields: `timestamp`, `level=INFO`, `mission_id`, `command` (L/R/M), `outcome` (executed/blocked), `position`, `direction`

**Scenario**: OBS-BE-1.1-S3
**GIVEN** an exception occurs during mission execution
**WHEN** the error is caught by the Handler
**THEN** a structured JSON log record is emitted with fields: `timestamp`, `level=ERROR`, `mission_id`, `error`, `message`, `stack_trace`

---

### Infrastructure Sub-story: OBS-INFRA-1.1

**Title**: Configure Docker container to emit structured logs to stdout
**Traceability**: Architecture Section 8.3 (Logging & Observability — structured JSON to stdout)

**Scenario**: OBS-INFRA-1.1-S1

```
GIVEN the Docker container is built with logging configuration
WHEN docker run mars-rover pytest tests/ is executed
THEN all structured JSON logs are written to stdout
  AND logs can be captured via docker logs <container-id>
```

**Scenario**: OBS-INFRA-1.1-S2

```
GIVEN the application is configured with LOG_LEVEL environment variable
WHEN docker run -e LOG_LEVEL=DEBUG mars-rover is executed
THEN all DEBUG level logs are emitted to stdout
  AND the log level can be controlled via environment variable
```

**Scenario**: OBS-INFRA-1.1-S3

```
GIVEN structured JSON logs are emitted during mission execution
WHEN docker logs <container-id> is executed
THEN logs can be filtered by mission_id, command, and outcome fields using standard JSON tools (jq, grep)
```

---

### Frontend Sub-story: OBS-FE-1.1

**Title**: Document Log Query Patterns for Mission Debugging
**Traceability**: Architecture Section 8.3 (Logging & Observability)

**Scenario**: OBS-FE-1.1-S1

```
GIVEN a developer needs to trace a specific mission
WHEN they query Docker logs with: docker logs <container-id> | jq 'select(.mission_id == "<mission-id>")'
THEN all command executions for that mission are returned in chronological order
```

**Scenario**: OBS-FE-1.1-S2

```
GIVEN a developer needs to find all blocked moves
WHEN they query Docker logs with: docker logs <container-id> | jq 'select(.outcome == "blocked")'
THEN all blocked commands across all missions are returned
```

**Scenario**: OBS-FE-1.1-S3

```
GIVEN a developer needs to investigate errors
WHEN they query Docker logs with: docker logs <container-id> | jq 'select(.level == "ERROR")'
THEN all error logs with stack traces are returned
```
