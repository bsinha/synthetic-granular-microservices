CREATE DATABASE IF NOT EXISTS notification_db;
USE notification_db;

CREATE TABLE IF NOT EXISTS notifications (
    notification_id CHAR(36) PRIMARY KEY,
    business_event_type VARCHAR(64) NOT NULL,
    business_reference_id CHAR(36) NOT NULL,
    customer_id CHAR(36) NOT NULL,
    channel VARCHAR(32) NOT NULL,
    template_code VARCHAR(64) NOT NULL,
    template_version VARCHAR(32) NOT NULL,
    consent_status VARCHAR(32) NOT NULL,
    delivery_state VARCHAR(32) NOT NULL DEFAULT 'PENDING',
    provider_reference VARCHAR(128),
    attempt_count INT NOT NULL DEFAULT 0,
    last_failure_code VARCHAR(64),
    created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    delivered_at TIMESTAMP(6),
    correlation_id CHAR(36),
    INDEX ix_notification_business_ref (business_event_type, business_reference_id),
    INDEX ix_notification_customer (customer_id, created_at),
    INDEX ix_notification_delivery (delivery_state, created_at)
);
