# NFR Discovery — EuroSA Bank Synthetic Microservice Estate

> **Document status:** Synthetic non-functional-requirements baseline for a proof of concept. Targets are proposed exercise values, not measured production SLOs or customer commitments.

## 1. Scope and evidence

This document defines candidate quality attributes for the sixteen-service Java/Spring Boot estate. It uses the NFR values in `discovery-pack.yaml`, the service topology in `landscape-manifest.yaml`, and the synthetic telemetry in [logs/](./logs/). No production workload, capacity baseline, deployment topology, or recovery evidence is present.

## 2. Proposed NFR baseline

| Attribute | Proposed target | Measurement boundary | Current state |
|---|---|---|---|
| Availability | 99.9% monthly for critical APIs | Eligible requests excluding approved maintenance | Not measured; no HA deployment |
| Health latency | p95 <= 200 ms | Liveness/readiness endpoints | Synthetic examples only |
| Internal API latency | p95 <= 500 ms | Inbound request through response | No real downstream calls |
| Error rate | <= 0.1% for successful operations | 5xx, timeout, and unhandled dependency failures | No runtime metrics |
| Recovery point | RPO <= 15 minutes | Restorable committed data after loss | No backup design |
| Recovery time | RTO <= 60 minutes | Incident declaration to validated recovery | No recovery drill |
| Durability | No acknowledged payment command lost | Durable acceptance before response | POST is currently a placeholder |
| Security | No unresolved critical/high release blockers | SAST, SCA, secrets, image, and DAST checks | Security middleware absent |
| Scalability | Stateless API horizontal scale | Throughput and tail latency under representative load | No deployment manifests |

## 3. Availability and reliability design

- Separate liveness, readiness, and dependency health. Liveness should indicate process health; readiness should control traffic admission; dependency health should expose degradation without recursively failing every probe.
- Deploy multiple instances for critical services, distribute instances across failure domains, and drain traffic before shutdown.
- Define dependency budgets so a slow downstream cannot consume all request threads or database connections.
- Use timeouts, bounded retries, circuit breakers, bulkheads, and graceful degradation for declared REST dependencies.
- Treat payment execution timeout as `UNKNOWN` or `PENDING`, not as an automatic failure.
- Protect ledger posting with a unique posting key and reconciliation.

## 4. Performance and capacity model

The repository does not define request rate, payload size, concurrency, database growth, burst profile, or peak business windows. Capacity planning must establish:

- normal and peak onboarding/payment requests per second;
- concurrency and retry amplification during dependency degradation;
- maximum payload and result-set sizes;
- database row growth, index cardinality, and retention volume;
- batch/reconciliation workload and notification fan-out;
- CPU, memory, connection-pool, and network saturation thresholds.

Performance tests must record dataset shape, warm-up, cache state, test hardware, dependency behavior, and percentile results. Average latency alone is insufficient; p95/p99 and error-budget consumption are required.

## 5. Observability requirements

Every service should emit structured logs, request metrics, dependency metrics, and distributed traces. Required dimensions are service, operation, status, outcome, correlation ID, trace ID, latency, retry count, circuit state, and safe error code. Sensitive values must be excluded or masked.

Minimum dashboards:

1. API rate, errors, p50/p95/p99 latency, and saturation by service.
2. Dependency timeout, retry, circuit-open, and downstream status trends.
3. Payment state counts, unknown-state age, ledger mismatch, and reconciliation backlog.
4. Database pool usage, query latency, connection errors, and migration status.
5. Notification backlog, delivery rate, retry count, and provider failures.
6. SLO/error-budget burn rate and active alerts.

## 6. Recovery and continuity

For each database, define backup frequency, point-in-time recovery, retention, encryption, restore authorization, cross-zone/region placement, and validation queries. Recovery tests must demonstrate the proposed RPO/RTO and verify payment/ledger reconciliation after restore. Application rollback must not be assumed to undo an already-applied data migration.

## 7. Acceptance criteria

| Area | Acceptance evidence |
|---|---|
| Availability | Multi-instance failure test and 30-day SLO report |
| Performance | Load test with p95/p99 results and capacity headroom |
| Resilience | Fault-injection results for timeout, reset, 5xx, throttling, and duplicate requests |
| Durability | Crash/restart test proving acknowledged commands remain recoverable |
| Recovery | Timed backup restore and reconciliation report |
| Observability | Trace/log/metric correlation using synthetic IDs |
| Scalability | Horizontal scaling test with saturation and rollback thresholds |
| Security quality | CI scan results and approved exception register |

## 8. Open decisions

- Define critical versus non-critical service tiers.
- Confirm business hours, maintenance windows, and customer-visible availability.
- Establish workload and growth assumptions.
- Choose deployment platform, scaling policy, and failure-domain strategy.
- Approve RPO/RTO by database and by business journey.
- Define SLO ownership and error-budget release policy.

