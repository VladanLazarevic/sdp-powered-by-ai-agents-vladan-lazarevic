# User Stories — Mars Rover System

## Pareto Analysis

**Principle:** 20% of stories (Core) deliver 80% of system value.
A system with zero Core stories complete has zero utility.

### Core Stories (20% → 80% value)

| ID | Title | Domain File | Status |
|---|---|---|---|
| MISSION-STORY-1 | Submit a Mission | mission.md | ✅ Done |
| ROVER-STORY-1 | Execute Movement Commands | rover.md | ✅ Done |
| ROVER-STORY-2 | Enforce Plateau Boundary | rover.md | ✅ Done |
| ROVER-STORY-3 | Enforce Obstacle Avoidance | rover.md | ✅ Done |
| MISSION-STORY-2 | Retrieve Mission Result | mission.md | ✅ Done |
| PLATEAU-STORY-1 | Initialise Plateau Grid | plateau.md | ✅ Done |

### Supporting Stories (80%)

| ID | Title | Domain File | Status |
|---|---|---|---|
| MISSION-STORY-3 | Implement MissionRepository DynamoDB Adapter | mission.md | ✅ Done |
| EVENT-STORY-1 | Publish MissionCompleted Event | event.md | ✅ Done |
| OBS-STORY-1 | Structured Command Audit Logging | observability.md | ✅ Done |
| INFRA-STORY-1 | Deploy Full Stack via SAM | infra.md | ✅ Done |

---

## Progress Tracking

| Metric | Value |
|---|---|
| Total stories | 10 |
| Core stories done | 6 / 6 (100%) |
| Supporting stories done | 4 / 4 (100%) |
| Overall done | 10 / 10 (100%) |

**Status**: ✅ All stories complete — System ready for implementation
