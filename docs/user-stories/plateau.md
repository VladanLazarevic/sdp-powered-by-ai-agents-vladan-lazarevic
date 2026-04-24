# Plateau Domain — User Stories

---

## [PLATEAU-STORY-1] Initialise Plateau Grid

**Original Story**: AS A Mission Controller I WANT to define a rectangular plateau with a width, height, and optional obstacle positions SO THAT the rover has a bounded grid to navigate and all boundary and obstacle rules are enforced against it.

---

### Backend Sub-story: PLATEAU-BE-1.1

**Title**: Implement `Plateau` entity — construction, dimension validation, and obstacle registration
**Traceability**: Architecture Section 4.2 (Plateau domain entity, holds grid dimensions and obstacle positions), Section 5.2 (Plateau component constructed by MissionService), ADR-002 (Pure Python domain layer)

**Scenario**: PLATEAU-BE-1.1-S1

```
GIVEN width=5 and height=5 with obstacles=[(1,2),(3,3)]
WHEN Plateau(width=5, height=5, obstacles=[(1,2),(3,3)]) is constructed
THEN the plateau has valid dimensions
  AND is_within_bounds(0, 0) returns True
  AND is_within_bounds(4, 4) returns True
  AND is_within_bounds(5, 0) returns False
```

**Scenario**: PLATEAU-BE-1.1-S2

```
GIVEN width=0 or height=0
WHEN Plateau is constructed
THEN an InvalidPlateauError is raised
```

**Scenario**: PLATEAU-BE-1.1-S3

```
GIVEN an obstacle position outside the plateau bounds (e.g. (6, 6) on a 5×5 grid)
WHEN Plateau is constructed
THEN an InvalidPlateauError is raised
```

---

### Backend Sub-story: PLATEAU-BE-1.2

**Title**: Implement `MissionService` plateau construction from API request payload
**Traceability**: Architecture Section 5.2 (MissionService constructs Plateau before creating Rover), Section 6.1 (create_mission sequence — svc constructs plateau), Section 8.2 (InvalidPlateauError maps to HTTP 400)

**Scenario**: PLATEAU-BE-1.2-S1

```
GIVEN a valid mission request payload with plateau: {width: 5, height: 5, obstacles: [[1,2]]}
WHEN MissionService.create_mission parses the plateau definition
THEN a Plateau entity is constructed and passed to the Rover aggregate
  AND no exception is raised
```

**Scenario**: PLATEAU-BE-1.2-S2

```
GIVEN a mission request payload with plateau: {width: -1, height: 5, obstacles: []}
WHEN MissionService.create_mission attempts to construct the Plateau
THEN an InvalidPlateauError is raised
  AND the Lambda Handler returns HTTP 400
```

---

### Infrastructure Sub-story: PLATEAU-INFRA-1.1

**Title**: Define DynamoDB single-table schema for Mission records including plateau metadata
**Traceability**: Architecture Section 7.2 (Missions Table — DynamoDB on-demand, single-table), ADR-003 (PK=MISSION#<id>, SK=METADATA), ADR-005 (SAM IaC)

**Scenario**: PLATEAU-INFRA-1.1-S1

```
GIVEN the SAM template defines a DynamoDB table "mars-rover-missions"
  AND BillingMode is PAY_PER_REQUEST
  AND the table has PK (String) and SK (String) as the key schema
WHEN sam deploy is executed
THEN the table is created with on-demand capacity
  AND a PutItem with PK="MISSION#<id>", SK="METADATA" persists the full mission record
  including plateau width, height, obstacle list, final_position, and blocked_commands
```

**Scenario**: PLATEAU-INFRA-1.1-S2

```
GIVEN the DynamoDB table exists
WHEN a GetItem is performed with PK="MISSION#<id>", SK="METADATA"
THEN the full mission record is returned including the original plateau definition
```

---

### Frontend Sub-story: PLATEAU-FE-1.1

**Title**: Define plateau object schema in POST /v1/missions request
**Traceability**: Architecture Section 3.3 (POST /v1/missions inbound interface), Section 1.1 (plateau map: grid size + obstacle positions)

**Scenario**: PLATEAU-FE-1.1-S1

```
GIVEN the API schema for POST /v1/missions
WHEN the request body contains:
  {
    "plateau": { "width": 5, "height": 5, "obstacles": [[1,2],[3,3]] },
    "start":   { "x": 0, "y": 0, "direction": "N" },
    "commands": ["M", "R", "M"]
  }
THEN the request is accepted and the plateau is constructed with the given dimensions and obstacles
```

**Scenario**: PLATEAU-FE-1.1-S2

```
GIVEN a request with a missing "plateau" field or width/height of zero
WHEN the API processes the request
THEN the API returns HTTP 400 with body:
  { "error": "InvalidPlateauError", "message": "Plateau dimensions must be greater than zero" }
```
