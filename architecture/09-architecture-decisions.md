# Chapter 9: Architecture Decisions

## ADR-001: Serverless-First with AWS Lambda and API Gateway

**Status:** Accepted

**Context:** The system must scale to zero when idle and require no operational maintenance of compute infrastructure.

**Decision:** Use AWS API Gateway + Lambda as the sole compute layer. No EC2, ECS, or container-based runtimes.

**Rationale:** Lambda scales to zero automatically, costs nothing when idle, and requires no patching or capacity planning. API Gateway provides managed TLS, throttling, and API key auth out of the box.

**Consequences:** Cold-start latency on first invocation (~200–500 ms for Python). Acceptable for a mission-submission API with no real-time SLA.

---

## ADR-002: Pure Python Domain Layer (No AWS Dependencies)

**Status:** Accepted

**Context:** Domain logic must be unit-testable locally without AWS credentials or network access (quality goal: Testability).

**Decision:** The domain layer (`Rover`, `Plateau`, `Position`, `Direction`, `Command`) is pure Python with zero third-party or AWS SDK imports.

**Rationale:** Isolating the domain from infrastructure means all invariant logic can be tested with plain `pytest` in milliseconds. Infrastructure adapters depend on the domain, never the reverse.

**Consequences:** A strict import boundary must be enforced. Violations are caught by linting rules (e.g. `flake8` import-order checks).

---

## ADR-003: DynamoDB Single-Table Design

**Status:** Accepted

**Context:** Persistence must be serverless-native with no connection pool management and pay-per-request billing.

**Decision:** One DynamoDB table (`mars-rover-missions`) stores all entities. Partition key: `PK` (e.g. `MISSION#<id>`); sort key: `SK` (e.g. `METADATA`).

**Rationale:** Single-table design eliminates joins, scales independently per partition, and fits the on-demand billing model. The access patterns (create mission, get mission by ID) map cleanly to single-item reads and writes.

**Consequences:** Schema changes require careful key design upfront. Ad-hoc queries are harder than with a relational DB — acceptable given the simple, known access patterns.

---

## ADR-004: EventBridge for Asynchronous Domain Events

**Status:** Accepted

**Context:** Side-effects (audit log, future notifications) must not block the HTTP response or couple consumers to the mission execution flow.

**Decision:** After mission execution, the Mission Lambda asynchronously invokes an Event Publisher Lambda, which calls `EventBridge.PutEvents` with a `MissionCompleted` event on a custom bus.

**Rationale:** EventBridge decouples producers from consumers. New consumers (e.g. an audit Lambda) can subscribe without changing the Mission Lambda. The async invoke keeps HTTP latency unaffected by event publishing.

**Consequences:** Event delivery is at-least-once. Consumers must be idempotent. The `mission_id` serves as the idempotency key.

---

## ADR-005: AWS SAM for Infrastructure as Code

**Status:** Accepted

**Context:** All AWS resources must be defined as code; no manual console changes (constraint TC-4).

**Decision:** Use AWS SAM (`template.yaml`) to define all Lambda functions, API Gateway, DynamoDB table, and EventBridge bus.

**Rationale:** SAM is Lambda-native, has minimal boilerplate over CloudFormation, and provides `sam local` for local API testing without deploying to AWS.

**Consequences:** SAM is a thin wrapper; complex resource configurations may require raw CloudFormation snippets inside the SAM template.
