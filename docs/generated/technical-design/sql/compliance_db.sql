CREATE DATABASE IF NOT EXISTS compliance_db;
USE compliance_db;

CREATE TABLE IF NOT EXISTS compliance_checks (
    compliance_check_id CHAR(36) PRIMARY KEY,
    subject_type VARCHAR(32) NOT NULL,
    subject_id CHAR(36) NOT NULL,
    region_code CHAR(2) NOT NULL,
    check_type VARCHAR(64) NOT NULL,
    decision_code VARCHAR(64),
    check_status VARCHAR(32) NOT NULL DEFAULT 'PENDING',
    policy_version VARCHAR(32),
    checked_at TIMESTAMP(6),
    expires_at TIMESTAMP(6),
    created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    correlation_id CHAR(36),
    INDEX ix_compliance_subject (subject_type, subject_id, check_type),
    INDEX ix_compliance_region_status (region_code, check_status)
);

CREATE TABLE IF NOT EXISTS fica_records (
    fica_record_id CHAR(36) PRIMARY KEY,
    customer_id CHAR(36) NOT NULL,
    evidence_reference VARCHAR(255) NOT NULL,
    verification_status VARCHAR(32) NOT NULL DEFAULT 'PENDING',
    review_reason VARCHAR(255),
    reviewed_by VARCHAR(128),
    reviewed_at TIMESTAMP(6),
    retention_until DATE,
    created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    INDEX ix_fica_customer_status (customer_id, verification_status)
);
