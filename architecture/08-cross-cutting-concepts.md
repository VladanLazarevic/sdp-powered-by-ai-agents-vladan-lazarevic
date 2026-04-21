# Chapter 8: Cross-cutting Concepts

## 8.1 Authentication & Authorisation

| Concern | Decision |
|---------|----------|
| **API auth** | API Gateway API Key (`x-api-key` header). Simple and sufficient for the kata scope. |
| **Lambda permissions** | IAM execution roles with least-privilege policies (DynamoDB, EventBridge, Lambda invoke only). |
| **No user identity** | The system has no multi-tenant user model; all callers share one API key per environment. |

Future: replace API Key with Cognito JWT if multi-tenant access is required (tracked in Chapter 11).

---

## 8.2 Error Handling

### Domain errors (expected)
Handled inside the `Rover` aggregate — blocked moves are silently skipped and recorded. Never raise an exception for a blocked command.

### Application errors (invalid input)
`MissionService` raises typed exceptions (`InvalidPlateauError`, `InvalidCommandError`). The Lambda Handler catches these and maps them to `400 Bad Request`.

### Infrastructure errors (unexpected)
Unhandled exceptions propagate to the Lambda Handler, which returns `500 Internal Server Error`. AWS Lambda retries are disabled for synchronous API Gateway invocations.

### Error response shape
```json
{
  "error": "InvalidCommandError",
  "message": "Unknown command: X"
}
```

---

## 8.3 Logging & Observability

| Aspect | Approach |
|--------|----------|
| **Format** | Structured JSON logs via Python `logging` + `python-json-logger`. |
| **Destination** | CloudWatch Logs (automatic for Lambda). |
| **Correlation** | `mission_id` included in every log record after creation. |
| **Command audit** | Each command and its outcome (`executed` / `blocked`) logged at `INFO` level. |
| **Errors** | Exceptions logged at `ERROR` level with full stack trace. |

Minimum log record fields: `timestamp`, `level`, `mission_id`, `command`, `outcome`.

---

## 8.4 Configuration Management

All environment-specific values are injected as Lambda environment variables by SAM:

| Variable | Description |
|----------|-------------|
| `TABLE_NAME` | DynamoDB table name |
| `EVENT_BUS_NAME` | EventBridge bus name |
| `EVENT_PUBLISHER_FUNCTION` | ARN of the Event Publisher Lambda |
| `LOG_LEVEL` | `INFO` (prod) / `DEBUG` (dev) |

No secrets are stored in source code or SAM templates; sensitive values use AWS Systems Manager Parameter Store if needed.

---

## 8.5 Testing Strategy

| Layer | Tool | Scope |
|-------|------|-------|
| Domain | PyTest | Unit tests; no mocks needed (pure Python). |
| Application | PyTest + `unittest.mock` | Mock `MissionRepository`; test use-case logic. |
| Infrastructure | PyTest + `moto` | Mock DynamoDB and Lambda; test adapters. |
| API (E2E) | PyTest + `sam local` | Full stack locally against SAM local API. |

Domain tests must run with `pytest` in under 1 second with no AWS credentials.
