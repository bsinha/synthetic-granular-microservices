# Data Discovery — EuroSA Bank Synthetic Microservice Estate

> **Document status:** Detailed data-discovery baseline for a synthetic proof of concept. Observed facts are derived from `landscape-manifest.yaml`, `discovery-pack.yaml`, generated service modules, and `technical-design.md`. Recommendations are design proposals and are not evidence of production banking controls, regulatory compliance, or real customer data.

## 1. Purpose and scope

This document describes the data landscape represented by the repository, including database topology, service-to-data relationships, candidate ownership, data lifecycle, quality controls, privacy considerations, and migration risks.

It covers:

- Seven named MySQL databases and their declared tables.
- Sixteen Spring Boot services and their configured database connections.
- Shared-database and cross-service ownership risks.
- The synthetic customer onboarding and domestic-payment journeys.
- The controls required before the model could be treated as an implementable data architecture.

It does not define a production schema, legal retention schedule, real banking policy, or an approved regulatory interpretation for the EU or ZA scenarios.

## 2. Evidence and confidence

| Evidence | What it establishes | Confidence |
|---|---|---|
| `landscape-manifest.yaml` | Service IDs, teams, databases, declared tables, dependencies, and architecture smell tags | Declared synthetic design |
| `discovery-pack.yaml` | Synthetic business journeys, data-discovery assumptions, candidate measures, and open questions | Synthetic discovery input |
| Service `application.yml` files | MySQL URLs, database names, local credentials fallback, and Hibernate configuration | Observed generated scaffold |
| `V1__init.sql` and JPA entities | First-table generation pattern and minimal persistence shape | Observed generated scaffold |
| Java controllers | Current request behavior and persistence gaps | Observed generated scaffold |
| `technical-design.md` | Consolidated architecture interpretation and limitations | Derived analysis |

The repository contains no real personal, account, payment, or ledger data. EU and ZA labels are scenario metadata, not proof of residency requirements or regulatory applicability.

## 3. Data landscape summary

The manifest declares seven MySQL databases and sixteen services. Three databases are shared by multiple services: `customer_db`, `account_db`, and `payment_db`. Four databases are associated with one service each: `ledger_db`, `risk_db`, `compliance_db`, and `notification_db`.

| Database | Configured service count | Declared tables | Data domain | Sharing assessment |
|---|---:|---|---|---|
| `customer_db` | 5 | `customers`, `customer_kyc`, `customer_addresses`, `customer_contacts`, `customer_preferences`, `customer_status` | Customer identity and profile | Shared database; ownership is ambiguous |
| `account_db` | 3 | `accounts`, `account_rules`, `overdraft_limits`, `account_lifecycle_events` | Account state, rules, limits, lifecycle | Shared database; rule/state coupling likely |
| `payment_db` | 4 | `payment_requests`, `payment_validations`, `payment_executions`, `payment_status` | Payment lifecycle | Shared database; distributed state coupling |
| `ledger_db` | 1 | `ledger_entries` | Financial posting record | Single configured owner |
| `risk_db` | 1 | `risk_scores` | Risk assessment output | Single configured owner |
| `compliance_db` | 1 | `compliance_checks`, `fica_records` | Compliance evidence and regional scenario data | Single configured owner |
| `notification_db` | 1 | `notifications` | Communication attempts and outcomes | Single configured owner |

The current implementation is not a complete data-backed application. Generated entities contain only a generic identifier and name, SQL represents only the first table for each service, and generated POST handlers do not persist requests.

Executable discovery schemas are provided in [sql/README.md](./sql/README.md). They expand the placeholder generated SQL into reviewable MySQL schemas for all seven declared databases. The scripts are illustrative and are not automatically wired into the generated services.

## 4. Service-to-data catalogue

| Service | Team | Database | Declared tables | Candidate responsibility |
|---|---|---|---|---|
| `customer-identity-service` | customer-squad | `customer_db` | `customers`, `customer_kyc` | Customer identity and KYC evidence |
| `customer-address-service` | customer-squad | `customer_db` | `customer_addresses` | Customer address data |
| `customer-contact-service` | customer-squad | `customer_db` | `customer_contacts` | Contact channels and verification state |
| `customer-preference-service` | customer-squad | `customer_db` | `customer_preferences` | Communication and servicing preferences |
| `customer-status-service` | customer-squad | `customer_db` | `customer_status` | Customer lifecycle status |
| `account-service` | account-squad | `account_db` | `accounts` | Account master and lifecycle-relevant state |
| `account-rules-service` | account-squad | `account_db` | `account_rules`, `overdraft_limits` | Account policy and limits |
| `account-lifecycle-service` | account-squad | `account_db` | `account_lifecycle_events` | Account state transitions and history |
| `payment-initiation-service` | payments-squad | `payment_db` | `payment_requests` | Immutable payment command intake |
| `payment-validation-service` | payments-squad | `payment_db` | `payment_validations` | Validation decisions and reasons |
| `payment-execution-service` | payments-squad | `payment_db` | `payment_executions` | Execution attempts and external references |
| `payment-status-service` | payments-squad | `payment_db` | `payment_status` | Customer-visible payment state |
| `ledger-service` | payments-squad | `ledger_db` | `ledger_entries` | Authoritative posting and reversal records |
| `risk-assessment-service` | risk-squad | `risk_db` | `risk_scores` | Risk assessment result and provenance |
| `compliance-service` | risk-squad | `compliance_db` | `compliance_checks`, `fica_records` | Compliance decisions and regional evidence |
| `notification-service` | platform-squad | `notification_db` | `notifications` | Notification intent, attempt, and delivery status |

These responsibilities are candidates derived from names and the synthetic journey. They must be confirmed by domain and control owners before schema ownership is assigned.

## 5. Candidate data domains and aggregates

### 5.1 Customer domain

The customer domain contains identity, KYC, address, contact, preference, and status information. The key design question is whether these are independent aggregates or projections of one customer aggregate. Splitting them into five services while retaining one database creates a risk that multiple services can mutate the same customer lifecycle without a single authoritative state transition.

Recommended rules:

- Make `customer_id` the stable reference across all customer-related records.
- Keep identity and KYC evidence owned by one service; expose verified attributes through a contract or controlled projection.
- Separate contact data from consent and preference decisions if they have different access, retention, and audit requirements.
- Model customer status as a state machine with valid transitions, actor, reason, timestamp, and correlation ID.
- Treat KYC evidence and review decisions as sensitive records with restricted access and explicit retention.

### 5.2 Account domain

`accounts`, `account_rules`, `overdraft_limits`, and `account_lifecycle_events` represent account master data, policy inputs, limits, and history. The repository does not define balance, reservation, available funds, account ownership, joint account behavior, or currency rules.

Recommended rules:

- Define the authoritative source for account status, available balance, reserved amount, and spending limits.
- Use monetary values with fixed precision and an explicit currency code; never use floating-point representation for financial amounts.
- Treat lifecycle events as append-only and derive current status through a controlled state transition model.
- Define precedence when product rules, customer limits, overdraft limits, and payment-specific limits disagree.
- Prevent payment validation from reading partially updated account state.

### 5.3 Payment domain

The payment domain is split across request, validation, execution, and status records. This split is useful for discovery but creates a distributed state machine. A payment must have one stable payment ID, one or more execution-attempt IDs, an idempotency key, and a traceable relationship to any ledger posting.

Recommended minimum concepts:

- `payment_id`: stable business identifier for the payment request.
- `idempotency_key`: caller-supplied or generated deduplication key with defined retention.
- `payment_state`: explicit state machine, including accepted, validating, rejected, ready, executing, pending/unknown, completed, failed, cancelled, and reversed as applicable.
- `execution_attempt_id`: unique attempt identifier; retries must create a controlled attempt record rather than overwrite history.
- `external_reference`: payment-rail or provider reference, when one exists.
- `posting_key`: unique key preventing duplicate ledger posting.
- `amount` and `currency`: fixed-scale monetary amount and ISO-style currency code.
- `failure_code` and `failure_reason`: safe, stable classification separated from internal diagnostic detail.
- `created_at`, `updated_at`, and state-transition timestamps.

The current repository does not implement these semantics; they are design requirements for a real payment workflow.

### 5.4 Ledger domain

`ledger_entries` is modeled as a separate database and service. It should be treated as an authoritative financial record rather than a mutable status projection. The design must define debit/credit direction, account references, amount precision, currency, posting date, effective date, reversals, corrections, uniqueness, and reconciliation relationships.

Ledger records should be append-only or change-controlled. Corrections should be represented by compensating entries or an approved adjustment process, not by deleting or silently changing historical postings.

### 5.5 Risk and compliance domains

`risk_scores`, `compliance_checks`, and `fica_records` are decision and evidence data. Each result should include the decision version, input/provenance reference, decision timestamp, expiry or review date, actor/system identity, and an auditable reason code. The FICA label is a synthetic ZA scenario marker; the required evidence, legal basis, retention, and review process must be supplied by qualified owners.

### 5.6 Notification domain

`notifications` should record intent separately from delivery attempts. A notification record should identify the business event, recipient reference, selected channel, template/version, consent decision, provider reference, attempt count, delivery state, and safe failure code. Notification failure must not mutate the underlying payment outcome.

## 6. Ownership and access model

### 6.1 Ownership principle

Each aggregate and table should have one accountable data owner and one technical steward. A service may read another service's data through a published interface or projection, but direct cross-service writes should be prohibited. Shared physical databases may be an interim migration state, but shared write access should not be treated as the target architecture.

| Data area | Candidate owner | Consumers | Access boundary to establish |
|---|---|---|---|
| Customer identity/KYC | customer-identity-service | Account, risk, compliance, status | Read only verified attributes outside owner |
| Address/contact/preferences | Dedicated customer services | Status, notification, operations | Purpose-limited fields and consent checks |
| Customer status | customer-status-service | Account, onboarding, operations | Only owner may transition status |
| Account/rules/limits | Account services | Payment validation, operations | No peer table writes |
| Payment lifecycle | Payment services | Operations, notification, reconciliation | Separate command, query, and audit permissions |
| Ledger entries | ledger-service | Reconciliation, reporting | Append/post/reverse roles separated |
| Compliance evidence | compliance-service | Compliance analysts, status | Restricted evidence access and audit |
| Notifications | notification-service | Operations, channel providers | No payment-state mutation permission |

### 6.2 Database principals

The generated configuration uses environment variables for database credentials but does not establish per-service database users or privileges. The target should use a distinct principal for each service, with separate read/write permissions and migration credentials. Administrative credentials must not be available to application processes.

## 7. Data lifecycle

| Lifecycle stage | Required behavior |
|---|---|
| Ingest | Validate schema, identity, authorization, size, format, currency, and allowed state transitions before persistence |
| Use | Limit fields to the business purpose; avoid copying full customer or compliance records between services |
| Share | Use versioned API/event contracts; record caller identity and correlation metadata |
| Change | Use optimistic concurrency and immutable state-transition history for material business changes |
| Archive | Define searchable archive format, ownership, encryption, retention, and restore procedure |
| Correct | Preserve original evidence and record correction actor, reason, and approval |
| Delete/mask | Apply approved deletion, anonymization, or legal-hold behavior; do not delete records required for financial or compliance controls |
| Export | Restrict bulk export, mask sensitive fields, log purpose and recipient, and apply expiry |
| Dispose | Verify backup copies, replicas, caches, logs, and downstream projections are handled consistently |

No retention period is provided by the repository. Retention and deletion decisions require business, privacy, security, finance, and regional compliance review.

## 8. Data quality and integrity controls

### 8.1 Mandatory controls

- Enforce non-null, length, format, range, uniqueness, and referential rules at the service boundary and database boundary where appropriate.
- Use UTC timestamps with a documented clock source and preserve event ordering metadata where ordering matters.
- Use fixed-precision decimal types for amounts and reject unsupported currencies or scale.
- Validate idempotency-key reuse: the same key with a different business payload must be a conflict.
- Add version checks to mutable records to prevent lost updates.
- Maintain immutable state-transition and audit records for customer status, compliance decisions, payment state, and ledger postings.
- Add reconciliation controls between payment requests, executions, status, ledger entries, and notifications.
- Monitor orphan records, duplicate records, stale pending records, failed migrations, and unexpected state transitions.

### 8.2 Payment reconciliation

The minimum reconciliation relationship is:

`payment_id → validation_result → execution_attempt(s) → ledger_posting → customer_status → notification_attempt(s)`

A scheduled or event-driven control should identify:

- an execution with no expected ledger result;
- a ledger posting with no valid payment reference;
- more than one posting for the same posting key;
- a terminal payment status without a corresponding execution outcome;
- a delivered notification for a payment state that was later invalidated;
- a payment remaining in pending/unknown beyond the approved operational threshold.

Exceptions should be assigned to an operations queue with evidence, severity, owner, due time, and a controlled resolution action.

## 9. Persistence and migration assessment

### 9.1 Discovery SQL artifacts

The supporting SQL artifacts are organized by database rather than by service because the manifest declares shared databases for customer, account, and payment capabilities. This makes shared ownership visible during review and provides a stable starting point for migration exercises.

The schemas intentionally include:

- stable UUID-style business identifiers;
- explicit lifecycle/status fields;
- fixed-precision monetary values and currency codes;
- idempotency and posting keys for payment and ledger reconciliation;
- timestamps, version fields, correlation IDs, and actor/provenance fields;
- indexes for customer, payment, account, compliance, ledger, and notification access paths.

The schemas intentionally omit cross-database foreign keys. These relationships cross service boundaries and require an explicit decision about API ownership, projections, events, and reconciliation.

Current scaffold observations:

- Hibernate `ddl-auto=update` is development-oriented and must not manage production schema evolution.
- SQL files use a Flyway-like path and name, but Flyway is not present in the generated POM, so automatic migration execution is not established.
- `createDatabaseIfNotExist=true`, `useSSL=false`, and root/root fallbacks are local-development settings and must not be promoted.
- Only the first table in each service's manifest entry is generated into the V1 SQL/entity pattern.
- Controllers return placeholder data and do not demonstrate repository persistence.

Recommended migration sequence:

1. Inventory real table definitions, indexes, constraints, volumes, growth, and data classifications.
2. Assign authoritative ownership and remove direct peer writes.
3. Introduce versioned migrations and an expand/migrate/contract rollout policy.
4. Backfill projections with checksums and record reconciliation results.
5. Enable read-only shadow comparison before cutover.
6. Cut over by aggregate, with rollback or forward-fix procedures.
7. Retire shared schema access only after consumers and reports have moved.

## 10. Recommended target data architecture

The preferred target is logical database ownership per bounded context or aggregate, even if a shared MySQL cluster remains the physical hosting platform. A pragmatic transition is:

1. Keep the existing shared databases temporarily.
2. Enforce table-level ownership and separate database principals.
3. Publish APIs/projections for cross-service reads.
4. Introduce an outbox or durable change feed for state propagation.
5. Move high-risk aggregates, especially payment execution and ledger, to independently controlled schemas/databases.
6. Reconcile old and new representations before decommissioning shared access.

This approach reduces coordination risk without assuming that every tiny service must immediately receive a physically separate database.

## 11. Open questions and acceptance criteria

| Question | Decision owner | Acceptance evidence |
|---|---|---|
| Which service owns each aggregate and table? | Domain/data owners | Approved ownership matrix |
| Are customer services separate aggregates or one customer capability? | Customer architecture | Context map and write-authority rules |
| What is the authoritative balance and funds-availability model? | Account/payments/finance | Account and payment invariants |
| What are valid payment states and terminal outcomes? | Payments/operations | State machine and contract tests |
| How are unknown execution outcomes reconciled? | Payments/operations | Runbook and reconciliation drill |
| Which data is personal, financial, or regulated evidence? | Privacy/security/compliance | Data classification register |
| What are retention, residency, legal-hold, and deletion rules? | Qualified regional owners | Approved policy and automated controls |
| Which tables require immutable history? | Finance/compliance/data owners | Audit and ledger design |
| What is the backup/restore and RPO/RTO design? | Platform/data operations | Restore test evidence |
| What data may be exposed in APIs, logs, traces, and exports? | Security/privacy | Field-level exposure matrix |

The data architecture is ready for implementation only when the ownership matrix, classification register, lifecycle policy, payment/ledger invariants, migration strategy, and recovery evidence are approved.

## 12. Traceability

| Statement | Source |
|---|---|
| Database and table inventory | `landscape-manifest.yaml`, `discovery-pack.yaml` |
| Service-to-database mapping | `landscape-manifest.yaml`, service `application.yml` |
| Shared-database risks | Manifest smell tags and derived architecture analysis |
| Synthetic customer and payment use cases | `discovery-pack.yaml` |
| Generated entity/SQL limitations | Service modules and generator output |
| Proposed controls and target architecture | This document; requires owner validation |

