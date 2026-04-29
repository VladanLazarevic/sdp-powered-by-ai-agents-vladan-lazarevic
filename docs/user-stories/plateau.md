# Plateau Domain — User Stories

---

## [PLATEAU-STORY-1] Initialise Plateau Grid

**Original Story**: AS A Mission Controller I WANT to define a rectangular plateau with a width, height, and optional obstacle positions SO THAT the rover has a bounded grid to navigate and all boundary and obstacle rules are enforced against it.

---

### Backend Sub-story: PLATEAU-BE-1.1

**Title**: Implement `Plateau` entity — construction, dimension validation, and obstacle registration
**Traceability**: Architecture Section 5.2 (Plateau domain entity, holds grid dimensions and obstacle positions)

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
  AND the handler returns HTTP 400
```

---

### Infrastructure Sub-story: PLATEAU-INFRA-1.1

**Title**: Verify Docker build includes all dependencies for Plateau entity
**Traceability**: Architecture Section 7.2 (Local Docker deployment)

**Scenario**: PLATEAU-INFRA-1.1-S1

```
GIVEN the Dockerfile copies requirements.txt and installs dependencies
WHEN docker build -t mars-rover . is executed
THEN the build completes successfully
  AND all Python dependencies are installed in the container
  AND no dependency errors occur during build
```

**Scenario**: PLATEAU-INFRA-1.1-S2

```
GIVEN the Docker container is built
WHEN docker run mars-rover pytest tests/test_plateau.py is executed
THEN pytest discovers and runs all Plateau entity tests
  AND all tests pass
  AND the container exits with code 0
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
