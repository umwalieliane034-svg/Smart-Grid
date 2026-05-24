-- Base PostgreSQL table for smart-grid energy readings.
-- Run before hypertables.sql (TimescaleDB extension required for hypertable step).

CREATE TABLE IF NOT EXISTS energy_readings (
    meter_id BIGINT NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    power DOUBLE PRECISION,
    voltage DOUBLE PRECISION,
    current DOUBLE PRECISION,
    frequency DOUBLE PRECISION,
    energy DOUBLE PRECISION
);
