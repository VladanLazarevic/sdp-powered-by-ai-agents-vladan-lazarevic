# Chapter 7: Deployment View

## 7.1 Deployment Diagram

> Source: `architecture/diagrams/c4-deployment.puml`

![Deployment Diagram](diagrams/c4-deployment.svg)

```plantuml
@startuml c4-deployment
!include <C4/C4_Deployment>
LAYOUT_WITH_LEGEND()

Deployment_Node(internet, "Internet", "Public network") {
    Person(controller, "Mission Controller", "HTTP client")
}

Deployment_Node(aws, "AWS Cloud", "us-east-1") {

    Deployment_Node(edge, "Edge / API layer") {
        DeploymentNode(apigw, "API Gateway", "AWS API Gateway (REST)") {
            Container(api, "Mars Rover API", "REST", "Routes /v1/missions")
        }
    }

    Deployment_Node(compute, "Serverless Compute") {
        DeploymentNode(lambda1, "Mission Lambda", "AWS Lambda (Python 3.12)") {
            Container(missionFn, "mission_handler", "Python", "Create / retrieve missions")
        }
        DeploymentNode(lambda2, "Event Publisher Lambda", "AWS Lambda (Python 3.12)") {
            Container(publishFn, "event_publisher", "Python", "Publish MissionCompleted")
        }
    }

    Deployment_Node(storage, "Storage") {
        DeploymentNode(dynamoNode, "Missions Table", "AWS DynamoDB (on-demand)") {
            ContainerDb(table, "mars-rover-missions", "DynamoDB", "Single-table design")
        }
    }

    Deployment_Node(eventing, "Eventing") {
        DeploymentNode(ebNode, "Mars Rover Event Bus", "AWS EventBridge") {
            Container(bus, "mars-rover-bus", "EventBridge", "Receives MissionCompleted events")
        }
    }
}

Rel(controller, api, "HTTPS/JSON", "POST /v1/missions, GET /v1/missions/{id}")
Rel(api, missionFn, "Proxy invoke", "AWS Lambda integration")
Rel(missionFn, table, "PutItem / GetItem", "AWS SDK")
Rel(missionFn, publishFn, "Async invoke", "Lambda invoke")
Rel(publishFn, bus, "PutEvents", "AWS SDK")

@enduml
```

## 7.2 Infrastructure Inventory

| Resource | AWS Service | Configuration |
|----------|------------|---------------|
| Mars Rover API | API Gateway (REST) | Regional endpoint; `/v1` stage |
| Mission Lambda | AWS Lambda | Python 3.12; 256 MB memory; 30 s timeout |
| Event Publisher Lambda | AWS Lambda | Python 3.12; 128 MB memory; 10 s timeout |
| Missions Table | DynamoDB | On-demand (pay-per-request); single-table |
| Mars Rover Event Bus | EventBridge | Custom event bus; `mars-rover-bus` |

## 7.3 Deployment Pipeline

```
Developer workstation
  └─ sam build
  └─ sam deploy --guided          # first deploy
  └─ sam deploy                   # subsequent deploys
        │
        ▼
  CloudFormation stack: mars-rover-{env}
        ├── API Gateway
        ├── Mission Lambda
        ├── Event Publisher Lambda
        ├── DynamoDB Table
        └── EventBridge Bus
```

- **Environments:** `dev`, `prod` — each is an independent CloudFormation stack.
- **Secrets / config:** environment variables injected by SAM; no secrets in source code.
- **Region:** `us-east-1` (single-region; multi-region is a future concern — see Chapter 11).
