# Chapter 6: Runtime View

## 6.1 Scenario 1 — Create Mission (Happy Path)

All commands execute without obstruction. The rover reaches its final position and a `MissionCompleted` event is published asynchronously.

> Source: `architecture/diagrams/seq-create-mission.puml`

![Create Mission Sequence](diagrams/seq-create-mission.svg)

```plantuml
@startuml seq-create-mission
title Create Mission — Happy Path

actor "Mission Controller" as ctrl
participant "API Gateway" as apigw
participant "Lambda Handler" as handler
participant "MissionService" as svc
participant "Rover Aggregate" as rover
participant "MissionRepository" as repo
participant "Event Publisher\n(Lambda)" as pub
participant "EventBridge" as eb
database "DynamoDB" as db

ctrl -> apigw : POST /v1/missions\n{plateau, start, commands}
apigw -> handler : proxy event

handler -> svc : create_mission(plateau, start, commands)
svc -> rover : Rover(start, plateau)
svc -> rover : execute(commands)
rover -> rover : apply each command\n(skip if blocked)
rover --> svc : final_position, blocked_commands

svc -> repo : save(mission)
repo -> db : PutItem
db --> repo : OK
repo --> svc : mission_id

svc --> handler : MissionResult
handler --> apigw : 201 {mission_id, final_position}
apigw --> ctrl : 201 response

handler -> pub : invoke async (MissionCompleted payload)
pub -> eb : PutEvents
eb --> pub : OK

@enduml
```

**Key runtime properties:**
- The HTTP response is returned before the EventBridge publish completes (async invoke).
- The `Rover` aggregate processes the full command sequence in-memory; no I/O during execution.

---

## 6.2 Scenario 2 — Create Mission (Blocked Move)

One or more commands are skipped because the next cell is out of bounds or contains an obstacle. The rover reports its actual final position plus the list of blocked commands.

> Source: `architecture/diagrams/seq-blocked-move.puml`

![Blocked Move Sequence](diagrams/seq-blocked-move.svg)

```plantuml
@startuml seq-blocked-move
title Create Mission — Blocked Move

actor "Mission Controller" as ctrl
participant "API Gateway" as apigw
participant "Lambda Handler" as handler
participant "MissionService" as svc
participant "Rover Aggregate" as rover
participant "MissionRepository" as repo
database "DynamoDB" as db

ctrl -> apigw : POST /v1/missions\n{plateau, start, commands}
apigw -> handler : proxy event

handler -> svc : create_mission(plateau, start, commands)
svc -> rover : Rover(start, plateau)

loop for each command
    svc -> rover : execute(command)
    alt move is safe
        rover -> rover : update position
    else boundary or obstacle
        rover -> rover : skip command\nrecord as blocked
    end
end

rover --> svc : final_position, blocked_commands

svc -> repo : save(mission)
repo -> db : PutItem
db --> repo : OK

svc --> handler : MissionResult (includes blocked list)
handler --> apigw : 201 {mission_id, final_position, blocked_commands}
apigw --> ctrl : 201 response

@enduml
```

**Key runtime properties:**
- A blocked move is **not an error** — the mission still succeeds with a `201`.
- The `blocked_commands` list in the response provides full observability into which commands were skipped and why.
- No event is published for individual blocked moves; the aggregate `MissionCompleted` event carries the full blocked list.
