-- Continuous aggregates and refresh policies for smart_grid.

--------------------------------------------------
-- 15 Minute Continuous Aggregate
--------------------------------------------------

CREATE MATERIALIZED VIEW energy_readings_15min
WITH (timescaledb.continuous) AS
SELECT
    meter_id,
    time_bucket('15 minutes', timestamp) AS bucket,
    AVG(power) AS avg_power,
    MAX(power) AS max_power,
    SUM(energy) AS total_energy
FROM energy_readings
GROUP BY meter_id, bucket;

--------------------------------------------------
-- Hourly Continuous Aggregate
--------------------------------------------------

CREATE MATERIALIZED VIEW energy_readings_hourly
WITH (timescaledb.continuous) AS
SELECT
    meter_id,
    time_bucket('1 hour', timestamp) AS bucket,
    AVG(power) AS avg_power,
    MAX(power) AS max_power,
    SUM(energy) AS total_energy
FROM energy_readings
GROUP BY meter_id, bucket;

--------------------------------------------------
-- Daily Continuous Aggregate
--------------------------------------------------

CREATE MATERIALIZED VIEW energy_readings_daily
WITH (timescaledb.continuous) AS
SELECT
    meter_id,
    time_bucket('1 day', timestamp) AS bucket,
    AVG(power) AS avg_power,
    MAX(power) AS max_power,
    SUM(energy) AS total_energy
FROM energy_readings
GROUP BY meter_id, bucket;

--------------------------------------------------
-- Refresh Policies
--------------------------------------------------

SELECT add_continuous_aggregate_policy(
    'energy_readings_15min',
    start_offset => INTERVAL '3 days',
    end_offset => INTERVAL '1 hour',
    schedule_interval => INTERVAL '15 minutes'
);

SELECT add_continuous_aggregate_policy(
    'energy_readings_hourly',
    start_offset => INTERVAL '7 days',
    end_offset => INTERVAL '1 hour',
    schedule_interval => INTERVAL '1 hour'
);

SELECT add_continuous_aggregate_policy(
    'energy_readings_daily',
    start_offset => INTERVAL '30 days',
    end_offset => INTERVAL '1 day',
    schedule_interval => INTERVAL '1 day'
);
