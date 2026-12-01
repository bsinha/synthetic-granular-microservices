# SRE and Operations — EuroSA Bank Synthetic Services

> Generated operational baseline for a synthetic POC. Targets below are assumptions for exercises; they are not measured SLOs or implemented guarantees.

## Service level objectives (proposed)

- Availability: 99.9%.
- Health endpoint p95: 200 ms.
- Internal API p95: 500 ms.
- Recovery point objective: 15 minutes; recovery time objective: 60 minutes.

## Reliability practices to implement

- timeouts on downstream calls
- bounded retries for safe operations
- circuit breakers
- graceful degradation

## Observability

- structured_logs
- request_correlation_id
- service_metrics
- distributed_traces

## Deployment and local operation

- Deployment unit: One Spring Boot service per module.
- Local run: `cd granular-services/<service-id> && mvn spring-boot:run` (substitute a service ID).
- Local dependencies: MySQL.
- Health check: `/api/health`.
- Configuration: Environment-based DB_USERNAME and DB_PASSWORD; downstream URLs in application.yml.
- Release automation: No CI/CD or deployment configuration is included in this repository snapshot.

## Ownership

- `customer-identity-service`: customer-squad
- `customer-address-service`: customer-squad
- `customer-contact-service`: customer-squad
- `customer-preference-service`: customer-squad
- `customer-status-service`: customer-squad
- `account-service`: account-squad
- `account-rules-service`: account-squad
- `account-lifecycle-service`: account-squad
- `payment-initiation-service`: payments-squad
- `payment-validation-service`: payments-squad
- `payment-execution-service`: payments-squad
- `payment-status-service`: payments-squad
- `ledger-service`: payments-squad
- `risk-assessment-service`: risk-squad
- `compliance-service`: risk-squad
- `notification-service`: platform-squad

## Runbooks to create

- service_startup_and_shutdown
- database_migration_and_restore
- dependency_outage
- payment_failure_reconciliation
- credential_rotation
- incident_escalation

## Security and operational readiness

Controls to assess: authentication_enforcement, authorization_checks, input_validation, audit_events, dependency_vulnerability_management, database_credentials, encryption_at_rest, retention_and_deletion. Identity assumptions: human access via OIDC; service access via OAuth2_client_credentials. These are discovery prompts, not assertions that the generated services enforce these controls.

## Risks and gaps

- No production telemetry, incident history, deployment pipeline, or verified SLO evidence is included.
- Synchronous dependency chains can propagate latency and failures; establish timeouts, bounded retries, and circuit breakers before relying on downstream calls.
- Confirm database backup/restore, alert thresholds, escalation paths, and regional data handling before any production use.
