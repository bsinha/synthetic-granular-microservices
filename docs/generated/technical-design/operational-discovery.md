# Operational Discovery — EuroSA Bank Synthetic Microservice Estate

> **Document status:** Synthetic operational baseline for a proof of concept. The repository currently provides local Spring Boot modules and MySQL configuration; it does not provide production deployment, CI/CD, on-call, backup, or incident-management implementation.

## 1. Operational scope

Operations must support sixteen independently named services, seven MySQL databases, synchronous dependency chains, payment/ledger consistency, customer onboarding, compliance review, notification delivery, and the telemetry model represented by [logs/](./logs/).

## 2. Ownership model

| Capability | Candidate owner | Operational accountability |
|---|---|---|
| Customer services | customer-squad | Profile, address, contact, preference, and status health |
| Account services | account-squad | Account rules, limits, lifecycle, and dependency behavior |
| Payment services | payments-squad | Initiation, validation, execution, status, and customer impact |
| Ledger | payments-squad plus finance control owner | Posting integrity, reversals, and reconciliation |
| Risk/compliance | risk-squad | Decision backlog, evidence, regional review, and access |
| Notifications | platform-squad | Delivery, provider dependency, consent, and retries |
| Platform | platform-squad | Runtime, secrets, telemetry, networking, certificates, and backups |

Every service needs a primary owner, secondary owner, escalation path, support hours, dependency catalogue, SLO, dashboard, alert policy, and runbook links. Team names in the manifest are synthetic ownership labels only.

## 3. Deployment and release operation

The target release flow should:

1. Build each service reproducibly from a reviewed commit.
2. Run unit, integration, contract, security, and migration tests.
3. Generate an SBOM and scan dependencies, secrets, and images.
4. Publish immutable versioned artifacts.
5. Apply environment configuration from an approved secret/configuration source.
6. Deploy with readiness checks, connection draining, and progressive rollout.
7. Monitor SLOs, errors, dependency health, payment state, and database migrations.
8. Roll back application artifacts or perform an approved forward fix.

Database changes must use versioned migrations and expand/migrate/contract sequencing. Do not rely on `ddl-auto=update` outside isolated development.

## 4. Environment model

| Environment | Purpose | Data | Required controls |
|---|---|---|---|
| Local | Developer scaffolding | Fabricated only | Local credentials isolated; no shared secrets |
| Test | Automated contract/integration testing | Generated synthetic data | Disposable databases, deterministic fixtures |
| Staging | Production-like validation | Synthetic or approved masked data | Production-like identity, TLS, telemetry, restore test |
| Production target | Not present in repository | Governed data only | HA, secrets, backups, on-call, security and change controls |

Environment-specific database URLs, credentials, downstream endpoints, certificates, and feature flags must be externalized. Localhost configuration must not be promoted.

## 5. Health and observability operation

Expose separate liveness, readiness, and dependency-health indicators. The operational dashboard should track:

- request rate, error rate, p50/p95/p99 latency, and saturation;
- dependency timeouts, retries, circuit state, and downstream errors;
- database pool utilization, connection failures, migration status, and backup age;
- payment pending/unknown age, execution failures, ledger mismatch, and reconciliation backlog;
- compliance review backlog and notification delivery rate;
- certificate/secret expiry, failed authentication, and privileged access;
- log ingestion lag, trace export failures, and alert health.

Alerts must be actionable and include severity, owner, suppression behavior, dashboard, and runbook. Avoid alerts that fire only on raw infrastructure noise without customer or service impact.

## 6. Incident response

### Standard response

1. Detect and acknowledge the alert.
2. Establish scope using correlation IDs, traces, logs, recent changes, and dependency state.
3. Contain unsafe work: pause payment commands, open a circuit, drain a service, or isolate egress when necessary.
4. Recover using the approved runbook; never replay an unknown payment blindly.
5. Validate customer-facing status, ledger integrity, notification behavior, and audit records.
6. Communicate impact, expected updates, and business escalation.
7. Close with timeline, root cause, contributing factors, control gaps, and corrective actions.

### Priority examples

| Priority | Example | Initial response |
|---|---|---|
| P1 | Duplicate/unknown payment growth, ledger mismatch, broad authentication failure | Immediate payments/platform/security engagement |
| P2 | Critical dependency outage, sustained SLO burn, database failover | Service owner and platform response |
| P3 | Single-service degradation with workaround | Owning team during support window |
| P4 | Non-customer-impacting warning or maintenance issue | Queue for normal remediation |

## 7. Required runbooks

| Runbook | Required steps |
|---|---|
| Startup/shutdown | Dependency order, readiness verification, graceful drain, rollback |
| Dependency outage | Circuit behavior, safe degradation, retry limits, customer impact, escalation |
| Payment unknown outcome | Inquiry, idempotency check, external confirmation, ledger reconciliation, customer update |
| Ledger mismatch | Preserve evidence, prevent duplicate posting, dual review, correction/reversal, sign-off |
| Database migration | Backup/checks, expand/migrate/contract, compatibility, failure recovery |
| Backup restore | Authorization, restore point, integrity checks, RPO/RTO measurement, cutback |
| Credential rotation | New secret, overlap, rollout, validation, revocation, audit |
| Certificate expiry | Inventory, renewal, rollout, validation, emergency replacement |
| Notification provider outage | Queue, retry/backoff, fallback channel, consent, delivery reconciliation |
| Security incident | Containment, token/secret revocation, evidence preservation, notification, recovery |

## 8. Backup, restore, and disaster recovery

For each database, document backup frequency, retention, encryption, immutability, restore authorization, placement, and ownership. The proposed baseline is RPO <= 15 minutes and RTO <= 60 minutes, subject to business approval. A restore drill must validate customer/account/payment data and explicitly reconcile payment and ledger state after recovery.

## 9. Change and configuration management

- Review changes to service contracts, database schemas, security policy, retry values, payment state machines, and operational alerts.
- Use feature flags for behavior that needs controlled rollout; record flag owner and expiry.
- Maintain configuration inventory, environment overrides, secret references, certificate expiry, and dependency versions.
- Use backward-compatible API and schema changes during rolling deployments.
- Record emergency changes and perform retrospective review.

## 10. Operational acceptance criteria

| Area | Acceptance evidence |
|---|---|
| Ownership | Service catalogue, on-call map, escalation contacts |
| Deployment | Repeatable pipeline, immutable artifact, rollout and rollback evidence |
| Health | Liveness/readiness/dependency probes and failure tests |
| Observability | Correlated logs, traces, metrics, dashboards, and alert tests |
| Incident response | Tested P1/P2 scenarios and post-incident records |
| Payment operations | Unknown outcome and ledger reconciliation drill |
| Data protection | Backup, restore, retention, and access evidence |
| Recovery | Timed RPO/RTO exercise |
| Change control | Migration, contract, config, and emergency-change records |

## 11. Open decisions

- Choose hosting/orchestration platform, failure domains, and traffic entry.
- Define on-call hours, escalation paths, and service tiers.
- Approve SLOs, alert thresholds, maintenance windows, and error-budget policy.
- Select backup/restore technology and recovery ownership.
- Define deployment strategy, migration tool, rollback/forward-fix policy, and release cadence.
- Approve operational data access, audit, retention, and incident communication.

