CREATE DATABASE IF NOT EXISTS risk_db;
USE risk_db;

CREATE TABLE IF NOT EXISTS risk_scores (
    risk_assessment_id CHAR(36) PRIMARY KEY,
    customer_id CHAR(36) NOT NULL,
    assessment_type VARCHAR(64) NOT NULL,
    score DECIMAL(10,4),
    risk_band VARCHAR(32) NOT NULL,
    decision_code VARCHAR(64),
    model_version VARCHAR(32),
    assessed_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    expires_at TIMESTAMP(6),
    correlation_id CHAR(36),
    INDEX ix_risk_customer_time (customer_id, assessed_at)
);
