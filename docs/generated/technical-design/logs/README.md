# Synthetic telemetry logs

These files provide fabricated telemetry for exploring the observability model in [technical-design.md](../technical-design.md). The `.log` files are the primary artifacts and use a Log4J/SLF4J-style pattern: timestamp, level, logger context, trace fields, logger/class name, message, and key-value telemetry fields. The `.jsonl` files are retained as machine-readable fixtures. None are production logs and none contain real customer, account, payment, credential, or regulated data.

## Files

| File | Scenario | Records |
|---|---|---:|
| `customer-onboarding.log` | Successful and manual-review onboarding | 1000 |
| `domestic-payment.log` | Successful, rejected, and replayed payments | 1200 |
| `payment-exception.log` | Payment execution timeout followed by reconciliation | 1000 |
| `service-health.log` | Service health, dependency, SLO, and pool telemetry | 1500 |

## Log pattern

```text
2026-12-02 09:15:00.005 INFO [payment-initiation-service] [traceId=... spanId=... correlationId=...] c.e.b.payment.PaymentController : Payment command accepted paymentId=pay-0001 outcome=SUCCESS durationMs=38
```

The files intentionally include repeated events over several time windows so that searches, tailing, aggregation, correlation, failure analysis, and SLO exercises feel like working with application logs rather than a short sample payload.

## Common fields

| Field | Meaning |
|---|---|
| `timestamp` | UTC event time in ISO-8601 format |
| `level` | Log severity |
| `service` | Emitting service |
| `environment` | Synthetic environment name |
| `event` | Stable telemetry event name |
| `operation` | Logical operation or endpoint |
| `correlationId` | Business interaction identifier |
| `traceId` / `spanId` | Distributed tracing identifiers |
| `outcome` | Success, failure, pending, or unknown result |
| `durationMs` | Measured operation duration where applicable |
| `statusCode` | HTTP-style outcome code where applicable |
| `attributes` | Safe, non-sensitive dimensions for filtering and aggregation |

## Example queries

With `jq`, filter payment errors:

```text
jq 'select(.attributes.domain == "payments" and .level == "ERROR")' domestic-payment.jsonl payment-exception.jsonl
```

Find all events for one business interaction:

```text
jq 'select(.correlationId == "corr-pay-0001")' domestic-payment.jsonl
```

Calculate observed average duration for completed operations:

```text
jq -s '[.[] | select(.durationMs != null) | .durationMs] | add / length' domestic-payment.jsonl
```


