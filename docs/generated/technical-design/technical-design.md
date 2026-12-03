# System Architecture and Design — EuroSA Bank

> **Document status:** Generated system architecture and design baseline for a synthetic POC. Facts are drawn from the manifest, discovery pack, generated module files, and generator template. Proposed controls are labeled as recommendations; no production deployment or banking behavior is implied.

## 1. Document control and purpose

| Attribute | Value |
|---|---|
| System | EuroSA Bank synthetic granular service estate |
| Architecture type | Intentionally over-decomposed Java/Spring Boot microservice POC |
| Primary use | Architecture discovery, migration analysis, decomposition and data-coupling exercises |
| Service inventory | 16 Spring Boot modules, 7 named MySQL databases |
| Runtime baseline | Java 17, Spring Boot, Maven |
| Source of truth | `landscape-manifest.yaml` for topology; `discovery-pack.yaml` for discovery assumptions |
| Generation | Regenerate from current workspace inputs with `python scripts/generate_discovery_docs.py` |

This document describes the current repository artifact and distinguishes it from a production target architecture. The code is scaffolding; where the manifest, OpenAPI files, configuration, and Java implementation differ, the difference is called out.

## 2. Executive architecture summary

The repository models a fictional retail-bank estate split into 16 independently named service modules across customer management, account management, payments, risk/compliance, and notification support. Each module is configured as a standalone Spring Boot process with its own HTTP port and a JDBC URL naming one of seven MySQL databases. The manifest declares synchronous service dependencies; each module's `application.yml` contains corresponding localhost downstream URLs.

The implemented runtime is substantially thinner than the declared architecture: controllers return placeholder maps/lists, the POST handler does not persist requests, and there is no generated HTTP client or service orchestration code. The generated JPA entity and V1 SQL file represent only the first table listed for each service. MySQL is therefore a local scaffolding dependency, not evidence of a complete data-backed application.

### Key architecture characteristics

| Area | Current design | Assessment |
|---|---|---|
| Service boundaries | 16 small modules mapped to 5 target bounded contexts plus notification support | Deliberately granular; validate cohesion before treating boundaries as target architecture |
| Communication | HTTP/JSON and manifest-declared synchronous dependencies | Configured URLs exist; outbound calls are not implemented in generated controllers |
| Persistence | Spring Data JPA and MySQL driver; 7 database names on local MySQL | Several databases are shared across services; schemas are placeholder-level |
| Deployment | One locally runnable Spring Boot module per service | No container, orchestrator, gateway, CI/CD, HA, or production network topology is provided |
| Security | Development credentials and no generated security middleware | Not production safe; authentication and authorization are discovery prompts only |
| Reliability | Proposed targets exist in discovery inputs | Not measured or implemented; no telemetry or failure-handling policy is included |

## 3. Scope, system context, and boundaries

### In scope

- Customer identity/profile, account/rules/lifecycle, payment lifecycle, ledger, risk, compliance, and notification service scaffolding.
- Service names, ports, teams, declared database/table mapping, and `depends_on` edges in the manifest.
- HTTP endpoint skeletons, local runtime configuration, JPA entity/SQL generation pattern, and current implementation gaps.

### Explicitly outside the repository boundary

- Customer, staff, mobile/web channel, API gateway, identity provider, external payment rail, clearing/settlement partner, fraud platform, and enterprise data platform implementations.
- Production network zoning, deployment manifests, secrets management, load balancing, autoscaling, backup/restore, disaster recovery, and release automation.
- Complete domain policies, authorization rules, contracts, error model, transaction boundaries, and regulatory control evidence.

### System context

The service landscape has no declared ingress or external integration. A caller is assumed to reach a service directly over its configured HTTP port in local development. The business overview contains illustrative people and channels, but those are not implemented runtime components.

## 4. Logical architecture

Target bounded contexts are sourced from the manifest. `notification-service` is not included in one of those target context lists and is shown as supporting capability. Arrows in the diagram point from a calling service to a declared dependency.

![Logical architecture grouped by bounded context](diagrams/logical-architecture.png)

[Open full-size logical architecture diagram](diagrams/logical-architecture.png)

### Context responsibilities and service membership

| Target context | Service membership |
| --- | --- |
| Customer Management | `customer-identity-service`, `customer-address-service`, `customer-contact-service`, `customer-preference-service`, `customer-status-service` |
| Account Management | `account-service`, `account-rules-service`, `account-lifecycle-service` |
| Payments | `payment-initiation-service`, `payment-validation-service`, `payment-execution-service`, `payment-status-service`, `ledger-service` |
| Risk and Compliance | `risk-assessment-service`, `compliance-service` |
| Supporting capability | `notification-service` |

These are analysis groupings, not evidence that the current source code has cohesive domain models. Shared databases and cross-context dependencies are retained intentionally as migration-analysis smells.

## 5. Runtime and physical architecture

The diagram reflects checked-in local configuration: each service has a configured HTTP port; database URLs point to `localhost:3306/<database>`. It is a developer-host view, not a production deployment design.

![Physical topology showing local service processes and MySQL databases](diagrams/physical-topology.png)

[Open full-size physical topology diagram](diagrams/physical-topology.png)

### Process and network model

- Service process: standalone Spring Boot application launched from its own Maven module.
- Service listener: HTTP, with ports 8101–8116 as assigned in the manifest.
- Database endpoint: MySQL at `localhost:3306`; database name selected per service configuration.
- East-west intent: HTTP/JSON dependencies declared by `depends_on` and repeated in `eurosa.downstream` configuration.
- No gateway, ingress, broker, service mesh, external provider, TLS termination point, or production network segment is declared.

### Runtime technology and module layout

| Concern | Repository implementation |
|---|---|
| Language/runtime | Java 17 |
| Framework | Spring Boot 3.3.4 (parent version in each `pom.xml`) |
| Build | Maven; one `pom.xml` per service, no root multi-module POM |
| Web | `spring-boot-starter-web`; annotation-driven REST controller |
| Persistence | `spring-boot-starter-data-jpa`, MySQL Connector/J runtime driver |
| Boilerplate | Lombok optional dependency |
| Source structure | `granular-services/<service-id>/src/main/java/com/eurosa/bank/<service-id-without-hyphens>/` |
| Runtime config | `src/main/resources/application.yml` |
| API description | Per-module `openapi.yaml`, version 3.0.3 |
| Schema artifact | `src/main/resources/db/migration/V1__init.sql` |

## 6. Service and component catalog

| Service component | Capability grouping | Team | Port | Declared dependencies | Database |
| --- | --- | --- | --- | --- | --- |
| `customer-identity-service` | Customer Management | customer-squad | 8101 | — | `customer_db` |
| `customer-address-service` | Customer Management | customer-squad | 8102 | `customer-identity-service` | `customer_db` |
| `customer-contact-service` | Customer Management | customer-squad | 8103 | `customer-identity-service` | `customer_db` |
| `customer-preference-service` | Customer Management | customer-squad | 8104 | `customer-identity-service` | `customer_db` |
| `customer-status-service` | Customer Management | customer-squad | 8105 | `customer-identity-service`, `customer-address-service` | `customer_db` |
| `account-service` | Account Management | account-squad | 8106 | `customer-identity-service` | `account_db` |
| `account-rules-service` | Account Management | account-squad | 8107 | `account-service` | `account_db` |
| `account-lifecycle-service` | Account Management | account-squad | 8108 | `account-service`, `account-rules-service` | `account_db` |
| `payment-initiation-service` | Payments | payments-squad | 8109 | `account-service` | `payment_db` |
| `payment-validation-service` | Payments | payments-squad | 8110 | `payment-initiation-service`, `account-rules-service` | `payment_db` |
| `payment-execution-service` | Payments | payments-squad | 8111 | `payment-validation-service`, `ledger-service` | `payment_db` |
| `payment-status-service` | Payments | payments-squad | 8112 | `payment-execution-service` | `payment_db` |
| `ledger-service` | Payments | payments-squad | 8113 | — | `ledger_db` |
| `risk-assessment-service` | Risk And Compliance | risk-squad | 8114 | `customer-identity-service` | `risk_db` |
| `compliance-service` | Risk And Compliance | risk-squad | 8115 | `customer-identity-service`, `payment-initiation-service` | `compliance_db` |
| `notification-service` | Customer Notifications | platform-squad | 8116 | `payment-status-service`, `customer-contact-service` | `notification_db` |

### Per-service data mapping and generation coverage

The manifest lists intended tables. The generator creates one entity and one `CREATE TABLE` statement from the first table only. Additional manifest tables are not represented by the current per-service V1 SQL or generated entity.

| Service | Database | Manifest tables | Generated V1/entity table | Declared but not generated here |
| --- | --- | --- | --- | --- |
| `customer-identity-service` | `customer_db` | `customers`, `customer_kyc` | `customers` | `customer_kyc` |
| `customer-address-service` | `customer_db` | `customer_addresses` | `customer_addresses` | None |
| `customer-contact-service` | `customer_db` | `customer_contacts` | `customer_contacts` | None |
| `customer-preference-service` | `customer_db` | `customer_preferences` | `customer_preferences` | None |
| `customer-status-service` | `customer_db` | `customer_status` | `customer_status` | None |
| `account-service` | `account_db` | `accounts` | `accounts` | None |
| `account-rules-service` | `account_db` | `account_rules`, `overdraft_limits` | `account_rules` | `overdraft_limits` |
| `account-lifecycle-service` | `account_db` | `account_lifecycle_events` | `account_lifecycle_events` | None |
| `payment-initiation-service` | `payment_db` | `payment_requests` | `payment_requests` | None |
| `payment-validation-service` | `payment_db` | `payment_validations` | `payment_validations` | None |
| `payment-execution-service` | `payment_db` | `payment_executions` | `payment_executions` | None |
| `payment-status-service` | `payment_db` | `payment_status` | `payment_status` | None |
| `ledger-service` | `ledger_db` | `ledger_entries` | `ledger_entries` | None |
| `risk-assessment-service` | `risk_db` | `risk_scores` | `risk_scores` | None |
| `compliance-service` | `compliance_db` | `compliance_checks`, `fica_records` | `compliance_checks` | `fica_records` |
| `notification-service` | `notification_db` | `notifications` | `notifications` | None |

### Code component pattern

Each module contains `ServiceApplication` as the Spring Boot entry point, a `ServiceController` under `/api`, one minimal JPA entity, `application.yml`, `openapi.yaml`, and a V1 SQL file. There are no generated service/use-case classes, repositories, DTOs, domain policies, outbound clients, or controller-to-persistence wiring. This pattern is appropriate only as synthetic scaffolding.

## 7. Interfaces and integration design

For the detailed integration-discovery baseline, see [integration-discovery.md](./integration-discovery.md).

### HTTP contract pattern

The current OpenAPI files are generated skeletons. Resource name is derived from the service ID by removing `-service` and replacing remaining hyphens with underscores.

| Operation | Path pattern | Current behavior and contract gap |
| --- | --- | --- |
| Health/readiness placeholder | `GET /api/health` | Controller returns service name and `UP`; this does not verify downstream or database health. |
| Collection read placeholder | `GET /api/<resource>` | Returns a static placeholder list; no repository query is implemented. |
| Create placeholder | `POST /api/<resource>` | Returns a static created marker; request data is not persisted and default Spring response is 200, despite OpenAPI declaring 201. |

OpenAPI declares POST as `201 Created`, while the generated Spring controller returns a plain map without `ResponseEntity` or `@ResponseStatus`, so Spring's default response is 200. The specification has no schemas, parameters, error responses, security scheme, idempotency contract, pagination, or versioning policy.

### Declared downstream configuration

| Calling service | Declared dependencies | Configured local downstream base URLs |
| --- | --- | --- |
| `customer-identity-service` | None | None |
| `customer-address-service` | `customer-identity-service` | `http://localhost:8101` |
| `customer-contact-service` | `customer-identity-service` | `http://localhost:8101` |
| `customer-preference-service` | `customer-identity-service` | `http://localhost:8101` |
| `customer-status-service` | `customer-identity-service`, `customer-address-service` | `http://localhost:8101`, `http://localhost:8102` |
| `account-service` | `customer-identity-service` | `http://localhost:8101` |
| `account-rules-service` | `account-service` | `http://localhost:8106` |
| `account-lifecycle-service` | `account-service`, `account-rules-service` | `http://localhost:8106`, `http://localhost:8107` |
| `payment-initiation-service` | `account-service` | `http://localhost:8106` |
| `payment-validation-service` | `payment-initiation-service`, `account-rules-service` | `http://localhost:8109`, `http://localhost:8107` |
| `payment-execution-service` | `payment-validation-service`, `ledger-service` | `http://localhost:8110`, `http://localhost:8113` |
| `payment-status-service` | `payment-execution-service` | `http://localhost:8111` |
| `ledger-service` | None | None |
| `risk-assessment-service` | `customer-identity-service` | `http://localhost:8101` |
| `compliance-service` | `customer-identity-service`, `payment-initiation-service` | `http://localhost:8101`, `http://localhost:8109` |
| `notification-service` | `payment-status-service`, `customer-contact-service` | `http://localhost:8112`, `http://localhost:8103` |

These are configuration entries only. The generated controllers do not read `eurosa.downstream`, issue HTTP requests, apply timeouts, or implement the integration graph. Consequently, the payment and onboarding sequences in discovery materials are conceptual flows rather than executable end-to-end behavior.

### Interaction rules to define before implementation

- Define caller/callee ownership, request/response schemas, versioning, error vocabulary, correlation, authentication, and compatibility policy.
- Set connection and response timeouts per dependency; bound retries and restrict retries to operations whose idempotency semantics are explicit.
- Define payment idempotency keys, duplicate handling, status transitions, uncertain execution outcomes, and ledger reconciliation.
- Decide whether high-coupling synchronous calls should remain synchronous or move to durable asynchronous integration; no broker is currently declared.

## 8. Data architecture and persistence

For the detailed data-discovery baseline, see [data-discovery.md](./data-discovery.md).

### Database topology

| Database | Service owners in manifest | Declared tables |
| --- | --- | --- |
| `customer_db` | `customer-identity-service`, `customer-address-service`, `customer-contact-service`, `customer-preference-service`, `customer-status-service` | `customers`, `customer_kyc`, `customer_addresses`, `customer_contacts`, `customer_preferences`, `customer_status` |
| `account_db` | `account-service`, `account-rules-service`, `account-lifecycle-service` | `accounts`, `account_rules`, `overdraft_limits`, `account_lifecycle_events` |
| `payment_db` | `payment-initiation-service`, `payment-validation-service`, `payment-execution-service`, `payment-status-service` | `payment_requests`, `payment_validations`, `payment_executions`, `payment_status` |
| `ledger_db` | `ledger-service` | `ledger_entries` |
| `risk_db` | `risk-assessment-service` | `risk_scores` |
| `compliance_db` | `compliance-service` | `compliance_checks`, `fica_records` |
| `notification_db` | `notification-service` | `notifications` |

### Shared database relationships

| Shared database | Services configured against it |
| --- | --- |
| `customer_db` | `customer-identity-service`, `customer-address-service`, `customer-contact-service`, `customer-preference-service`, `customer-status-service` |
| `account_db` | `account-service`, `account-rules-service`, `account-lifecycle-service` |
| `payment_db` | `payment-initiation-service`, `payment-validation-service`, `payment-execution-service`, `payment-status-service` |

The current topology contradicts strict database-per-service ownership for customer, account, and payment domains. It is an explicit architecture smell. Cross-service schema changes can create coordinated release and access-control coupling even where HTTP modules are separate.

### Persistence implementation and migration caveats

- `spring.jpa.hibernate.ddl-auto` is set to `update`, so Hibernate may mutate schema at application startup.
- JDBC URLs include `createDatabaseIfNotExist=true`, `useSSL=false`, `allowPublicKeyRetrieval=true`, and `serverTimezone=UTC` for local development.
- SQL files use a Flyway-like directory/name, but the POM does not include Flyway. They are not automatically applied by a Flyway runtime in this generated module.
- Entity models contain only an auto-generated `Long id` and a generic `String name`; they do not model actual banking records, keys, relationships, constraints, audit columns, or lifecycle history.
- The generated POST controller does not persist to JPA. Database connectivity is configured but business persistence is not wired into requests.
- No backup, retention, encryption-at-rest, residency, data classification, or restore behavior is declared.

## 9. Configuration and deployment

### Configuration contract

| Property | Current source/default | Notes |
|---|---|---|
| HTTP port | `server.port`, fixed per service in `application.yml` | Port allocation is local and static |
| Application name | `spring.application.name`, service ID | Used for Spring application identity |
| JDBC URL | `jdbc:mysql://localhost:3306/<database>...` | Local host assumption; not externally configurable as a full URL |
| DB username | `DB_USERNAME`, fallback `root` | Development-only default |
| DB password | `DB_PASSWORD`, fallback `root` | Plain fallback in generated config; rotate/remove before shared environments |
| Downstream URLs | `eurosa.downstream.<service-id>` | Localhost URLs; no typed configuration client or call implementation is generated |

### Local runbook

1. Start a reachable MySQL instance on `localhost:3306`.
2. Set `DB_USERNAME` and `DB_PASSWORD` for the local instance, or use the development defaults only in an isolated sandbox.
3. Change directory to a service module and run `mvn spring-boot:run`.
4. Query `GET http://localhost:<port>/api/health` for the static controller response.

There is no checked-in `docker-compose.yml` in this repository snapshot, despite the README's reference to one. The service generator also resolves the manifest and output under a `sample-bank/` subdirectory, while the current files are at repository root; run-path alignment is required before relying on regeneration.

### Deployment target status

No deployable infrastructure target is specified. Production placement, replicas, network zones, traffic entry, secrets, resource requests/limits, health probes, rolling deployment policy, database HA, backups, and disaster recovery remain design inputs to obtain. The local physical diagram must not be used as a production topology.

## 10. Security architecture

### Implemented state

- No Spring Security dependency or authentication/authorization filter is generated.
- No OAuth/OIDC configuration, service credential, token validation, role mapping, or API security scheme appears in the contracts.
- Development DB credentials default to root/root and JDBC uses SSL disabled in the generated URL.
- No audit-event implementation, secrets provider, encryption policy, retention control, or dependency scanning configuration is included.

### Required design decisions (proposed)

1. Establish user and service identities, authentication flows, authorization policy, and trust boundaries.
2. Remove hardcoded credential defaults; inject secrets from an approved secret store and rotate them.
3. Define TLS for service/database traffic and encryption-at-rest requirements for each information class.
4. Add input validation, error sanitization, audit events, access review, dependency scanning, and secure build/release controls.
5. Determine privacy, retention, deletion, residency, and regional control requirements with qualified owners; EU/ZA labels alone are not a compliance assessment.

## 11. Quality attributes and cross-cutting design

Synthetic telemetry examples are available in [logs/README.md](logs/README.md). The primary `.log` files use a Log4J/SLF4J-style text format and demonstrate correlation, tracing, latency, dependency degradation, payment unknown-state handling, reconciliation, and SLO metrics without using real banking data.

Detailed synthetic discovery documents are available for [NFR](./nfr-discovery.md), [Security](./security-discovery.md), and [Operational](./operational-discovery.md) concerns.

Targets in the discovery pack are proposals for an exercise, not measured service objectives.

| Quality attribute | Proposed baseline | Design/implementation status |
|---|---|---|
| Availability | 99.9% | No redundancy, health aggregation, or failover is described |
| Internal latency | p95 500 ms | No telemetry or performance tests included |
| Recovery | RPO 15 min; RTO 60 min | No backup/restore topology or recovery procedure implemented |
| Resilience | Timeouts, bounded safe retries, circuit breakers, graceful degradation | Not implemented in generated code |
| Observability | Structured logs, correlation ID, service metrics, distributed traces | No instrumentation or collection configuration present |
| Scalability | Stateless API horizontal scaling; database scaling assessed per domain | No deployment manifests or load evidence |

### Resilience and consistency implications

The manifest includes synchronous dependency chains and a distributed transaction smell in payment validation. If implemented literally without timeout and partial-failure policy, a downstream failure could propagate to callers. Payment execution and ledger recording span separate service/database boundaries, so atomicity cannot be assumed. The architecture needs an explicit pending/unknown state, idempotent replay behavior, reconciliation ownership, and customer communication policy before a real payment workflow is implemented.

## 12. Failure modes and design response

| Failure scenario | Current evidence/gap | Required design response |
|---|---|---|
| MySQL unavailable | Services are configured to use MySQL; no health/readiness dependency check is defined | Add readiness semantics, bounded connection behavior, alerts, backup and restore runbook |
| Downstream service unavailable | URLs are configured but no HTTP client/error policy exists | Add timeouts, bounded retry rules, circuit breakers and clear caller-facing errors |
| Payment execution outcome uncertain | No external rail or transaction protocol exists in the POC | Define durable payment state, idempotency, inquiry/reconciliation and escalation procedures |
| Ledger update fails after execution | Execution and ledger are separate services/databases | Define consistency model, retry/outbox or reconciliation mechanism, and operational ownership |
| Notification delivery fails | Notification service has no provider/channel implementation | Define delivery provider, retry schedule, consent, fallback and delivery status semantics |
| Credential exposure | Development credentials are in configuration defaults | Remove defaults, use secret injection, rotate credentials and audit access |

## 13. Architecture risks, smells, and recommended decisions

### Declared service smells

| Service | Manifest smell tags |
| --- | --- |
| `customer-identity-service` | `shared_database`, `granular_decomposition` |
| `customer-address-service` | `shared_database`, `cross_service_fk`, `sync_rest_chain` |
| `customer-contact-service` | `shared_database`, `sync_rest_chain` |
| `customer-preference-service` | `shared_database`, `false_cohesion_candidate` |
| `customer-status-service` | `shared_database`, `lifecycle_split` |
| `account-rules-service` | `shared_database`, `sync_rest_chain` |
| `account-lifecycle-service` | `shared_database`, `sync_rest_chain` |
| `payment-validation-service` | `sync_rest_chain`, `distributed_transaction_path` |
| `payment-execution-service` | `sync_rest_chain` |
| `ledger-service` | `sync_called_by_payment` |
| `risk-assessment-service` | `false_cohesion`, `customer_in_api_name` |

### Prioritized design decisions

| Priority | Decision | Why it matters | Suggested owner |
|---|---|---|---|
| P0 | Define payment consistency and recovery model | Payment, status, and ledger responsibilities are split and currently only conceptual | Payments / operations |
| P0 | Define data ownership and eliminate shared-schema ambiguity | Three domains have multiple services configured to the same database | Domain/data owners |
| P0 | Set security baseline and remove development credentials | No security enforcement is present in generated modules | Security/platform |
| P1 | Validate service boundaries against business capabilities | Many services are intentionally granular and may create operational overhead | Product/domain architecture |
| P1 | Make contracts and status/error semantics explicit | OpenAPI files contain skeleton endpoints only | Service owners |
| P1 | Decide deployment platform and production topology | Only localhost configuration is present | Platform engineering |
| P2 | Add observability and failure testing | No telemetry, SLO evidence, or explicit resilience behavior exists | SRE/service teams |

## 14. Build, test, and generation model

- Each service is an independent Maven project, not an aggregate build.
- The POM includes web, JPA, MySQL runtime driver, Lombok, and the Spring Boot Maven plugin. No explicit test dependency or CI workflow is declared in the service module.
- The service generator is `scripts/generate_granular_services.py`; its current paths point beneath `sample-bank/`, inconsistent with the repository layout.
- The documentation generator is `scripts/generate_discovery_docs.py`; it consumes the root manifest/discovery pack and uses PyYAML and Pillow to render PNG diagrams.
- Generated sources, SQL, and OpenAPI are templates. Regenerating services may overwrite module files, so the source manifest and generator must be treated as authoritative for scaffold changes.

## 15. Traceability and evidence limits

| Architecture statement | Evidence source | Confidence |
|---|---|---|
| Service IDs, ports, teams, dependencies, smells, database/table declarations | `landscape-manifest.yaml` | Declared synthetic data |
| Runtime versions, dependencies, endpoints, controller behavior, entity/migration pattern | Service `pom.xml`, `application.yml`, `openapi.yaml`, Java sources, generator template | Observed in generated scaffold |
| Business flow, proposed NFRs, security prompts | `discovery-pack.yaml` | Synthetic discovery assumptions |
| Production capacity, real banking behavior, actual compliance, availability, recovery | Not present | Unknown; do not infer |

The logical and physical views explain the declared landscape and local config. They are not C4 certification, a production deployment design, or evidence that configured dependencies are invoked by running code.
