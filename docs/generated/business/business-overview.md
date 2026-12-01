# Business Overview — EuroSA Bank

> **Document status:** Synthetic business architecture baseline for a proof-of-concept landscape. This is a synthetic, assumption-led business architecture baseline, not a description of a real bank, approved product policy, or compliance position.

## 1. Executive summary

EuroSA Bank is a fictional retail-banking scenario used to explore how business discovery can be connected to a deliberately granular microservice estate. The modeled experience covers customer onboarding and domestic payment execution, supported by customer, account, risk, compliance, ledger, and notification capabilities. The repository contains illustrative service boundaries and synthetic journeys; it does not contain evidence of a live banking operating model, customer research, production controls, or regulatory compliance.

### Business purpose

Support retail customer, account, payment, risk, and compliance journeys in EU and ZA.

### Value proposition

- **For customers:** Provide a coherent path to establish a customer profile, maintain core details, and submit a domestic payment with a visible status outcome.
- **For the bank:** Make the business responsibilities, control points, information dependencies, and service ownership visible enough to support architecture and migration planning exercises.

### Business objectives

- Make customer onboarding responsibilities traceable across profile and compliance checks.
- Make payment handling traceable from request intake through ledger recording and customer communication.
- Surface capability overlaps, fragmented ownership, shared data, and dependency-chain risks for redesign discussion.

### Scenario footprint

| Regions listed | Currencies listed | Relationship in source data |
| --- | --- | --- |
| EU, ZA | EUR, ZAR | Region-to-currency mapping not specified |

The repository lists the regions and currencies independently. It does not define which currency is valid in each region or specify product availability.

## 2. Logical business architecture

The diagram traces the modeled stakeholder needs through user journeys, capability domains, business information, and service realization. The source inputs identify the service inventory and high-level journeys; stakeholder roles, channels, sub-capability labels, and the mapping of business responsibility to each service are hypotheses for review.

![Layered logical business architecture](diagrams/logical-business-architecture.png)

[Open full-size logical business architecture diagram](diagrams/logical-business-architecture.png)

## 3. Stakeholders and engagement model

The following roles form an illustrative stakeholder model for the two journeys. They are not confirmed users, organizational roles, personas, or access-control groups.

| Stakeholder | Primary interest in the modeled service |
| --- | --- |
| Retail customer | Complete onboarding and submit or track a domestic payment. |
| Customer operations analyst | Support incomplete or exceptional onboarding and customer record maintenance. |
| Compliance analyst | Review region-specific compliance evidence and exceptions. |
| Payment operations analyst | Investigate payment validation, execution, and reconciliation exceptions. |

**Conceptual channel touchpoints:** customer digital channel, internal operations interface. Conceptual placeholders; no channel implementation or channel requirements are present in the repository.

### Intended service experience

The customer-facing thread connects customer profile capture with a comprehensible payment outcome. The internal operating thread supports evidence review, exception investigation, and payment reconciliation. The current service inventory does not define screens, workflow queues, accessibility requirements, customer support procedures, or staff permissions for either thread.

## 4. Scope and boundaries

### In scope

- Retail customer profile onboarding across identity, address, contact, compliance, and status responsibilities.
- Domestic payment request handling from initiation through validation, execution, ledger recording, status, and notification.
- EUR and ZAR examples across the synthetic EU and ZA operating footprint.
- Capability and service ownership analysis for the 16-service POC estate.

### Out of scope

- Real customer onboarding, authentication, identity proofing, or account opening policy.
- External payment networks, settlement partners, clearing, FX, sanctions screening, and fraud decision policy.
- Product pricing, fees, customer eligibility policy, credit underwriting, and dispute operations.
- Actual regulatory interpretation, legal approval, production controls, and customer service commitments.

## 5. Value streams and business journeys

The journeys below describe intended business progression. Service references show proposed technical realization from the synthetic discovery inputs; they do not mean that the code implements the business step.

### Domestic Payment

**Customer/business outcome:** Payment accepted, validated, executed, recorded, and communicated.

| Journey attribute | Description |
|---|---|
| Trigger | An eligible customer submits a domestic payment request in EUR or ZAR. |
| Preconditions | Account eligibility, available-balance semantics, payment limits, idempotency policy, and payment-rail rules are not defined. |
| Completion | The payment is accepted, validated, executed, recorded, status-tracked, and communicated in the synthetic scenario. |

**Modeled stage sequence:** `payment-initiation-service` → `payment-validation-service` → `account-rules-service` → `payment-execution-service` → `ledger-service` → `payment-status-service` → `notification-service`

| # | Business stage | Capability | Service realization | Business output | Exception / unresolved policy |
| --- | --- | --- | --- | --- | --- |
| 1 | Capture payment intent | Payments | `payment-initiation-service` | Payment request recorded | Duplicate submissions, invalid fields, and customer cancellation rules are undefined. |
| 2 | Validate request | Payments | `payment-validation-service` | Validation result represented | Rejection reasons, retry rules, and customer remediation are undefined. |
| 3 | Apply account rules | Account Management | `account-rules-service` | Account rules and overdraft limits consulted | Funds availability, limit precedence, and override authority are undefined. |
| 4 | Execute payment | Payments | `payment-execution-service` | Execution record represented | External rail, timeout, uncertain outcome, and compensation behavior are not modeled. |
| 5 | Record ledger entry | Payments | `ledger-service` | Ledger entry represented | Posting invariants and reconciliation procedure are undefined. |
| 6 | Update payment status | Payments | `payment-status-service` | Customer-visible status represented | Status vocabulary and terminal-state rules are undefined. |
| 7 | Communicate outcome | Customer Notifications | `notification-service` | Notification record represented | Delivery, consent, retry, and fallback-channel policies are undefined. |

**Candidate measures:** payment completion rate, payment rejection rate by reason, elapsed time to terminal status, ledger reconciliation exception rate, notification delivery rate. Definitions, baseline, target, and accountable owner are not yet agreed.

### Customer Onboarding

**Customer/business outcome:** Customer identity and required regional compliance checks are recorded.

| Journey attribute | Description |
|---|---|
| Trigger | A retail customer asks to establish a customer profile in the synthetic bank scenario. |
| Preconditions | No authentication, identity-proofing policy, or eligibility rules are defined in the repository. |
| Completion | Customer identity and required regional compliance checks are represented and a customer status is recorded. |

**Modeled stage sequence:** `customer-identity-service` → `customer-address-service` → `customer-contact-service` → `compliance-service` → `customer-status-service`

| # | Business stage | Capability | Service realization | Business output | Exception / unresolved policy |
| --- | --- | --- | --- | --- | --- |
| 1 | Capture identity and KYC | Customer Management | `customer-identity-service` | Customer identity and KYC record captured | Identity evidence requirements and failed-verification handling are undefined. |
| 2 | Capture address | Customer Management | `customer-address-service` | Customer address record associated with the profile | Address validation and residency-evidence rules are undefined. |
| 3 | Capture contact details | Customer Management | `customer-contact-service` | Customer contact record available for service communication | Contact verification and preferred-channel policy are undefined. |
| 4 | Assess regional compliance | Risk And Compliance | `compliance-service` | Compliance check and regional record represented | ZA FICA is a scenario note; decision criteria and escalation are not specified. |
| 5 | Record customer status | Customer Management | `customer-status-service` | Customer lifecycle status recorded | Status model, approval authority, and rework path are undefined. |

**Candidate measures:** onboarding completion rate, elapsed time from request to recorded status, incomplete application rate, compliance exception rate. Definitions, baseline, target, and accountable owner are not yet agreed.


### Cross-journey handoffs

- Customer identity and contact context are reused by account, risk/compliance, and notification scenarios.
- Account data and rules inform the payment validation path.
- Payment execution, ledger recording, status tracking, and customer communication form a single customer outcome, even though the technical responsibilities are distributed.
- No explicit business handoff contract, escalation SLA, customer remediation path, or system-of-record rule is supplied.

## 6. Business capability architecture and accountability

Capability ownership below is proposed from the synthetic service-team mapping. Service membership is declared in the discovery pack; capability descriptions and business value are curated scenario content.

| Capability | Business responsibility | Business value | Proposed accountable team | Realizing services | Teams in manifest |
| --- | --- | --- | --- | --- | --- |
| Customer Management | Maintain the core synthetic customer identity, KYC, address, contact, preference, and lifecycle-status records. | Provide a reusable customer profile foundation for account, risk, compliance, and communication journeys. | customer-squad | `customer-identity-service`, `customer-address-service`, `customer-contact-service`, `customer-preference-service`, `customer-status-service` | customer-squad |
| Account Management | Represent accounts, account rules, overdraft limits, and account lifecycle events. | Supply account context and rule inputs used by payment validation and servicing scenarios. | account-squad | `account-service`, `account-rules-service`, `account-lifecycle-service` | account-squad |
| Payments | Capture, validate, execute, track, and record domestic payment requests and ledger entries. | Make the payment lifecycle visible from customer intent to an auditable synthetic ledger record. | payments-squad | `payment-initiation-service`, `payment-validation-service`, `payment-execution-service`, `payment-status-service`, `ledger-service` | payments-squad |
| Risk And Compliance | Store risk assessment outputs and regional compliance check records, including a ZA FICA scenario. | Identify where risk and compliance evidence participates in customer or payment journeys. | risk-squad | `risk-assessment-service`, `compliance-service` | risk-squad |
| Customer Notifications | Represent customer communications associated with payment status and customer contact details. | Close the modeled payment journey with an outward-facing status communication. | platform-squad | `notification-service` | platform-squad |

## 7. Business operating model

The manifest assigns technical service ownership to synthetic teams. The business accountability below is a proposed mapping for discussion and does not establish real organization design or decision rights.

### Cross-capability responsibilities

- Product ownership should define customer outcomes, journey policy, and measurable service expectations.
- Operations should own exception handling, customer remediation, and payment reconciliation procedures.
- Compliance should define evidence requirements, regional decision policy, retention, and escalation paths.
- Service teams should align technical ownership with business capability ownership and data stewardship.

### Proposed accountability boundaries

- **Customer squad:** customer identity, KYC, address, contact, preference, and lifecycle records.
- **Account squad:** account representation, account rules and limits, and lifecycle events.
- **Payments squad:** payment request/validation/execution/status plus ledger record responsibilities.
- **Risk squad:** risk assessment and compliance record responsibilities, including the synthetic ZA FICA scenario.
- **Platform squad:** customer notification capability; its business delivery policy and channel contracts remain undefined.

Team names come from the manifest; capability membership comes from the discovery pack. Responsibility summaries are inferred and require product, operations, and control-owner agreement.

## 8. Business information and stewardship

The following concepts are inferred from the synthetic table inventory. This inventory does not establish authoritative ownership, retention, data quality, or permitted use.

| Capability area | Declared tables represented as business information | Configured databases |
| --- | --- | --- |
| Customer Management | `customers`, `customer_kyc`, `customer_addresses`, `customer_contacts`, `customer_preferences`, `customer_status` | customer_db |
| Account Management | `accounts`, `account_rules`, `overdraft_limits`, `account_lifecycle_events` | account_db |
| Payments | `payment_requests`, `payment_validations`, `payment_executions`, `payment_status`, `ledger_entries` | ledger_db, payment_db |
| Risk And Compliance | `risk_scores`, `compliance_checks`, `fica_records` | compliance_db, risk_db |
| Customer Notifications | `notifications` | notification_db |

### Data-sharing implications

- **`customer_db`** is shared by 5 service(s): `customer-identity-service`, `customer-address-service`, `customer-contact-service`, `customer-preference-service`, `customer-status-service`.
- **`account_db`** is shared by 3 service(s): `account-service`, `account-rules-service`, `account-lifecycle-service`.
- **`payment_db`** is shared by 4 service(s): `payment-initiation-service`, `payment-validation-service`, `payment-execution-service`, `payment-status-service`.

The landscape intentionally shares customer, account, and payment databases across multiple services. Business decisions are still needed for record authority, stewardship, correction rights, auditability, retention, privacy classification, and downstream propagation when a record changes.

## 9. Business policy and regional context

### Declared scenario constraints

- EU and ZA are modeled operating regions.
- EUR and ZAR are modeled currencies.
- FICA checks are called out for the ZA footprint.

### Policy questions requiring owners

- Define which customer evidence is mandatory by region and product.
- Define payment limits, available-funds rules, cut-off times, and supported rails.
- Define the authoritative payment status lifecycle and customer-facing language.
- Define consent, communication preferences, delivery retries, and notification fallback.
- Define decision authority, audit trail, retention, and manual-review processes.

EU/ZA and FICA references are discovery prompts only. They do not establish regulatory applicability, compliance, data residency, screening requirements, or legally sufficient controls.

## 10. Business outcomes and candidate measures

Candidate measures provide a starting point for business agreement. The source material includes no event definitions, baseline, target, reporting cadence, or accountable metric owner.

| Candidate measure | Proposed definition | Decision it could inform | Baseline | Target |
| --- | --- | --- | --- | --- |
| Onboarding completion rate | Completed profiles divided by onboarding starts | Track friction and abandonment in the onboarding journey. | TBD | TBD |
| Onboarding cycle time | Elapsed time from onboarding start to recorded customer status | Identify delay across profile capture and compliance checks. | TBD | TBD |
| Payment completion rate | Domestic payment requests reaching an agreed successful terminal state divided by submitted requests | Track end-to-end payment outcome. | TBD | TBD |
| Payment exception rate | Requests entering a business or operational exception state divided by submitted requests | Surface policy, data-quality, and downstream execution issues. | TBD | TBD |
| Ledger reconciliation exception rate | Executed payment records without a matching expected ledger outcome divided by executed payments | Monitor financial-record consistency. | TBD | TBD |
| Notification delivery rate | Notifications confirmed delivered divided by notifications attempted | Measure completion of customer communication. | TBD | TBD |

## 11. Business risks and implications

| Observed landscape signal | Potential business impact | Proposed response for discovery |
| --- | --- | --- |
| Five customer services share customer_db. | Changes and access to customer records may require coordination across multiple owners. | Define authoritative customer record ownership and data stewardship boundaries. |
| Payment processing is modeled as a synchronous multi-service chain. | A downstream delay or failure may prevent timely completion or status communication. | Define business timeout, pending-state, retry, reconciliation, and customer-remediation policies. |
| Payment request, validation, execution, ledger, and status responsibilities are split across services and databases. | A partial failure may leave business status and ledger state inconsistent. | Define end-to-end invariants, exception ownership, and reconciliation procedures. |
| EU/ZA and FICA are scenario labels without policy detail. | The model cannot establish legal compliance or determine required regional treatment. | Obtain qualified regional policy and legal review before production use. |
| User channels and stakeholder roles are not present in the source system inventory. | Journey entry points and operational responsibilities may not match the intended business. | Validate stakeholder map, channel strategy, and role permissions with business owners. |

Impacts are reasoned implications of the synthetic architecture, not observed incidents or quantified losses.

## 12. Assumptions, dependencies, and open decisions

| Area | Question to resolve |
| --- | --- |
| Customer Segments | Are the journeys for retail individuals only, or should business customers and joint applicants be modeled? |
| Channels | Which customer channels and staff workbenches initiate or support each journey? |
| Onboarding Policy | What identity evidence, KYC decisions, screening, approval, and rework paths apply in each region? |
| Payments | Which domestic payment rails, cut-off times, value limits, fees, and cancellation rules are in scope? |
| Funds And Ledger | What are the balance, reservation, posting, reversal, and reconciliation invariants? |
| Exceptions | Which teams own manual review, uncertain execution outcomes, customer complaints, and operational recovery? |
| Service Levels | What business hours, service availability, completion-time expectations, and customer notifications are required? |
| Information Governance | Which data is authoritative, who may access it, and what retention, residency, and deletion rules apply? |

### Material dependencies

- Business policy must define onboarding evidence, customer status transitions, payment eligibility, limits, and exception outcomes.
- Operations must define who handles incomplete onboarding, uncertain payment execution, ledger mismatches, and customer complaints.
- Compliance and legal stakeholders must confirm regional obligations and evidence retention before any real-world interpretation.
- Product owners must define supported channels, customer segments, service expectations, and customer-facing status language.
- Data owners must define source-of-truth boundaries across shared databases and agree record access and change responsibilities.

## 13. Evidence, confidence, and limitations

| Content | Basis | Confidence |
|---|---|---|
| Service names, teams, dependencies, ports, databases, and table names | `landscape-manifest.yaml` | Declared synthetic inventory |
| High-level journeys, outcomes, regions, and currencies | `discovery-pack.yaml` | Synthetic scenario inputs |
| Business roles, channels, sub-capabilities, measures, and operating responsibilities | Curated assumptions in `discovery-pack.yaml` | Proposed; requires business validation |
| Service-level behavior and policy execution | Generated service stubs | Not evidenced; controllers and data models are scaffolding |

All example people, records, payments, and outcomes must remain fabricated. This document supports architecture exploration and does not constitute a product specification, operational procedure, legal opinion, or compliance attestation.
