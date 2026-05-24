-- Hypertable setup and chunk-size experiments for smart_grid database.

CREATE EXTENSION IF NOT EXISTS timescaledb;

--------------------------------------------------
-- 1-Day Chunk Hypertable (primary production table)
--------------------------------------------------

SELECT create_hypertable(
    'energy_readings',
    'timestamp',
    chunk_time_interval => INTERVAL '1 day',
    if_not_exists => TRUE
);

--------------------------------------------------
-- 3-Hour Chunk Hypertable (benchmark comparison)
--------------------------------------------------

CREATE TABLE IF NOT EXISTS energy_readings_3h
(LIKE energy_readings INCLUDING ALL);

SELECT create_hypertable(
    'energy_readings_3h',
    'timestamp',
    chunk_time_interval => INTERVAL '3 hours',
    if_not_exists => TRUE
);

--------------------------------------------------
-- 1-Week Chunk Hypertable (benchmark comparison)
--------------------------------------------------

CREATE TABLE IF NOT EXISTS energy_readings_week
(LIKE energy_readings INCLUDING ALL);

SELECT create_hypertable(
    'energy_readings_week',
    'timestamp',
    chunk_time_interval => INTERVAL '1 week',
    if_not_exists => TRUE
);
