# Data-discovery SQL schemas

These MySQL 8-compatible scripts support the synthetic data-discovery model described in [data-discovery.md](../data-discovery.md).

The scripts are intentionally illustrative. They provide enough structure for schema review, relationship mapping, sample-data generation, and migration exercises; they do not establish production banking controls, retention periods, legal requirements, or a complete financial ledger model.

Run each file against the corresponding database in an isolated development environment. Cross-database foreign keys are intentionally omitted because the target architecture must decide whether relationships are enforced synchronously, through APIs, or through durable events.

| Script | Database |
|---|---|
| `customer_db.sql` | `customer_db` |
| `account_db.sql` | `account_db` |
| `payment_db.sql` | `payment_db` |
| `ledger_db.sql` | `ledger_db` |
| `risk_db.sql` | `risk_db` |
| `compliance_db.sql` | `compliance_db` |
| `notification_db.sql` | `notification_db` |

