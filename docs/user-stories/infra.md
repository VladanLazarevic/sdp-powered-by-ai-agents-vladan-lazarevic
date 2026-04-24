# Infrastructure Domain — User Stories

---

## [INFRA-STORY-1] Deploy Full Stack via SAM

**Original Story**: AS A Developer I WANT all AWS resources defined in a SAM template with least-privilege IAM roles, API Key auth, and environment variable injection SO THAT the full stack deploys repeatably with no manual console changes and complies with the architecture security constraints.

---

### Backend Sub-story: INFRA-BE-1.1

**Title**: Enforce least-privilege IAM execution roles for MissionFunction and EventPublisherFunction
**Traceability**: Architecture Section 8.1 (IAM execution roles, least-privilege: DynamoDB + EventBridge + Lambda invoke only), ADR-005 (SAM IaC — no manual changes)

**Scenario**: INFRA-BE-1.1-S1

```
GIVEN the SAM template defines an IAM role for MissionFunction
WHEN the role policy is evaluated
THEN it grants only:
    dynamodb:PutItem and dynamodb:GetItem on the mars-rover-missions table ARN
    lambda:InvokeFunction on the EventPublisherFunction ARN
  AND no wildcard resource ("*") is present in any statement
```

**Scenario**: INFRA-BE-1.1-S2

```
GIVEN the SAM template defines an IAM role for EventPublisherFunction
WHEN the role policy is evaluated
THEN it grants only:
    events:PutEvents on the mars-rover-bus EventBridge bus ARN
  AND no other AWS service permissions are granted
```

---

### Infrastructure Sub-story: INFRA-INFRA-1.1

**Title**: Configure API Gateway API Key and Usage Plan in SAM template
**Traceability**: Architecture Section 8.1 (API Gateway API Key — x-api-key header), Section 7.1 (API Gateway REST — regional endpoint, /v1 stage), ADR-005 (SAM IaC)

**Scenario**: INFRA-INFRA-1.1-S1

```
GIVEN the SAM template defines an API Gateway REST API with ApiKeyRequired: true on all routes
  AND an ApiKey resource and UsagePlan are defined and associated with the /v1 stage
WHEN a POST /v1/missions request is sent without the x-api-key header
THEN API Gateway returns HTTP 403 before invoking the Lambda
```

**Scenario**: INFRA-INFRA-1.1-S2

```
GIVEN a valid x-api-key header is present on the request
WHEN POST /v1/missions or GET /v1/missions/{id} is called
THEN API Gateway proxies the request to MissionFunction normally
```

---

### Infrastructure Sub-story: INFRA-INFRA-1.2

**Title**: Inject all required environment variables into Lambda functions via SAM
**Traceability**: Architecture Section 8.4 (TABLE_NAME, EVENT_BUS_NAME, EVENT_PUBLISHER_FUNCTION, LOG_LEVEL), ADR-005 (no secrets in source code)

**Scenario**: INFRA-INFRA-1.2-S1

```
GIVEN the SAM template sets Environment.Variables for MissionFunction using !Ref and !GetAtt
WHEN sam deploy is executed
THEN the deployed Lambda has:
    TABLE_NAME resolved to the DynamoDB table name
    EVENT_BUS_NAME = "mars-rover-bus"
    EVENT_PUBLISHER_FUNCTION resolved to the EventPublisherFunction ARN
    LOG_LEVEL = "DEBUG" (dev) or "INFO" (prod)
  AND no value is hardcoded as a plain string literal for resource references
```

**Scenario**: INFRA-INFRA-1.2-S2

```
GIVEN the CloudFormation stack is updated (e.g. table name changes)
WHEN sam deploy runs
THEN TABLE_NAME and EVENT_PUBLISHER_FUNCTION are re-resolved automatically from stack outputs
  AND no manual env var update is required
```

---

### Frontend Sub-story: INFRA-FE-1.1

**Title**: Document x-api-key header requirement in the API contract
**Traceability**: Architecture Section 8.1 (API Key — x-api-key header), Section 3.3 (inbound HTTPS/JSON interfaces)

**Scenario**: INFRA-FE-1.1-S1

```
GIVEN the API contract for POST /v1/missions and GET /v1/missions/{id}
WHEN a Mission Controller sends a request without the x-api-key header
THEN the API returns HTTP 403 with no Lambda invocation
```

**Scenario**: INFRA-FE-1.1-S2

```
GIVEN a Mission Controller includes a valid x-api-key header
WHEN POST /v1/missions or GET /v1/missions/{id} is called
THEN the request proceeds and returns the expected 201 or 200 response
```
