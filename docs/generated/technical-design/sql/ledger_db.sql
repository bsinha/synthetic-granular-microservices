CREATE DATABASE IF NOT EXISTS ledger_db;
USE ledger_db;

CREATE TABLE IF NOT EXISTS ledger_entries (
    ledger_entry_id CHAR(36) PRIMARY KEY,
    posting_key VARCHAR(160) NOT NULL UNIQUE,
    payment_id CHAR(36) NOT NULL,
    account_id CHAR(36) NOT NULL,
    entry_type VARCHAR(32) NOT NULL,
    direction VARCHAR(16) NOT NULL,
    amount DECIMAL(19,4) NOT NULL,
    currency_code CHAR(3) NOT NULL,
    posting_state VARCHAR(32) NOT NULL DEFAULT 'POSTED',
    effective_at TIMESTAMP(6) NOT NULL,
    posted_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    reversal_of_entry_id CHAR(36),
    created_by VARCHAR(128) NOT NULL,
    correlation_id CHAR(36),
    INDEX ix_ledger_payment (payment_id),
    INDEX ix_ledger_account_time (account_id, effective_at)
);
