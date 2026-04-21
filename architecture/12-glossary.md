# Chapter 12: Glossary

| Term | Definition |
|------|------------|
| **Aggregate** | A DDD cluster of domain objects treated as a single unit. `Rover` is the aggregate root; it enforces all invariants. |
| **Aggregate Root** | The single entry point to an aggregate. All state changes to `Rover` and `Plateau` go through the `Rover` aggregate root. |
| **Blocked Command** | A command (`M`) that would move the rover outside the plateau boundary or onto an obstacle. The command is skipped; the rover stays in place. |
| **Bounded Context** | A DDD boundary within which a domain model is defined and consistent. The entire Mars Rover system is one bounded context. |
| **C4 Model** | A hierarchical notation for software architecture diagrams: Context → Container → Component → Code. |
| **Command** | A single instruction sent to the rover: `L` (turn left), `R` (turn right), or `M` (move forward). |
| **DLQ** | Dead-Letter Queue. An SQS queue that receives messages from a Lambda function that failed all retry attempts. |
| **Domain Event** | A record that something significant happened in the domain. `MissionCompleted` is the only domain event in this system. |
| **EDA** | Event-Driven Architecture. Asynchronous communication via events rather than direct calls. |
| **EventBridge** | AWS managed event bus. Receives `MissionCompleted` events and routes them to subscribers. |
| **IaC** | Infrastructure as Code. All AWS resources are defined in `template.yaml` (AWS SAM); no manual changes. |
| **Lambda** | AWS serverless compute. Executes code in response to an event (API Gateway request or async invoke) with no server management. |
| **Mission** | One execution unit: a plateau definition, a starting position and direction, and a sequence of commands. Persisted as a single DynamoDB item. |
| **Obstacle** | A cell on the plateau that the rover cannot enter. Defined in the plateau map at mission creation time. |
| **Plateau** | The rectangular grid on which the rover operates, defined by width and height. May contain obstacles. |
| **Position** | A value object representing the rover's location as `(x, y)` coordinates on the plateau. |
| **Rover** | The domain aggregate. Holds current `Position` and `Direction`; processes commands; enforces boundary and obstacle rules. |
| **SAM** | AWS Serverless Application Model. An IaC framework and CLI for defining and deploying Lambda-based applications. |
| **Single-Table Design** | A DynamoDB pattern where all entity types share one table, distinguished by key prefixes (e.g. `MISSION#<id>`). |
| **Value Object** | A DDD object defined entirely by its attributes, with no identity. `Position`, `Direction`, and `Command` are value objects. |
