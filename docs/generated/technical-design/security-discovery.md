# Security Discovery — EuroSA Bank Synthetic Microservice Estate

> **Document status:** Synthetic security baseline for architecture discovery. It is not a penetration test, compliance assessment, legal opinion, or evidence that the generated services are secure.

## 1. Current security posture

Observed generated modules have no Spring Security dependency, authentication filter, authorization policy, OAuth/OIDC configuration, security scheme in OpenAPI, secrets provider, audit implementation, or production network policy. Database configuration includes development-only root/root fallbacks and SSL-disabled local JDBC settings.

## 2. Trust boundaries and identities

| Boundary | Identity | Required control |
|---|---|---|
| Customer/operations channel to APIs | Human OIDC identity | MFA where appropriate, token validation, session and role policy |
| Service to service | OAuth2 client credentials or workload identity | Per-service identity, audience/scope validation, least privilege |
| Service to database | Dedicated database principal | Separate runtime and migration credentials, minimum privileges |
| Operations to platform | Privileged operator identity | Just-in-time access, approval, strong audit, break-glass procedure |
| Service to external provider | Provider-specific workload identity | Egress allowlist, TLS, credential rotation, request signing where required |

No identity provider or external provider is declared in the repository. These are target design decisions.

## 3. Authorization model

Authorization should be capability- and resource-based, enforced server-side. Suggested capabilities include customer-profile-read, customer-profile-update, payment-create, payment-approve, payment-execute, ledger-post, ledger-reverse, compliance-review, notification-send, and operational-reconcile.

Rules should verify:

- caller identity, issuer, audience, expiry, and scopes;
- service capability and resource ownership;
- customer/region or operational jurisdiction where applicable;
- separation of duties for payment approval, ledger correction, and manual review;
- explicit deny behavior when claims or data are unavailable.

## 4. Data protection

- Classify identity, contact, KYC, account, payment, ledger, risk, compliance, and notification fields before implementation.
- Minimize replicated data and use stable references or purpose-limited projections.
- Encrypt TLS traffic for ingress, east-west calls, database connections, management, and backup transfer.
- Encrypt databases and backups at rest using centrally managed keys and documented rotation.
- Mask sensitive fields in logs, traces, support exports, and error responses.
- Keep synthetic test data fabricated; prohibit production data in this repository's fixtures.
- Define retention, deletion, anonymization, legal-hold, residency, and cross-region transfer rules with qualified owners. EU/ZA labels do not establish legal requirements.

## 5. Threat scenarios and controls

| Threat | Impact | Required controls | Evidence |
|---|---|---|---|
| Replayed payment command | Duplicate financial action | Idempotency key, request fingerprint, durable command record | Replay tests and audit trail |
| Forged service token | Unauthorized data/action access | Issuer/audience/signature validation, scopes, short-lived credentials | Negative authorization tests |
| Shared database overreach | Cross-domain mutation/disclosure | Per-service DB principals, table ownership, no peer writes | DB grants and access review |
| Credential leakage | Database or provider compromise | External secret store, no defaults, rotation, secret scanning | Rotation drill and CI scan |
| Sensitive log exposure | Privacy/security incident | Structured allowlist, masking, log access control, retention | Log scan and sample review |
| Dependency vulnerability | Supply-chain compromise | SCA, SBOM, pinned versions, image scanning, patch SLA | CI artifacts and exceptions |
| Injection/input abuse | Data corruption or code execution | Schema validation, size limits, parameterized queries, canonicalization | DAST and negative tests |
| Ledger tampering | Financial-record inconsistency | Append-only controls, unique posting keys, dual control, reconciliation | Database policy and drill |
| Notification spoofing | Customer deception/data leakage | Authenticated provider, approved templates, consent, redaction | Provider/configuration review |
| Excessive egress | Data exfiltration | Network policy, allowlists, DNS controls, egress telemetry | Firewall and runtime evidence |

## 6. Application security controls

- Validate all request bodies, query parameters, headers, content types, and collection sizes.
- Use safe error envelopes; never return stack traces, SQL, token, credential, or internal topology details.
- Apply CSRF/session controls where browser-based human access exists.
- Enforce rate limits and abuse controls on authentication, payment, and notification endpoints.
- Use secure defaults: non-root runtime, minimal images, disabled debug endpoints, restrictive CORS, and explicit actuator exposure.
- Define security audit events for authentication, authorization decisions, payment state changes, ledger actions, compliance decisions, secret access, and privileged operations.

## 7. Secure delivery requirements

The pipeline should run secret scanning, dependency/SCA scanning, SAST, container/image scanning, SBOM generation, API contract checks, and targeted DAST. Builds should use pinned dependencies and immutable artifacts. Critical/high findings should block release unless an approved, time-bound exception exists. Maintain artifact provenance and review changes to security-sensitive configuration.

## 8. Security acceptance criteria

| Area | Acceptance evidence |
|---|---|
| Authentication | Valid/expired/wrong-audience token tests |
| Authorization | Allow/deny matrix and resource-level negative tests |
| Secrets | No hardcoded defaults; successful rotation and revocation drill |
| Data protection | Classification register, TLS/at-rest configuration, masking test |
| Audit | Immutable sample records with actor, reason, correlation, and timestamp |
| Supply chain | SCA/SBOM/image reports with no unapproved blockers |
| Input security | Validation, injection, size-limit, and malformed-payload tests |
| Runtime | Non-root, restricted egress, resource limits, disabled debug exposure |
| Incident response | Credential compromise and data-exposure runbooks tested |

## 9. Open decisions

- Select identity provider and token claims model.
- Define capability and resource authorization matrix.
- Select secret/key management service and rotation cadence.
- Approve data classification and regional governance.
- Define audit retention and privileged-access review.
- Establish vulnerability severity SLAs and exception authority.

