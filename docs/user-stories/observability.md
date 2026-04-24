# Observability Domain — User Stories

## [OBS-STORY-1] Structured Command Audit Logging

**Original Story**: AS A developer I WANT structured JSON logs for every command execution SO THAT I can trace mission outcomes and debug blocked moves in CloudWatch.

---

### Backend Sub-story: OBS-BE-1.1

**Title**: Implement Structured JSON Logger with Mission Context
**Traceability**: Architecture Section 8.3 (Logging & Observability)

**Scenario**: OBS-BE-1.1-S1
**GIVEN** the Lambda Handler receives a mission creation request
**WHEN** the MissionService creates a mission
**THEN** a structured JSON log record is emitted with fields: `timestamp`, `level=INFO`, `mission_id`, `event=mission_created`

**Scenario**: OBS-BE-1.1-S2
**GIVEN** the Rover executes a command sequence
**WHEN** each command is processed
**THEN** a structured JSON log record is emitted with fields: `timestamp`, `level=INFO`, `mission_id`, `command` (L/R/M), `outcome` (executed/blocked), `position`, `direction`

**Scenario**: OBS-BE-1.1-S3
**GIVEN** an exception occurs during mission execution
**WHEN** the error is caught by the Lambda Handler
**THEN** a structured JSON log record is emitted with fields: `timestamp`, `level=ERROR`, `mission_id`, `error`, `message`, `stack_trace`

---

### Infrastructure Sub-story: OBS-INFRA-1.1

**Title**: Configure CloudWatch Logs Retention and Log Level
**Traceability**: Architecture Section 8.3 (Logging & Observability), Section 8.4 (Configuration Management)

**Scenario**: OBS-INFRA-1.1-S1
**GIVEN** the SAM template defines the Mission Lambda
**WHEN** the stack is deployed
**THEN** the Lambda environment variable `LOG_LEVEL` is set to `INFO` for production and `DEBUG` for development

**Scenario**: OBS-INFRA-1.1-S2
**GIVEN** the SAM template defines CloudWatch Logs
**WHEN** the stack is deployed
**THEN** the log group retention is set to 7 days to control costs

**Scenario**: OBS-INFRA-1.1-S3
**GIVEN** structured JSON logs are emitted
**WHEN** querying CloudWatch Logs Insights
**THEN** logs can be filtered by `mission_id`, `command`, and `outcome` fields

---

### Frontend Sub-story: OBS-FE-1.1

**Title**: Document Log Query Patterns for Mission Debugging
**Traceability**: Architecture Section 8.3 (Logging & Observability)

**Scenario**: OBS-FE-1.1-S1
**GIVEN** a developer needs to trace a specific mission
**WHEN** they query CloudWatch Logs Insights with `fields @timestamp, mission_id, command, outcome | filter mission_id = "<mission-id>"`
**THEN** all command executions for that mission are returned in chronological order

**Scenario**: OBS-FE-1.1-S2
**GIVEN** a developer needs to find all blocked moves
**WHEN** they query CloudWatch Logs Insights with `fields @timestamp, mission_id, command, position | filter outcome = "blocked"`
**THEN** all blocked commands across all missions are returned

**Scenario**: OBS-FE-1.1-S3
**GIVEN** a developer needs to investigate errors
**WHEN** they query CloudWatch Logs Insights with `fields @timestamp, mission_id, error, message | filter level = "ERROR"`
**THEN** all error logs with stack traces are returned
