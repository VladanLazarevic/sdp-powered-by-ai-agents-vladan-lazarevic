# Event Domain — User Stories

---

## [EVENT-STORY-1] Publish MissionCompleted Event

**Original Story**: AS A Developer I WANT the system to publish a `MissionCompleted` event to EventBridge after every mission execution SO THAT downstream consumers can react to mission outcomes without coupling to the mission flow.

---

### Backend Sub-story: EVENT-BE-1.1

**Title**: Implement `EventPublisherFunction` handler — call `EventBridge.PutEvents` with MissionCompleted payload
**Traceability**: Architecture Section 5.1 (Event Publisher container — publishes MissionCompleted to EventBridge), ADR-004 (async Lambda invoke → EventBridge PutEvents)

**Scenario**: EVENT-BE-1.1-S1

```
GIVEN the Event Publisher Lambda receives an invocation payload containing
  mission_id, final_position (x, y, direction), and blocked_commands
WHEN the handler calls EventBridge.PutEvents
THEN a single event is published to the "mars-rover-bus" with:
  Source = "mars-rover"
  DetailType = "MissionCompleted"
  Detail = { "mission_id": "<id>", "final_position": {...}, "blocked_commands": [...] }
  AND the handler returns without error
```

**Scenario**: EVENT-BE-1.1-S2

```
GIVEN EventBridge.PutEvents returns a response with FailedEntryCount > 0
WHEN the handler processes the response
THEN a RuntimeError is raised with the failed entry details
  AND the error is logged at ERROR level with the mission_id
```

---

### Backend Sub-story: EVENT-BE-1.2

**Title**: Implement async Lambda invoke of EventPublisherFunction from MissionService
**Traceability**: Architecture Section 5.1 (MissionLambda invokes EventPublisher async), ADR-004 (async invoke keeps HTTP latency unaffected)

**Scenario**: EVENT-BE-1.2-S1

```
GIVEN a mission has been executed and persisted successfully
WHEN MissionService.create_mission calls Lambda.invoke with InvocationType="Event"
THEN the invocation payload contains mission_id, final_position, and blocked_commands
  AND the HTTP response is returned to the caller without waiting for the event publisher to complete
```

**Scenario**: EVENT-BE-1.2-S2

```
GIVEN Lambda.invoke raises a ClientError (e.g. function not found)
WHEN MissionService.create_mission handles the error
THEN the error is logged at ERROR level
  AND the mission result is still returned to the caller (event failure does not fail the mission)
```

---

### Infrastructure Sub-story: EVENT-INFRA-1.1

**Title**: Define `EventPublisherFunction` Lambda and `mars-rover-bus` EventBridge custom bus in SAM template
**Traceability**: Architecture Section 7.2 (Event Publisher Lambda: Python 3.12, 128 MB, 10 s timeout; Mars Rover Event Bus: custom EventBridge bus), ADR-004 (EventBridge custom bus), ADR-005 (SAM IaC)

**Scenario**: EVENT-INFRA-1.1-S1

```
GIVEN the SAM template defines an EventPublisherFunction with Python 3.12 runtime, 128 MB memory, 10 s timeout
  AND an EventBridgeEventBus resource named "mars-rover-bus"
  AND the function environment includes EVENT_BUS_NAME resolved via !Ref
WHEN sam deploy is executed
THEN the CloudFormation stack contains both the EventPublisherFunction and the mars-rover-bus
  AND the function has an IAM role granting only events:PutEvents on the bus ARN
```

**Scenario**: EVENT-INFRA-1.1-S2

```
GIVEN the deployed stack
WHEN MissionFunction invokes EventPublisherFunction asynchronously
THEN EventPublisherFunction publishes to mars-rover-bus
  AND the event appears in CloudWatch Logs for EventPublisherFunction within 60 seconds
```

---

### Infrastructure Sub-story: EVENT-INFRA-1.2

**Title**: Create CloudWatch Alarm for EventPublisherFunction errors
**Traceability**: Architecture Section 8.3 (errors logged at ERROR level), Section 7.2 (Event Publisher Lambda resource), ADR-005 (SAM IaC)

**Scenario**: EVENT-INFRA-1.2-S1

```
GIVEN the SAM template defines a CloudWatch Alarm on the Lambda metric "Errors"
  AND the alarm is scoped to EventPublisherFunction with threshold >= 1 over a 1-minute period
WHEN EventPublisherFunction throws an unhandled exception or PutEvents fails
THEN the alarm transitions to ALARM state
  AND an SNS notification is published to the configured ops topic
```

---

### Frontend Sub-story: EVENT-FE-1.1

**Title**: Define MissionCompleted event schema (Detail payload contract)
**Traceability**: Architecture Section 3.3 (EventBridge MissionCompleted outbound interface), ADR-004 (mission_id as idempotency key)

**Scenario**: EVENT-FE-1.1-S1

```
GIVEN a mission completes with final_position (x=1, y=3, direction="N") and no blocked commands
WHEN the MissionCompleted event is published to EventBridge
THEN the event Detail conforms to:
  {
    "mission_id": "<uuid>",
    "final_position": { "x": 1, "y": 3, "direction": "N" },
    "blocked_commands": []
  }
```

**Scenario**: EVENT-FE-1.1-S2

```
GIVEN two invocations of EventPublisherFunction with the same mission_id
WHEN a downstream consumer receives both events
THEN the consumer can use mission_id as an idempotency key to deduplicate processing
```
