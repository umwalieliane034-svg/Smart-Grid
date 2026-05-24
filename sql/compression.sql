-- Compression settings and verification for smart_grid hypertables.

--------------------------------------------------
-- Primary hypertable (1-day chunks)
--------------------------------------------------

ALTER TABLE energy_readings
SET (
    timescaledb.compress,
    timescaledb.compress_orderby = 'timestamp DESC'
);

SELECT add_compression_policy(
    'energy_readings',
    INTERVAL '24 hours',
    if_not_exists => TRUE
);

--------------------------------------------------
-- 3-Hour hypertable
--------------------------------------------------

ALTER TABLE energy_readings_3h
SET (
    timescaledb.compress,
    timescaledb.compress_orderby = 'timestamp DESC'
);

SELECT add_compression_policy(
    'energy_readings_3h',
    INTERVAL '24 hours',
    if_not_exists => TRUE
);

--------------------------------------------------
-- Weekly hypertable
--------------------------------------------------

ALTER TABLE energy_readings_week
SET (
    timescaledb.compress,
    timescaledb.compress_orderby = 'timestamp DESC'
);

SELECT add_compression_policy(
    'energy_readings_week',
    INTERVAL '24 hours',
    if_not_exists => TRUE
);

--------------------------------------------------
-- Check storage usage
--------------------------------------------------

SELECT
    hypertable_name,
    pg_size_pretty(
        hypertable_size(
            format('%I', hypertable_name)::regclass
        )
    ) AS size
FROM timescaledb_information.hypertables;
