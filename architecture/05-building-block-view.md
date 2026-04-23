# Chapter 5: Building Block View

## 5.1 Level 1 — Container Diagram

> Source: `architecture/diagrams/c4-container.puml`

![Container Diagram](diagrams/c4-container.svg)

```plantuml
@startuml c4-container
!include <C4/C4_Container>
LAYOUT_WITH_LEGEND()

Person(controller, "Mission Controller", "Submits missions via HTTP.")

System_Boundary(marsRover, "Mars Rover System") {
    Container(apigw, "API Gateway", "AWS API Gateway", "HTTPS entry point. Routes POST /v1/missions and GET /v1/missions/{id}.")
    Container(missionLambda, "Mission Lambda", "Python / AWS Lambda", "Handles mission creation and retrieval. Runs domain logic.")
    ContainerDb(dynamo, "Missions Table", "AWS DynamoDB", "Single-table store for missions and rover state.")
    Container(eventPublisher, "Event Publisher", "Python / AWS Lambda", "Publishes MissionCompleted events to EventBridge.")
}

System_Ext(eventbridge, "AWS EventBridge", "Receives MissionCompleted domain events.")

Rel(controller, apigw, "POST /v1/missions\nGET /v1/missions/{id}", "HTTPS/JSON")
Rel(apigw, missionLambda, "Invokes", "AWS proxy integration")
Rel(missionLambda, dynamo, "Reads / Writes mission", "AWS SDK")
Rel(missionLambda, eventPublisher, "Invokes async", "Lambda invoke")
Rel(eventPublisher, eventbridge, "PutEvents MissionCompleted", "AWS SDK")

@enduml
```

### Container Responsibilities

| Container | Technology | Responsibility |
|-----------|-----------|----------------|
| API Gateway | AWS API Gateway | TLS termination, request routing, throttling. |
| Mission Lambda | Python / AWS Lambda | Domain execution, persistence orchestration. |
| Missions Table | AWS DynamoDB | Single-table persistence for all mission records. |
| Event Publisher | Python / AWS Lambda | Async EventBridge publisher; decoupled from mission flow. |

---

## 5.2 Level 2 — Component Diagram (Mission Lambda)

> Source: `architecture/diagrams/c4-component.puml`

![Component Diagram](diagrams/c4-component.svg)

```plantuml
@startuml c4-component
!include <C4/C4_Component>
LAYOUT_WITH_LEGEND()

Container_Boundary(missionLambda, "Mission Lambda") {
    Component(handler, "Lambda Handler", "Python", "Parses API Gateway event; delegates to MissionService; formats HTTP response.")
    Component(missionService, "MissionService", "Python", "Application layer. Orchestrates mission creation and retrieval use cases.")
    Component(rover, "Rover Aggregate", "Python", "Domain aggregate. Enforces movement rules, boundary and obstacle checks.")
    Component(plateau, "Plateau", "Python", "Domain entity. Holds grid dimensions and obstacle positions.")
    Component(missionRepo, "MissionRepository", "Python / boto3", "DynamoDB adapter. Persists and retrieves Mission records.")
}

ContainerDb(dynamo, "Missions Table", "AWS DynamoDB", "Single-table store.")

Rel(handler, missionService, "Calls")
Rel(missionService, rover, "Creates and commands")
Rel(missionService, plateau, "Constructs")
Rel(missionService, missionRepo, "Saves / loads mission")
Rel(missionRepo, dynamo, "Reads / Writes", "AWS SDK")

@enduml
```

### Component Responsibilities

| Component | Layer | Responsibility |
|-----------|-------|----------------|
| Lambda Handler | Infrastructure | AWS event parsing; HTTP response formatting. |
| MissionService | Application | Use-case orchestration; no domain rule knowledge. |
| Rover Aggregate | Domain | Movement execution; boundary and obstacle invariants. |
| Plateau | Domain | Grid dimensions and obstacle map. |
| MissionRepository | Infrastructure | DynamoDB single-table read/write adapter. |
