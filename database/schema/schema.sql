-- SentinelAI - MySQL Relational Database Schema
-- Stores users, detection telemetry events, defensive mitigation logs, and model benchmarks.

CREATE DATABASE IF NOT EXISTS sentinel_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE sentinel_ai;

-- 1. User Authentication & Role-Based Access Control
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    phone_number VARCHAR(20) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'analyst', 'auditor') DEFAULT 'analyst',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_user_username (username),
    INDEX idx_user_email (email)
) ENGINE=InnoDB;

-- 2. Network Detection & ML Classification Events
CREATE TABLE IF NOT EXISTS detection_events (
    incident_id VARCHAR(64) PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    source_ip VARCHAR(45) NOT NULL,
    destination_ip VARCHAR(45) DEFAULT '192.168.1.10',
    source_port INT DEFAULT NULL,
    destination_port INT DEFAULT NULL,
    protocol VARCHAR(10) DEFAULT 'TCP',
    predicted_class VARCHAR(50) NOT NULL,
    is_threat BOOLEAN NOT NULL DEFAULT FALSE,
    confidence FLOAT NOT NULL,
    risk_score FLOAT NOT NULL,
    risk_tier ENUM('LOW', 'MEDIUM', 'HIGH') NOT NULL,
    action_taken VARCHAR(50) DEFAULT 'LOGGED',
    explanation TEXT,
    INDEX idx_detection_timestamp (timestamp DESC),
    INDEX idx_detection_source_ip (source_ip),
    INDEX idx_detection_threat (is_threat),
    INDEX idx_detection_tier (risk_tier)
) ENGINE=InnoDB;

-- 3. Dynamic IP Reputation & History Ledger
CREATE TABLE IF NOT EXISTS ip_reputation (
    ip_address VARCHAR(45) PRIMARY KEY,
    first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_violations INT DEFAULT 0,
    cumulative_risk_score FLOAT DEFAULT 0.0,
    current_status ENUM('ACTIVE', 'QUARANTINED', 'BLOCKED', 'WHITELISTED') DEFAULT 'ACTIVE',
    repeat_multiplier FLOAT DEFAULT 1.0,
    quarantine_expiry TIMESTAMP NULL DEFAULT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_reputation_status (current_status)
) ENGINE=InnoDB;

-- 4. Defensive Mitigation & Firewall Audit Ledger
CREATE TABLE IF NOT EXISTS mitigation_actions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(45) NOT NULL,
    action_type ENUM('BLOCK', 'QUARANTINE', 'UNBLOCK', 'WHITELIST') NOT NULL,
    operator VARCHAR(50) NOT NULL,
    reason TEXT NOT NULL,
    duration_minutes INT DEFAULT NULL,
    INDEX idx_mitigation_ip (ip_address),
    INDEX idx_mitigation_timestamp (timestamp DESC)
) ENGINE=InnoDB;

-- 5. Model Evaluation & Benchmark Metrics
CREATE TABLE IF NOT EXISTS model_evaluations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    model_name VARCHAR(50) NOT NULL,
    accuracy FLOAT NOT NULL,
    f1_weighted FLOAT NOT NULL,
    f1_macro FLOAT NOT NULL,
    precision_weighted FLOAT NOT NULL,
    recall_weighted FLOAT NOT NULL,
    single_sample_latency_ms FLOAT DEFAULT NULL,
    throughput_samples_per_sec FLOAT DEFAULT NULL,
    cv_mean_accuracy FLOAT DEFAULT NULL,
    cv_std_accuracy FLOAT DEFAULT NULL,
    evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
