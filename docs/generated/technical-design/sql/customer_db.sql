CREATE DATABASE IF NOT EXISTS customer_db;
USE customer_db;

CREATE TABLE IF NOT EXISTS customers (
    customer_id CHAR(36) PRIMARY KEY,
    customer_number VARCHAR(32) NOT NULL UNIQUE,
    region_code CHAR(2) NOT NULL,
    customer_type VARCHAR(32) NOT NULL DEFAULT 'RETAIL_INDIVIDUAL',
    lifecycle_status VARCHAR(32) NOT NULL DEFAULT 'PENDING',
    created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    version_no BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT chk_customer_region CHECK (region_code IN ('EU', 'ZA'))
);

CREATE TABLE IF NOT EXISTS customer_kyc (
    kyc_id CHAR(36) PRIMARY KEY,
    customer_id CHAR(36) NOT NULL,
    evidence_type VARCHAR(64) NOT NULL,
    verification_status VARCHAR(32) NOT NULL,
    decision_code VARCHAR(64),
    decision_version VARCHAR(32),
    reviewed_at TIMESTAMP(6),
    expires_at TIMESTAMP(6),
    created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    CONSTRAINT fk_kyc_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    INDEX ix_kyc_customer_status (customer_id, verification_status)
);

CREATE TABLE IF NOT EXISTS customer_addresses (
    address_id CHAR(36) PRIMARY KEY,
    customer_id CHAR(36) NOT NULL,
    address_type VARCHAR(32) NOT NULL,
    address_line_1 VARCHAR(255) NOT NULL,
    address_line_2 VARCHAR(255),
    city VARCHAR(128) NOT NULL,
    postal_code VARCHAR(32),
    country_code CHAR(2) NOT NULL,
    is_current BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    INDEX ix_address_customer_current (customer_id, is_current)
);

CREATE TABLE IF NOT EXISTS customer_contacts (
    contact_id CHAR(36) PRIMARY KEY,
    customer_id CHAR(36) NOT NULL,
    channel VARCHAR(32) NOT NULL,
    contact_value VARCHAR(255) NOT NULL,
    verification_status VARCHAR(32) NOT NULL DEFAULT 'UNVERIFIED',
    is_primary BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    INDEX ix_contact_customer_channel (customer_id, channel)
);

CREATE TABLE IF NOT EXISTS customer_preferences (
    preference_id CHAR(36) PRIMARY KEY,
    customer_id CHAR(36) NOT NULL,
    preference_name VARCHAR(64) NOT NULL,
    preference_value VARCHAR(255) NOT NULL,
    consent_status VARCHAR(32) NOT NULL DEFAULT 'UNKNOWN',
    effective_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    UNIQUE KEY uq_customer_preference (customer_id, preference_name)
);

CREATE TABLE IF NOT EXISTS customer_status (
    status_id CHAR(36) PRIMARY KEY,
    customer_id CHAR(36) NOT NULL,
    status_code VARCHAR(32) NOT NULL,
    reason_code VARCHAR(64),
    changed_by VARCHAR(128) NOT NULL,
    changed_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    correlation_id CHAR(36),
    INDEX ix_customer_status_current (customer_id, changed_at)
);
