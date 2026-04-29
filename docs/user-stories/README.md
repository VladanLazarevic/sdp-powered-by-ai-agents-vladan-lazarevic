# User Stories — Mars Rover System

## Pareto Analysis

**Principle:** 20% of stories (Core) deliver 80% of system value.
A system with zero Core stories complete has zero utility.

### Core Stories (20% → 80% value)

| ID | Title | Domain File | Status |
|---|---|---|---|
| MISSION-STORY-1 | Submit a Mission | mission.md | ⏳ Pending |
| ROVER-STORY-1 | Execute Movement Commands | rover.md | ⏳ Pending |
| ROVER-STORY-2 | Enforce Plateau Boundary | rover.md | ⏳ Pending |
| ROVER-STORY-3 | Enforce Obstacle Avoidance | rover.md | ⏳ Pending |
| MISSION-STORY-2 | Retrieve Mission Result | mission.md | ⏳ Pending |
| PLATEAU-STORY-1 | Initialise Plateau Grid | plateau.md | ⏳ Pending |

### Supporting Stories (80%)

| ID | Title | Domain File | Status |
|---|---|---|---|
| MISSION-STORY-3 | Implement MissionRepository Local Adapter | mission.md | ⏳ Pending |
| EVENT-STORY-1 | Publish MissionCompleted Event | event.md | ⏳ Pending |
| OBS-STORY-1 | Structured Command Audit Logging | observability.md | ⏳ Pending |
| INFRA-STORY-1 | Deploy Full Stack via Docker | infra.md | ⏳ Pending |

---

## Progress Tracking

| Metric | Value |
|---|---|
| Total stories | 10 |
| Core stories done | 0 / 6 (0%) |
| Supporting stories done | 0 / 4 (0%) |
| Overall done | 0 / 10 (0%) |

**Status**: ⏳ Ready for implementation — All stories regenerated for Local Docker deployment
