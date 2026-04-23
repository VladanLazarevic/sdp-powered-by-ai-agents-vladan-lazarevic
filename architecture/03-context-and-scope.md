# Chapter 3: System Scope and Context

## 3.1 System Scope

The **Mars Rover System** is the single deployable unit under design. It:

- Accepts a plateau definition (grid size + obstacle positions) and a command sequence (`L`, `R`, `M`).
- Executes the commands against the domain rules (boundary / obstacle detection).
- Persists each mission and its outcome.
- Publishes a domain event when a mission completes.

Everything outside this boundary — the HTTP client, the event consumer, and the AWS managed services — is an **external system**.

## 3.2 Context Diagram

> Source: `architecture/diagrams/c4-context.puml`

![System Context Diagram](diagrams/c4-context.svg)

```plantuml
@startuml c4-context
!include <C4/C4_Context>
LAYOUT_WITH_LEGEND()

Person(controller, "Mission Controller", "Submits rover missions and queries final positions via HTTP.")
Person(developer, "Developer", "Runs domain logic locally with PyTest; deploys via IaC.")

System(marsRover, "Mars Rover System", "Accepts a plateau map and a command sequence; returns the rover's final position and direction. Persists mission history.")

System_Ext(aws_eventbridge, "AWS EventBridge", "Receives domain events (e.g. MissionCompleted) for audit and future integrations.")

Rel(controller, marsRover, "POST /v1/missions", "HTTPS/JSON")
Rel(controller, marsRover, "GET /v1/missions/{id}", "HTTPS/JSON")
Rel(developer, marsRover, "Deploys & tests", "SAM CLI / PyTest")
Rel(marsRover, aws_eventbridge, "Publishes domain events", "AWS SDK")

@enduml
```

## 3.3 External Interfaces

| Interface | Direction | Protocol | Description |
|-----------|-----------|----------|-------------|
| `POST /v1/missions` | Inbound | HTTPS / JSON | Create a new mission (plateau + commands). Returns mission ID and result. |
| `GET /v1/missions/{id}` | Inbound | HTTPS / JSON | Retrieve the outcome of a previously submitted mission. |
| EventBridge `MissionCompleted` | Outbound | AWS EventBridge | Domain event published after every mission execution. |
