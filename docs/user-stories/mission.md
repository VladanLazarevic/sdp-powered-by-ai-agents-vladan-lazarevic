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
  AND no persistence write is attempted
```

---

### Backend Sub-story: MISSION-BE-1.2

**Title**: Implement `Handler` — parse HTTP request and return HTTP response
**Traceability**: Architecture Section 5.2 (Handler component), Section 3.3 (POST /v1/missions interface), Section 8.2 (error response shape)

**Scenario**: MISSION-BE-1.2-S1

```
GIVEN a valid HTTP request with a JSON body containing plateau, start, and commands
WHEN the Handler invokes MissionService.create_mission
THEN the handler returns HTTP 201 with a JSON body containing mission_id, final_position, and blocked_commands
```

**Scenario**: MISSION-BE-1.2-S2

```
GIVEN an HTTP request with a malformed or missing body field
WHEN the Handler attempts to parse the request
THEN the handler returns HTTP 400 with an error response body: {"error": "<ErrorType>", "message": "<detail>"}
```

---

### Infrastructure Sub-story: MISSION-INFRA-1.1

**Title**: Verify Docker container can execute mission creation logic
**Traceability**: Architecture Section 7.1 (Local Docker deployment)

**Scenario**: MISSION-INFRA-1.1-S1

```
GIVEN the Dockerfile installs all dependencies and copies application code
WHEN docker build -t mars-rover . is executed
THEN the build completes successfully
  AND the application code is available in the container
```

**Scenario**: MISSION-INFRA-1.1-S2

```
GIVEN the Docker container is built
WHEN docker run mars-rover pytest tests/test_mission.py is executed
THEN pytest discovers and runs all mission creation tests
  AND all tests pass
  AND the container exits with code 0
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
**Traceability**: Architecture Section 5.2 (MissionService component), Section 3.3 (GET /v1/missions/{id} interface)

**Scenario**: MISSION-BE-2.1-S1

```
GIVEN a mission with a known mission_id was previously persisted to local storage
WHEN MissionService.get_mission(mission_id) is called
THEN the MissionRepository loads the record by mission_id
  AND a MissionResult containing final_position, direction, and blocked_commands is returned
```

**Scenario**: MISSION-BE-2.1-S2

```
GIVEN a mission_id that does not exist in local storage
WHEN MissionService.get_mission(mission_id) is called
THEN a MissionNotFoundError is raised
```

---

### Backend Sub-story: MISSION-BE-2.2

**Title**: Implement `Handler` — parse GET /v1/missions/{id} path parameter and return HTTP response
**Traceability**: Architecture Section 5.2 (Handler component), Section 3.3 (GET /v1/missions/{id}), Section 8.2 (error response shape)

**Scenario**: MISSION-BE-2.2-S1

```
GIVEN a valid HTTP request for GET /v1/missions/{id} with a known mission_id in the path
WHEN the Handler calls MissionService.get_mission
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

**Title**: Verify Docker container can execute mission retrieval logic
**Traceability**: Architecture Section 7.1 (Local Docker deployment)

**Scenario**: MISSION-INFRA-2.1-S1

```
GIVEN the Docker container is built with all dependencies
WHEN docker run mars-rover pytest tests/test_mission_retrieval.py is executed
THEN pytest discovers and runs all mission retrieval tests
  AND all tests pass
  AND the container exits with code 0
```

**Scenario**: MISSION-INFRA-2.1-S2

```
GIVEN a mission is persisted to local storage inside the container
WHEN the retrieval logic is executed
THEN the mission record is loaded successfully
  AND all fields are correctly deserialised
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

## [MISSION-STORY-3] Implement MissionRepository Local Adapter

**Original Story**: AS A Developer I WANT a `MissionRepository` adapter that serialises and deserialises `Mission` records to and from local file system SO THAT the application layer can persist and retrieve missions without knowing any storage details.

---

### Backend Sub-story: MISSION-BE-3.1

**Title**: Implement `MissionRepository.save` — serialise and write to local file system
**Traceability**: Architecture Section 5.2 (MissionRepository infrastructure component)

**Scenario**: MISSION-BE-3.1-S1

```
GIVEN a Mission record with mission_id, plateau, final_position, direction, and blocked_commands
WHEN MissionRepository.save(mission) is called
THEN a JSON file is written to the local file system with name <mission_id>.json
  AND the file contains all mission fields serialised as JSON
  AND the call completes without error
```

**Scenario**: MISSION-BE-3.1-S2

```
GIVEN the local file system is unavailable (simulated via mock)
WHEN MissionRepository.save(mission) is called
THEN an IOError propagates to the application layer
  AND no partial state is written
```

---

### Backend Sub-story: MISSION-BE-3.2

**Title**: Implement `MissionRepository.get` — read from file system and deserialise to Mission
**Traceability**: Architecture Section 5.2 (MissionRepository), Section 8.2 (MissionNotFoundError on missing file)

**Scenario**: MISSION-BE-3.2-S1

```
GIVEN a JSON file exists at <mission_id>.json in the local storage directory
WHEN MissionRepository.get("abc-123") is called
THEN the file is read and deserialised into a Mission with correct final_position and blocked_commands
```

**Scenario**: MISSION-BE-3.2-S2

```
GIVEN no file exists for the given mission_id
WHEN MissionRepository.get("<unknown-id>") is called
THEN a MissionNotFoundError is raised
```

---

### Infrastructure Sub-story: MISSION-INFRA-3.1

**Title**: Verify Docker container can persist and retrieve mission files
**Traceability**: Architecture Section 7.1 (Local Docker deployment — local file system persistence)

**Scenario**: MISSION-INFRA-3.1-S1

```
GIVEN the Docker container is built
WHEN docker run mars-rover pytest tests/test_mission_repository.py is executed
THEN pytest discovers and runs all repository tests
  AND all file system read/write operations succeed
  AND all tests pass
```

**Scenario**: MISSION-INFRA-3.1-S2

```
GIVEN a mission is saved to the local file system inside the container
WHEN the container is stopped and restarted with a mounted volume
THEN the mission file persists across container restarts
  AND the mission can be retrieved successfully
```

---

### Frontend Sub-story: MISSION-FE-3.1

**Title**: Ensure persistence errors surface as HTTP 500 in the API response
**Traceability**: Architecture Section 8.2 (infrastructure errors → 500 Internal Server Error), Section 3.3 (POST /v1/missions and GET /v1/missions/{id} interfaces)

**Scenario**: MISSION-FE-3.1-S1

```
GIVEN the file system adapter raises an unhandled IOError during a POST /v1/missions request
WHEN the Handler catches the exception
THEN the API returns HTTP 500 with body:
  { "error": "InternalServerError", "message": "An unexpected error occurred" }
  AND the full exception is logged at ERROR level with the mission_id correlation field
```
