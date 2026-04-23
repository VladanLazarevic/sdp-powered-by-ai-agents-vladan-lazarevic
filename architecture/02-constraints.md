# Chapter 2: Architecture Constraints

## 2.1 Technical Constraints

| ID | Constraint | Rationale |
|----|-----------|-----------|
| TC-1 | **Runtime: Python** | Domain logic and Lambda handlers are written in Python. |
| TC-2 | **Cloud: AWS only** | Deployment targets AWS (Lambda, API Gateway, DynamoDB, EventBridge). |
| TC-3 | **Serverless-first** | No always-on compute (no EC2, no ECS services). Scales to zero. |
| TC-4 | **Infrastructure as Code** | All AWS resources are defined with AWS SAM or CDK; no manual console changes. |
| TC-5 | **Single-table DynamoDB** | One DynamoDB table for all persistent state; no relational database. |
| TC-6 | **Diagrams as Code** | All architecture diagrams are PlantUML (`.puml`); no binary diagram files. |
| TC-7 | **Event-Driven** | Asynchronous side-effects (e.g. audit log) are published via EventBridge, not direct calls. |

## 2.2 Organisational Constraints

| ID | Constraint | Rationale |
|----|-----------|-----------|
| OC-1 | **Testing: PyTest** | All domain logic must have unit tests runnable with `pytest` locally. |
| OC-2 | **No external dependencies in domain layer** | The domain (pure Python) must not import AWS SDKs or HTTP libraries. |
| OC-3 | **Open-source licence** | All third-party libraries must be permissively licensed (MIT, Apache-2.0). |

## 2.3 Conventions

| ID | Convention | Rationale |
|----|-----------|-----------|
| CV-1 | **C4 model** for architecture diagrams | Consistent, tool-agnostic notation across all levels. |
| CV-2 | **arc42** document structure | Standardised template; chapters are reviewed and approved incrementally. |
| CV-3 | **ADR** for every significant decision | Decisions are recorded with status, context, rationale, and consequences. |
| CV-4 | **Semantic versioning** for the API | Breaking changes increment the major version; the URL carries the version (`/v1/`). |
