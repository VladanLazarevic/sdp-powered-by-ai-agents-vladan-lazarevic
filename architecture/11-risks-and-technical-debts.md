# Chapter 11: Risks and Technical Debts

## 11.1 Risks

| ID | Risk | Probability | Impact | Mitigation |
|----|------|-------------|--------|------------|
| R-01 | **Lambda cold start latency** degrades user experience on first request after idle period. | Medium | Low | Acceptable for kata scope. Mitigate in production with provisioned concurrency if SLA requires < 200 ms. |
| R-02 | **DynamoDB hot partition** if many missions share the same partition key prefix. | Low | Medium | Use `MISSION#<uuid>` as PK — UUIDs distribute writes evenly across partitions. |
| R-03 | **EventBridge delivery failure** causes `MissionCompleted` event to be lost. | Low | Low | Event is audit-only; mission result is already persisted in DynamoDB. Add a DLQ on the Event Publisher Lambda for visibility. |
| R-04 | **Single AWS region** — a regional outage takes down the entire system. | Low | High | Acceptable for kata. Multi-region failover is a future concern (see TD-03). |
| R-05 | **API Key as sole auth mechanism** — leaked key grants full API access. | Medium | Medium | Rotate keys via AWS Secrets Manager. Upgrade to Cognito JWT for production (see TD-01). |

## 11.2 Technical Debts

| ID | Debt | Impact | Remediation |
|----|------|--------|-------------|
| TD-01 | **API Key auth** is too coarse for multi-tenant use. | Medium | Replace with Amazon Cognito User Pools + JWT authoriser on API Gateway. |
| TD-02 | **No dead-letter queue** on the Event Publisher Lambda. | Low | Add an SQS DLQ and CloudWatch alarm for failed async invocations. |
| TD-03 | **Single-region deployment** with no disaster recovery plan. | High (prod) | Define RTO/RPO targets; implement DynamoDB global tables + multi-region Lambda if required. |
| TD-04 | **No API versioning strategy beyond `/v1/`**. | Low | Define a deprecation policy before introducing `/v2/`. |
| TD-05 | **`sam local` only for E2E tests** — no CI pipeline defined. | Medium | Add a GitHub Actions workflow: `pytest` on push, `sam deploy` to `dev` on merge to main. |
