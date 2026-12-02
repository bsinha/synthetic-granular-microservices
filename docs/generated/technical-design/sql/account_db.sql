CREATE DATABASE IF NOT EXISTS account_db;
USE account_db;

CREATE TABLE IF NOT EXISTS accounts (
    account_id CHAR(36) PRIMARY KEY,
    customer_id CHAR(36) NOT NULL,
    account_number VARCHAR(34) NOT NULL UNIQUE,
    currency_code CHAR(3) NOT NULL,
    account_status VARCHAR(32) NOT NULL DEFAULT 'PENDING',
    available_balance DECIMAL(19,4) NOT NULL DEFAULT 0,
    current_balance DECIMAL(19,4) NOT NULL DEFAULT 0,
    created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    version_no BIGINT NOT NULL DEFAULT 0,
    INDEX ix_account_customer (customer_id)
);

CREATE TABLE IF NOT EXISTS account_rules (
    rule_id CHAR(36) PRIMARY KEY,
    account_id CHAR(36) NOT NULL,
    rule_code VARCHAR(64) NOT NULL,
    rule_value VARCHAR(255) NOT NULL,
    priority_no INT NOT NULL DEFAULT 0,
    effective_from TIMESTAMP(6) NOT NULL,
    effective_to TIMESTAMP(6),
    UNIQUE KEY uq_account_rule (account_id, rule_code, effective_from)
);

CREATE TABLE IF NOT EXISTS overdraft_limits (
    overdraft_limit_id CHAR(36) PRIMARY KEY,
    account_id CHAR(36) NOT NULL,
    currency_code CHAR(3) NOT NULL,
    limit_amount DECIMAL(19,4) NOT NULL,
    approval_status VARCHAR(32) NOT NULL DEFAULT 'PENDING',
    effective_from TIMESTAMP(6) NOT NULL,
    effective_to TIMESTAMP(6),
    INDEX ix_overdraft_account (account_id, effective_from)
);

CREATE TABLE IF NOT EXISTS account_lifecycle_events (
    event_id CHAR(36) PRIMARY KEY,
    account_id CHAR(36) NOT NULL,
    from_status VARCHAR(32),
    to_status VARCHAR(32) NOT NULL,
    reason_code VARCHAR(64),
    actor_id VARCHAR(128) NOT NULL,
    occurred_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    correlation_id CHAR(36),
    INDEX ix_account_lifecycle (account_id, occurred_at)
);
