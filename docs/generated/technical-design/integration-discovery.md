# Integration Discovery — EuroSA Bank Synthetic Microservice Estate

> **Document status:** Detailed integration-discovery baseline for a synthetic proof of concept. Repository observations are separated from recommendations. The document does not claim that the generated services currently invoke one another or that any external banking, payment, clearing, fraud, or notification provider exists.

## 1. Purpose and scope

This document describes how the sixteen generated services are expected to communicate, the integration contracts that must be defined, and the reliability, security, and operational controls required before the declared topology can support executable journeys.

It covers:

- Declared service-to-service dependencies from `landscape-manifest.yaml`.
- Current HTTP/JSON and local downstream configuration.
- Customer onboarding and domestic-payment interaction flows.
- Contract, timeout, retry, idempotency, error, and versioning requirements.
- Recommendations for durable asynchronous integration where synchronous chains create risk.
- Integration security, observability, testing, and operational ownership.

## 2. Evidence and current implementation state

| Evidence | Observed fact | Implication |
|---|---|---|
| `landscape-manifest.yaml` | Dependencies are declared with `depends_on` service IDs | The graph is an architectural declaration, not proof of runtime calls |
| `application.yml` | Localhost downstream URLs exist for declared dependencies | Configuration is present, but environment discovery and resilience are not implemented |
| `openapi.yaml` | Each module exposes a generated `/api` contract with health, collection, and create placeholders | Schemas, auth, pagination, error contracts, and idempotency are missing |
| Java controllers | Controllers return placeholder maps/lists and do not call downstream services | End-to-end onboarding and payment flows are conceptual |
| POM files | Web and JPA dependencies are present; no messaging client is declared | No broker or durable event transport is currently implemented |
| Discovery pack | Integration style is synchronous REST over HTTP/JSON | This is a synthetic design assumption, not a measured production choice |

The current implementation therefore supports architecture discovery only. It should not be represented as an operationally integrated banking platform.

## 3. Declared integration topology

### 3.1 Dependency catalogue

| Calling service | Called service(s) | Local base URL(s) | Declared purpose |
|---|---|---|---|
| `customer-address-service` | `customer-identity-service` | `http://localhost:8101` | Associate address with customer identity |
| `customer-contact-service` | `customer-identity-service` | `http://localhost:8101` | Associate contact details with customer identity |
| `customer-preference-service` | `customer-identity-service` | `http://localhost:8101` | Associate preferences with customer identity |
| `customer-status-service` | `customer-identity-service`, `customer-address-service` | `http://localhost:8101`, `http://localhost:8102` | Derive or record customer status |
| `account-service` | `customer-identity-service` | `http://localhost:8101` | Resolve customer context for account creation or servicing |
| `account-rules-service` | `account-service` | `http://localhost:8106` | Obtain account context for rule evaluation |
| `account-lifecycle-service` | `account-service`, `account-rules-service` | `http://localhost:8106`, `http://localhost:8107` | Apply lifecycle policy and record transitions |
| `payment-initiation-service` | `account-service` | `http://localhost:8106` | Resolve account eligibility/context |
| `payment-validation-service` | `payment-initiation-service`, `account-rules-service` | `http://localhost:8109`, `http://localhost:8107` | Validate payment request and account rules |
| `payment-execution-service` | `payment-validation-service`, `ledger-service` | `http://localhost:8110`, `http://localhost:8113` | Execute accepted payment and coordinate ledger posting |
| `payment-status-service` | `payment-execution-service` | `http://localhost:8111` | Project execution state into customer-visible status |
| `risk-assessment-service` | `customer-identity-service` | `http://localhost:8101` | Obtain customer context for risk assessment |
| `compliance-service` | `customer-identity-service`, `payment-initiation-service` | `http://localhost:8101`, `http://localhost:8109` | Evaluate customer/payment compliance context |
| `notification-service` | `payment-status-service`, `customer-contact-service` | `http://localhost:8112`, `http://localhost:8103` | Obtain status/contact context for notification |

`customer-identity-service` and `ledger-service` have no declared downstream dependency. No external system, gateway, message broker, payment rail, identity provider, fraud provider, or notification provider is declared.

### 3.2 Dependency graph characteristics

- Customer, account, and payment services form synchronous chains across multiple modules.
- The payment path contains a distributed transaction smell because execution and ledger state are separated.
- The customer status path depends on identity and address services while using shared customer data.
- Notification is downstream of payment status and customer contact, so notification failure should not invalidate payment state.
- The graph has no declared timeout, retry, circuit-breaker, bulkhead, or fallback policy.

## 4. Integration principles

1. A service owns its business state and exposes capabilities through a versioned contract.
2. Cross-service callers use stable IDs and published schemas, never shared table assumptions.
3. Every request has a correlation ID and a bounded deadline.
4. Commands are idempotent when retries can occur; queries are safe and bounded.
5. Payment execution never treats a timeout as proof of failure.
6. A notification is a side effect of a business event, not part of the financial transaction.
7. Contract compatibility is tested before deployment.
8. Retries are bounded, jittered, observable, and limited to operations with safe semantics.
9. Sensitive data is minimized in payloads, logs, traces, and error messages.
10. Durable hand-off is required when a business outcome must survive process or network failure.

## 5. Contract model

### 5.1 Common request metadata

All internal requests should support the following headers or equivalent transport metadata:

| Field | Purpose | Requirement |
|---|---|---|
| `X-Correlation-ID` | Trace one business interaction across services | Generate if absent; preserve unchanged downstream |
| `X-Causation-ID` | Link a request to the event or request that caused it | Set for commands and asynchronous deliveries |
| `X-Request-Deadline` | Prevent work continuing beyond the caller's budget | Reject or degrade when deadline is expired |
| `X-Idempotency-Key` | Deduplicate retriable commands | Required for payment initiation and replayable commands |
| `X-Contract-Version` | Communicate selected contract version where needed | Prefer URL or media-type versioning for public APIs |
| `Authorization` | Authenticate caller/service | Validate issuer, audience, scope, and expiry |

### 5.2 Response envelope

Successful responses should identify the resource, version, and correlation ID. Errors should use a stable shape such as:

```json
{
  "code": "PAYMENT_VALIDATION_FAILED",
  "message": "The payment could not be accepted.",
  "retryable": false,
  "correlationId": "<correlation-id>",
  "details": [
    {"field": "currency", "reason": "UNSUPPORTED"}
  ]
}
```

Messages must be safe for the caller. Internal stack traces, SQL errors, tokens, credentials, and sensitive customer data must not be returned.

### 5.3 Contract requirements by interaction type

| Interaction | Contract characteristics |
|---|---|
| Query | Read-only, bounded page size, stable ordering, explicit not-found behavior |
| Command | Validated input, authorization, idempotency, accepted/processed distinction |
| State transition | Allowed from/to states, actor, reason, timestamp, version check |
| Event | Immutable event ID, event type/version, occurred time, aggregate ID, payload schema, correlation/causation IDs |
| Callback/webhook | Authenticated sender, signature or token validation, replay protection, acknowledgement semantics |

## 6. Journey integration flows

### 6.1 Customer onboarding

The repository's onboarding journey is conceptual and includes identity, address, contact, compliance, and status. A synchronous implementation may be acceptable for short validations, but compliance review should be able to remain pending without holding an HTTP request open.

```mermaid
sequenceDiagram
    participant Channel as Customer/Operations Channel
    participant Identity as customer-identity-service
    participant Address as customer-address-service
    participant Contact as customer-contact-service
    participant Compliance as compliance-service
    participant Status as customer-status-service

    Channel->>Identity: Create customer + idempotency key
    Identity-->>Channel: Customer accepted / customer_id
    Channel->>Address: Add address(customer_id)
    Address->>Identity: Verify customer reference
    Identity-->>Address: Customer exists
    Address-->>Channel: Address recorded
    Channel->>Contact: Add contact(customer_id)
    Contact->>Identity: Verify customer reference
    Identity-->>Contact: Customer exists
    Contact-->>Channel: Contact recorded
    Channel->>Compliance: Start compliance check(customer_id, region)
    Compliance-->>Channel: PENDING / PASS / REVIEW / FAIL
    Channel->>Status: Record customer lifecycle status
    Status-->>Channel: Status version and effective time
```

Required onboarding decisions:

- Whether the channel calls each service directly or an onboarding orchestration capability.
- Whether partial onboarding data is visible and amendable.
- Which steps are compensatable and which remain as durable evidence.
- Whether compliance is synchronous, asynchronous, or manual-review driven.
- Which service can transition customer status and how rework is represented.

### 6.2 Domestic payment

The payment journey is the highest-risk integration path. It crosses initiation, validation, account rules, execution, ledger, status, and notification responsibilities.

```mermaid
sequenceDiagram
    participant Channel as Customer Channel
    participant Init as payment-initiation-service
    participant Validate as payment-validation-service
    participant Rules as account-rules-service
    participant Execute as payment-execution-service
    participant Ledger as ledger-service
    participant Status as payment-status-service
    participant Notify as notification-service

    Channel->>Init: Create payment(idempotency key)
    Init->>Init: Persist accepted command
    Init-->>Channel: Accepted(payment_id)
    Init->>Validate: Validate(payment_id)
    Validate->>Rules: Evaluate account rules
    Rules-->>Validate: Rules decision
    Validate-->>Init: PASS / REJECT
    Init->>Execute: Execute validated payment
    Execute->>Execute: Persist execution attempt
    Execute->>Ledger: Post using unique posting key
    Ledger-->>Execute: Posted / rejected
    Execute-->>Status: Execution result or UNKNOWN
    Status-->>Channel: Customer-visible state
    Status->>Notify: Payment status event
    Notify-->>Status: Delivery recorded independently
```

The recommended design separates command acceptance from processing. If execution or ledger posting times out, the payment moves to `PENDING` or `UNKNOWN`; it must not be blindly replayed. Reconciliation or an external inquiry must determine the outcome.

## 7. Synchronous versus asynchronous integration

### 7.1 Appropriate synchronous use

Synchronous REST is suitable for short, read-oriented operations where the caller needs an immediate decision, such as retrieving verified customer attributes or evaluating a bounded rule set. It is less suitable for external payment execution, compliance review, notification delivery, and any operation whose completion may outlive the request deadline.

### 7.2 Recommended durable events

Introduce a durable event or outbox pattern for:

- payment accepted, validated, rejected, executing, completed, failed, and unknown transitions;
- ledger posted, reversed, or reconciliation-exception events;
- customer status changes;
- compliance review requested and completed;
- notification requested and delivery outcome.

Every event should include an event ID, event type and version, aggregate ID, occurred timestamp, correlation ID, causation ID, producer identity, and a schema version. Consumers must be idempotent and support replay or dead-letter handling.

### 7.3 Outbox requirements

When a service changes business state and publishes an event, it should write the state change and outbox record in the same local transaction. A publisher then delivers the outbox record to the broker or integration endpoint. The outbox needs delivery status, attempt count, next-attempt time, last error, and retention/archival behavior.

## 8. Timeout, retry, and circuit policy

| Dependency class | Connect timeout | Response deadline | Retry rule | Failure mode |
|---|---:|---:|---|---|
| Local read/query | Short | Within caller budget | Small bounded retry for transient failures | Return dependency-unavailable or stale projection |
| Rule evaluation | Short | Bounded by payment validation budget | Retry only if request is idempotent | Fail validation safely; do not approve by default |
| Payment execution | Short | Explicit business deadline | No blind retry after unknown result | Persist unknown and reconcile |
| Ledger post | Short | Explicit posting deadline | Retry with same posting key | Keep payment pending until outcome is known |
| Notification | Short | Independent of payment SLA | Retry asynchronously with backoff | Record delivery failure; preserve payment outcome |
| Compliance review | N/A for long-running work | Asynchronous | Redelivery must be idempotent | Keep customer/payment in review state |

Retries should use exponential backoff with jitter, a maximum attempt count, and a circuit breaker that prevents a failing dependency from consuming all caller capacity. Bulkheads should isolate payment execution, notification work, and administrative queries where resource contention is possible.

## 9. Error taxonomy

| Class | HTTP/event example | Retryable | Required handling |
|---|---|---:|---|
| Invalid request | `400 VALIDATION_ERROR` | No | Return field-level remediation details |
| Unauthenticated | `401 UNAUTHENTICATED` | No | Obtain valid service/user identity |
| Unauthorized | `403 FORBIDDEN` | No | Deny and audit the decision |
| Missing resource | `404 NOT_FOUND` | No | Do not disclose existence beyond policy |
| Conflict | `409 IDEMPOTENCY_CONFLICT` | No | Return existing operation reference when safe |
| Rate limited | `429 THROTTLED` | Later | Honor retry-after and caller budget |
| Dependency unavailable | `503 DEPENDENCY_UNAVAILABLE` | Maybe | Circuit-break and apply safe degradation |
| Deadline exceeded | `504 DEADLINE_EXCEEDED` | Depends | For payments, move to unknown/pending |
| Business rejection | `422 PAYMENT_REJECTED` | No | Persist reason and customer-remediation path |
| Internal failure | `500 INTERNAL_ERROR` | Carefully | Alert, correlate, and avoid leaking diagnostics |

## 10. Integration security

- Use OIDC for human access and OAuth2 client credentials or workload identity for service-to-service calls.
- Validate issuer, audience, signature, expiry, scopes, and tenant/region claims where applicable.
- Authorize the capability and resource, not merely the network location of the caller.
- Use TLS for ingress, east-west traffic, and database connections; manage certificate expiry.
- Do not place credentials, tokens, personal data, or full payment details in URLs or logs.
- Sign or authenticate asynchronous events and prevent replay using event IDs, timestamps, and consumer deduplication.
- Restrict outbound network access to approved dependencies and log denied attempts.
- Maintain separate identities and privileges for application runtime, schema migration, operations, and reconciliation.

## 11. Observability and operational integration

Every integration call should emit:

- caller and callee service;
- operation and contract version;
- correlation and trace IDs;
- request outcome and safe error code;
- latency, timeout, retry count, and circuit state;
- payload size and status/state classification without sensitive fields.

Minimum integration metrics include call rate, success/error rate, p50/p95/p99 latency, timeout rate, retry amplification, open-circuit duration, rejected messages, outbox age, dead-letter count, pending payment age, unknown payment count, ledger mismatch count, and notification delivery rate.

Integration alerts require an owner and runbook. High-priority alerts include payment unknown-state growth, duplicate idempotency conflicts, ledger posting failures, outbox backlog, contract compatibility failures, and sustained dependency timeouts.

## 12. Testing and compatibility

| Test type | Purpose | Minimum coverage |
|---|---|---|
| Consumer-driven contract | Ensure provider responses satisfy caller expectations | Every declared service dependency |
| Schema compatibility | Prevent breaking payload changes | Requests, responses, events, and error envelopes |
| Component test | Verify timeout, retry, circuit, and fallback behavior | Each outbound client |
| Integration test | Verify persistence plus real or containerized dependency | Payment and onboarding critical paths |
| Failure injection | Exercise timeout, reset, 5xx, throttling, duplicate, and delayed response | All critical dependencies |
| Replay/idempotency | Prove duplicate commands/events do not duplicate business outcomes | Payment, ledger, notification |
| Security integration | Verify token validation and authorization decisions | Human and service identities |
| Performance | Measure tail latency and retry amplification | Representative customer/payment workloads |
| Recovery/reconciliation | Verify unknown outcomes and ledger mismatches are recoverable | Payment execution and ledger |

Contracts should be checked in with the service or generated from a governed source. A deployment should be blocked when a provider removes or changes a required field, changes a state meaning, or alters error retryability without a versioned migration path.

## 13. Ownership and runbooks

| Integration concern | Candidate owner | Required runbook |
|---|---|---|
| Customer profile dependency | customer-squad | Identity dependency outage and partial onboarding |
| Account/rules dependency | account-squad | Rule service timeout and safe validation failure |
| Payment execution | payments-squad | Unknown outcome, retry, inquiry, and reconciliation |
| Ledger posting | payments-squad plus finance control owner | Duplicate/missing posting investigation |
| Compliance integration | risk-squad | Review backlog, decision failure, and evidence access |
| Notification delivery | platform-squad | Provider outage, consent failure, and replay |
| Shared transport/platform | platform-squad | Certificate, identity, broker/outbox, and network failure |

## 14. Open questions and acceptance criteria

| Question | Acceptance evidence |
|---|---|
| Which services are public, internal, or administrative? | Ingress and trust-boundary catalogue |
| Is a gateway/orchestrator required for onboarding and payment? | Approved interaction ownership model |
| Which calls remain synchronous? | Dependency classification and latency budget |
| Which events require durable delivery? | Event catalogue and delivery guarantees |
| What are the payment state transitions and terminal states? | State machine and contract tests |
| How are external execution outcomes confirmed? | Inquiry/reconciliation design and drill |
| What are retry, timeout, and circuit values by dependency? | Configuration baseline and fault-injection results |
| How are contracts versioned and published? | Compatibility policy and CI gate |
| Which fields may cross service boundaries? | Data exposure matrix and security review |
| Who owns each integration incident? | Service catalogue, on-call map, and runbook links |

The integration design is ready for implementation only when the contract catalogue, dependency budgets, payment consistency model, event/outbox strategy, identity model, and operational runbooks are approved.

## 15. Traceability

| Statement | Source |
|---|---|
| Service IDs, ports, teams, and dependencies | `landscape-manifest.yaml` |
| Synchronous REST/HTTP/JSON assumption | `discovery-pack.yaml` integration discovery |
| Local downstream URLs | Generated `application.yml` files |
| Placeholder endpoint behavior | Generated controllers and `openapi.yaml` files |
| Payment and onboarding journey stages | `discovery-pack.yaml` business discovery |
| Recommendations in this document | Derived design guidance; requires owner validation |

