CREATE DATABASE IF NOT EXISTS payment_db;
USE payment_db;

CREATE TABLE IF NOT EXISTS payment_requests (
    payment_id CHAR(36) PRIMARY KEY,
    idempotency_key VARCHAR(128) NOT NULL UNIQUE,
    customer_id CHAR(36) NOT NULL,
    source_account_id CHAR(36) NOT NULL,
    beneficiary_reference VARCHAR(128) NOT NULL,
    amount DECIMAL(19,4) NOT NULL,
    currency_code CHAR(3) NOT NULL,
    payment_state VARCHAR(32) NOT NULL DEFAULT 'ACCEPTED',
    created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    correlation_id CHAR(36),
    version_no BIGINT NOT NULL DEFAULT 0,
    INDEX ix_payment_customer_created (customer_id, created_at),
    INDEX ix_payment_state (payment_state, updated_at)
);

CREATE TABLE IF NOT EXISTS payment_validations (
    validation_id CHAR(36) PRIMARY KEY,
    payment_id CHAR(36) NOT NULL,
    validation_state VARCHAR(32) NOT NULL,
    validation_code VARCHAR(64),
    validation_reason VARCHAR(255),
    rules_version VARCHAR(32),
    validated_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    UNIQUE KEY uq_payment_validation (payment_id, validation_id),
    INDEX ix_validation_payment (payment_id, validated_at)
);

CREATE TABLE IF NOT EXISTS payment_executions (
    execution_attempt_id CHAR(36) PRIMARY KEY,
    payment_id CHAR(36) NOT NULL,
    attempt_no INT NOT NULL,
    execution_state VARCHAR(32) NOT NULL,
    external_reference VARCHAR(128),
    failure_code VARCHAR(64),
    started_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    completed_at TIMESTAMP(6),
    UNIQUE KEY uq_payment_attempt (payment_id, attempt_no),
    UNIQUE KEY uq_external_reference (external_reference)
);

CREATE TABLE IF NOT EXISTS payment_status (
    status_event_id CHAR(36) PRIMARY KEY,
    payment_id CHAR(36) NOT NULL,
    status_code VARCHAR(32) NOT NULL,
    status_reason VARCHAR(255),
    source_component VARCHAR(64) NOT NULL,
    occurred_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    correlation_id CHAR(36),
    INDEX ix_payment_status_history (payment_id, occurred_at)
);
