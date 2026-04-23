# Chapter 4: Solution Strategy

## 4.1 Core Strategic Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **Architecture style** | Serverless + Event-Driven | Scales to zero; no idle cost; async side-effects via EventBridge. |
| **Domain model** | DDD with a pure Python domain layer | Isolates business rules from infrastructure; maximises testability. |
| **Persistence** | DynamoDB single-table design | Serverless-native; no connection pool; pay-per-request. |
| **API** | AWS API Gateway + Lambda | Managed HTTPS termination; zero-maintenance scaling. |
| **Async events** | AWS EventBridge | Decouples mission execution from audit/notification consumers. |
| **IaC** | AWS SAM | Lightweight, Lambda-native; minimal boilerplate over CloudFormation. |

## 4.2 Domain-Driven Design Approach

A single **Bounded Context** covers the Mars Rover domain:

- **Entities:** `Rover`, `Plateau`
- **Value Objects:** `Position`, `Direction`, `Command`
- **Aggregate Root:** `Rover` — enforces all invariants (boundary, obstacle checks).
- **Domain Event:** `MissionCompleted` — raised after command sequence execution.

The domain layer has **zero AWS dependencies**. Infrastructure adapters (Lambda handlers, DynamoDB repository) live outside the domain and depend inward.

## 4.3 Layered Structure

```
┌─────────────────────────────┐
│  Infrastructure (AWS)       │  Lambda handlers, DynamoDB adapter, EventBridge publisher
├─────────────────────────────┤
│  Application                │  MissionService — orchestrates use cases
├─────────────────────────────┤
│  Domain (pure Python)       │  Rover, Plateau, Position, Direction, Command
└─────────────────────────────┘
```

Dependencies point inward only. The domain layer is never imported by infrastructure directly — only through the application layer.

## 4.4 Quality Goal Mapping

| Quality Goal | Strategy |
|-------------|----------|
| Correctness | Invariants enforced inside the `Rover` aggregate; covered by PyTest unit tests. |
| Testability | Domain layer has no I/O; fully testable without AWS. |
| Extensibility | New commands implement a `Command` protocol; no changes to existing code. |
| Observability | Every command outcome logged via structured JSON; `MissionCompleted` event carries full audit payload. |
| Scalability | Lambda + API Gateway scale to zero automatically. |
