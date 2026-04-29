# Event Domain — User Stories

---

## [EVENT-STORY-1] Publish MissionCompleted Event

**Original Story**: AS A Developer I WANT the system to publish a `MissionCompleted` event to stdout after every mission execution SO THAT downstream consumers can react to mission outcomes without coupling to the mission flow.

---

### Backend Sub-story: EVENT-BE-1.1

**Title**: Implement `EventPublisher` — emit MissionCompleted event to stdout
**Traceability**: Architecture Section 5.1 (Event Publisher — publishes MissionCompleted events)

**Scenario**: EVENT-BE-1.1-S1

```
GIVEN a mission has been executed with mission_id, final_position (x, y, direction), and blocked_commands
WHEN EventPublisher.publish(mission_completed_event) is called
THEN a structured JSON event is written to stdout with:
  event_type = "MissionCompleted"
  mission_id = "<id>"
  final_position = {...}
  blocked_commands = [...]
  timestamp = "<ISO8601>"
  AND the call completes without error
```

**Scenario**: EVENT-BE-1.1-S2

```
GIVEN the EventPublisher encounters an error during event emission
WHEN the error is caught
THEN a RuntimeError is raised with the error details
  AND the error is logged at ERROR level with the mission_id
```

---

### Backend Sub-story: EVENT-BE-1.2

**Title**: Implement event publishing from MissionService after mission completion
**Traceability**: Architecture Section 5.1 (MissionService publishes events after mission execution)

**Scenario**: EVENT-BE-1.2-S1

```
GIVEN a mission has been executed and persisted successfully
WHEN MissionService.create_mission calls EventPublisher.publish
THEN the event payload contains mission_id, final_position, and blocked_commands
  AND the event is emitted to stdout
  AND the mission result is returned to the caller
```

**Scenario**: EVENT-BE-1.2-S2

```
GIVEN EventPublisher.publish raises an error
WHEN MissionService.create_mission handles the error
THEN the error is logged at ERROR level
  AND the mission result is still returned to the caller (event failure does not fail the mission)
```

---

### Infrastructure Sub-story: EVENT-INFRA-1.1

**Title**: Verify Docker container emits events to stdout
**Traceability**: Architecture Section 7.1 (Local Docker deployment — stdout logging)

**Scenario**: EVENT-INFRA-1.1-S1

```
GIVEN the Docker container is built
WHEN docker run mars-rover pytest tests/test_event_publisher.py is executed
THEN pytest discovers and runs all event publisher tests
  AND all tests pass
  AND the container exits with code 0
```

**Scenario**: EVENT-INFRA-1.1-S2

```
GIVEN a mission is executed inside the Docker container
WHEN the MissionCompleted event is published
THEN the event appears in docker logs output as a structured JSON line
  AND the event contains all required fields: event_type, mission_id, final_position, blocked_commands, timestamp
```

---

### Frontend Sub-story: EVENT-FE-1.1

**Title**: Define MissionCompleted event schema (stdout JSON payload contract)
**Traceability**: Architecture Section 3.3 (MissionCompleted outbound interface)

**Scenario**: EVENT-FE-1.1-S1

```
GIVEN a mission completes with final_position (x=1, y=3, direction="N") and no blocked commands
WHEN the MissionCompleted event is published to stdout
THEN the event conforms to:
  {
    "event_type": "MissionCompleted",
    "mission_id": "<uuid>",
    "final_position": { "x": 1, "y": 3, "direction": "N" },
    "blocked_commands": [],
    "timestamp": "<ISO8601>"
  }
```

**Scenario**: EVENT-FE-1.1-S2

```
GIVEN two missions with different mission_ids
WHEN both MissionCompleted events are published
THEN each event has a unique mission_id
  AND downstream consumers can use mission_id as an idempotency key to deduplicate processing
```
