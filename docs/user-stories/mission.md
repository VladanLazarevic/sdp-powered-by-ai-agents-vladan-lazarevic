# Mission Domain — User Stories

---

## [MISSION-STORY-1] Submit a Mission

**Original Story**: AS A Mission Controller I WANT to submit a plateau definition, a starting position, and a command sequence via HTTP SO THAT the rover executes the commands and I receive the final position and direction in the response.

---

### Backend Sub-story: MISSION-BE-1.1

**Title**: Implement `MissionService.create_mission` use-case orchestration
**Traceability**: Architecture Section 5.2 (MissionService component), Section 6.1 (Create Mission happy path sequence)

**Scenario**: MISSION-BE-1.1-S1

```
GIVEN a valid plateau definition, a valid starting position and direction, and a non-empty command sequence
WHEN MissionService.create_mission is called
THEN a Rover aggregate is constructed with the plateau and starting state,
  AND all commands are executed in order,
  AND a Mission record containing the final position, direction, and blocked_commands list is returned
```

**Scenario**: MISSION-BE-1.1-S2

```
GIVEN a plateau definition with invalid dimensions (e.g. width = 0)
WHEN MissionService.create_mission is called
THEN an InvalidPlateauError is raised
  AND no DynamoDB write is attempted
```

---

### Backend Sub-story: MISSION-BE-1.2

**Title**: Implement `Lambda Handler` — parse API Gateway proxy event and return HTTP response
**Traceability**: Architecture Section 5.2 (Lambda Handler component), Section 3.3 (POST /v1/missions interface), Section 8.2 (error response shape)

**Scenario**: MISSION-BE-1.2-S1

```
GIVEN a valid API Gateway proxy event with a JSON body containing plateau, start, and commands
WHEN the Lambda Handler invokes MissionService.create_mission
THEN the handler returns HTTP 201 with a JSON body containing mission_id, final_position, and blocked_commands
```

**Scenario**: MISSION-BE-1.2-S2

```
GIVEN an API Gateway proxy event with a malformed or missing body field
WHEN the Lambda Handler attempts to parse the request
THEN the handler returns HTTP 400 with an error response body: {"error": "<ErrorType>", "message": "<detail>"}
```

---

### Infrastructure Sub-story: MISSION-INFRA-1.1

**Title**: Define `MissionFunction` Lambda and `POST /v1/missions` API Gateway route in SAM template
**Traceability**: Architecture Section 7.1 (Deployment diagram), Section 7.2 (Infrastructure inventory), ADR-001 (Serverless-first), ADR-005 (AWS SAM IaC)

**Scenario**: MISSION-INFRA-1.1-S1

```
GIVEN the SAM template defines a MissionFunction with Python 3.12 runtime, 256 MB memory, 30 s timeout,
  AND an API Gateway event source mapped to POST /v1/missions
WHEN sam deploy is executed
THEN a CloudFormation stack is created containing the Lambda function and the API Gateway stage /v1
  AND the function environment includes TABLE_NAME, EVENT_BUS_NAME, EVENT_PUBLISHER_FUNCTION, and LOG_LEVEL
```

**Scenario**: MISSION-INFRA-1.1-S2

```
GIVEN the deployed stack
WHEN a POST /v1/missions request is sent to the API Gateway endpoint
THEN API Gateway proxies the request to MissionFunction and returns the Lambda response to the caller
```

---

### Frontend Sub-story: MISSION-FE-1.1

**Title**: Define `POST /v1/missions` request and response JSON schema
**Traceability**: Architecture Section 3.3 (External interfaces), Section 6.1 (Create Mission sequence — request/response fields)

**Scenario**: MISSION-FE-1.1-S1

```
GIVEN the API contract for POST /v1/missions
WHEN a Mission Controller sends a request body:
  {
    "plateau": { "width": 5, "height": 5, "obstacles": [[1,2]] },
    "start":   { "x": 0, "y": 0, "direction": "N" },
    "commands": ["M", "M", "R", "M"]
  }
THEN the API returns HTTP 201 with body:
  {
    "mission_id": "<uuid>",
    "final_position": { "x": 1, "y": 2, "direction": "E" },
    "blocked_commands": []
  }
```

**Scenario**: MISSION-FE-1.1-S2

```
GIVEN a request where one command would move the rover out of bounds
WHEN the API processes the mission
THEN the response is still HTTP 201
  AND blocked_commands contains the index and reason for each skipped command
```

---

## [MISSION-STORY-2] Retrieve Mission Result

**Original Story**: AS A Mission Controller I WANT to retrieve the outcome of a previously submitted mission by its ID via HTTP SO THAT I can inspect the final position, direction, and any blocked commands after the fact.

---

### Backend Sub-story: MISSION-BE-2.1

**Title**: Implement `MissionService.get_mission` use-case — load mission record by ID
**Traceability**: Architecture Section 5.2 (MissionService component), Section 3.3 (GET /v1/missions/{id} interface), ADR-003 (DynamoDB single-table, PK=MISSION#<id>)

**Scenario**: MISSION-BE-2.1-S1

```
GIVEN a mission with a known mission_id was previously persisted to DynamoDB
WHEN MissionService.get_mission(mission_id) is called
THEN the MissionRepository loads the item by PK = "MISSION#<mission_id>"
  AND a MissionResult containing final_position, direction, and blocked_commands is returned
```

**Scenario**: MISSION-BE-2.1-S2

```
GIVEN a mission_id that does not exist in DynamoDB
WHEN MissionService.get_mission(mission_id) is called
THEN a MissionNotFoundError is raised
```

---

### Backend Sub-story: MISSION-BE-2.2

**Title**: Implement `Lambda Handler` — parse GET /v1/missions/{id} path parameter and return HTTP response
**Traceability**: Architecture Section 5.2 (Lambda Handler component), Section 3.3 (GET /v1/missions/{id}), Section 8.2 (error response shape)

**Scenario**: MISSION-BE-2.2-S1

```
GIVEN a valid API Gateway proxy event for GET /v1/missions/{id} with a known mission_id in the path
WHEN the Lambda Handler calls MissionService.get_mission
THEN the handler returns HTTP 200 with a JSON body containing mission_id, final_position, and blocked_commands
```

**Scenario**: MISSION-BE-2.2-S2

```
GIVEN a GET request with a mission_id that does not exist
WHEN MissionService.get_mission raises MissionNotFoundError
THEN the handler returns HTTP 404 with body: {"error": "MissionNotFoundError", "message": "Mission <id> not found"}
```

---

### Infrastructure Sub-story: MISSION-INFRA-2.1

**Title**: Add GET /v1/missions/{id} API Gateway route to SAM template
**Traceability**: Architecture Section 7.1 (Deployment diagram — API Gateway routes /v1/missions), Section 7.2 (Mission Lambda resource), ADR-005 (SAM IaC)

**Scenario**: MISSION-INFRA-2.1-S1

```
GIVEN the SAM template defines a second API Gateway event source on MissionFunction
  AND the event is mapped to GET /v1/missions/{id}
WHEN sam deploy is executed
THEN the CloudFormation stack exposes GET /v1/missions/{id} proxied to MissionFunction
  AND no additional Lambda function is provisioned (same function handles both routes)
```

**Scenario**: MISSION-INFRA-2.1-S2

```
GIVEN the deployed stack
WHEN a GET /v1/missions/{id} request is sent with a valid mission_id
THEN API Gateway proxies the request and returns the Lambda response within 30 seconds (function timeout)
```

---

### Frontend Sub-story: MISSION-FE-2.1

**Title**: Define GET /v1/missions/{id} response JSON schema
**Traceability**: Architecture Section 3.3 (GET /v1/missions/{id} external interface), Section 6.1 (MissionResult fields: final_position, blocked_commands)

**Scenario**: MISSION-FE-2.1-S1

```
GIVEN a previously submitted mission with id "abc-123"
WHEN GET /v1/missions/abc-123 is called
THEN the API returns HTTP 200 with body:
  {
    "mission_id": "abc-123",
    "final_position": { "x": 1, "y": 3, "direction": "N" },
    "blocked_commands": []
  }
```

**Scenario**: MISSION-FE-2.1-S2

```
GIVEN a mission_id that does not exist
WHEN GET /v1/missions/<unknown-id> is called
THEN the API returns HTTP 404 with body:
  { "error": "MissionNotFoundError", "message": "Mission <unknown-id> not found" }
```

---

## [MISSION-STORY-3] Implement MissionRepository DynamoDB Adapter

**Original Story**: AS A Developer I WANT a `MissionRepository` adapter that serialises and deserialises `Mission` records to and from DynamoDB SO THAT the application layer can persist and retrieve missions without knowing any DynamoDB details.

> **Scope note:** Table definition (PK/SK schema, SAM resource, PAY_PER_REQUEST) is covered by PLATEAU-INFRA-1.1. This story covers only the boto3 adapter implementation and its operational alarm.

---

### Backend Sub-story: MISSION-BE-3.1

**Title**: Implement `MissionRepository.save` — serialise and PutItem to DynamoDB
**Traceability**: Architecture Section 5.2 (MissionRepository infrastructure component), ADR-003 (single-table, PK=MISSION#<id>, SK=METADATA), Section 8.5 (infrastructure layer tested with moto)

**Scenario**: MISSION-BE-3.1-S1

```
GIVEN a Mission record with mission_id, plateau, final_position, direction, and blocked_commands
WHEN MissionRepository.save(mission) is called
THEN a DynamoDB PutItem is issued with:
    PK = "MISSION#<mission_id>"
    SK = "METADATA"
    final_position = { "x": <int>, "y": <int>, "direction": "<str>" }
    blocked_commands = [ { "index": <int>, "command": "<str>", "reason": "<str>" }, ... ]
  AND the call completes without error
```

**Scenario**: MISSION-BE-3.1-S2

```
GIVEN the DynamoDB table is unavailable (simulated via moto or mock)
WHEN MissionRepository.save(mission) is called
THEN a ClientError propagates to the application layer
  AND no partial state is written
```

---

### Backend Sub-story: MISSION-BE-3.2

**Title**: Implement `MissionRepository.get` — GetItem and deserialise to Mission
**Traceability**: Architecture Section 5.2 (MissionRepository), ADR-003 (single-table GetItem by PK), Section 8.2 (MissionNotFoundError on missing item)

**Scenario**: MISSION-BE-3.2-S1

```
GIVEN a DynamoDB item exists with PK="MISSION#abc-123", SK="METADATA"
WHEN MissionRepository.get("abc-123") is called
THEN the item is fetched and deserialised into a Mission with correct final_position and blocked_commands
```

**Scenario**: MISSION-BE-3.2-S2

```
GIVEN no item exists for the given mission_id
WHEN MissionRepository.get("<unknown-id>") is called
THEN a MissionNotFoundError is raised
```

---

### Infrastructure Sub-story: MISSION-INFRA-3.1

**Title**: Create CloudWatch Alarm for DynamoDB system errors on the Missions Table
**Traceability**: Architecture Section 8.3 (Observability), Section 7.2 (Missions Table resource), ADR-005 (SAM IaC)

**Scenario**: MISSION-INFRA-3.1-S1

```
GIVEN the SAM template defines a CloudWatch Alarm on the DynamoDB metric "SystemErrors"
  AND the alarm threshold is >= 1 over a 1-minute period for the "mars-rover-missions" table
WHEN a DynamoDB system error occurs (e.g. internal AWS failure)
THEN the alarm transitions to ALARM state
  AND an SNS notification is published to the configured ops topic
```

**Scenario**: MISSION-INFRA-3.1-S2

```
GIVEN the SAM template defines a CloudWatch Alarm on "ThrottledRequests" for the Missions Table
  AND the threshold is >= 5 over a 5-minute period
WHEN DynamoDB request throttling is detected
THEN the alarm transitions to ALARM state
```

---

### Frontend Sub-story: MISSION-FE-3.1

**Title**: Ensure persistence errors surface as HTTP 500 in the API response
**Traceability**: Architecture Section 8.2 (infrastructure errors → 500 Internal Server Error), Section 3.3 (POST /v1/missions and GET /v1/missions/{id} interfaces)

**Scenario**: MISSION-FE-3.1-S1

```
GIVEN the DynamoDB adapter raises an unhandled ClientError during a POST /v1/missions request
WHEN the Lambda Handler catches the exception
THEN the API returns HTTP 500 with body:
  { "error": "InternalServerError", "message": "An unexpected error occurred" }
  AND the full exception is logged at ERROR level with the mission_id correlation field
```
