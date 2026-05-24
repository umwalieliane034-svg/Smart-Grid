# Smart Grid

TimescaleDB-backed smart energy grid project with MQTT ingestion, SQL optimization (hypertables, compression, continuous aggregates), and the **GridPulse** analytics dashboard.

**Authors:** Eliane UMWALI, Huda UMUTONI

## Repository structure

```
Smart-Grid/
├── simulator/DataGenerator.py      # MQTT publisher — synthetic meter readings
├── subscriber/mqtt_subscriber.py   # MQTT subscriber — writes to TimescaleDB
├── sql/
│   ├── tables.sql
│   ├── hypertables.sql
│   ├── compression.sql
│   └── continuous_aggregates.sql
├── dashboard/
│   ├── GridPulse.json
│   └── screenshots/
├── report/Smart_Grid_Report.pdf
└── README.md
```

## Architecture

```
DataGenerator.py  ──MQTT──►  mqtt_subscriber.py  ──INSERT──►  TimescaleDB (smart_grid)
                                                                    │
                                                                    ▼
                                                          GridPulse dashboard (React)
```

## Prerequisites

- PostgreSQL with **TimescaleDB** extension
- **MQTT broker** (e.g. Mosquitto on port 1883)
- Python 3.10+
- Database: `smart_grid`, user: `postgres`

## Database setup

Run the SQL scripts in order against the `smart_grid` database:

```powershell
psql -U postgres -d smart_grid -f sql/tables.sql
psql -U postgres -d smart_grid -f sql/hypertables.sql
psql -U postgres -d smart_grid -f sql/compression.sql
psql -U postgres -d smart_grid -f sql/continuous_aggregates.sql
```

## MQTT pipeline

Install dependencies:

```powershell
pip install paho-mqtt psycopg2-binary
```

Start the subscriber (writes to `energy_readings`):

```powershell
cd subscriber
python mqtt_subscriber.py
```

Start the simulator (publishes to topic `smart_grid/readings`):

```powershell
cd simulator
python DataGenerator.py
```

Optional environment variables: `MQTT_HOST`, `MQTT_PORT`, `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`.

## GridPulse dashboard

The **GridPulse** dashboard visualizes live readings, hourly load comparison, weekly trends, regional consumption, and database performance benchmarks.

See `dashboard/GridPulse.json` for section definitions and API endpoints. Screenshots are in `dashboard/screenshots/`.

The full React + FastAPI application that powers the live dashboard is developed separately; this repository contains the submission artifacts (SQL, MQTT scripts, dashboard spec, screenshots, and report).

## Technical report

The full performance analysis (chunk sizing, compression ratios, query benchmarks, EXPLAIN ANALYZE) is in:

**`report/Smart_Grid_Report.pdf`**

## Key results

| Feature | Benefit |
|---------|---------|
| 1-day chunk hypertable | Balanced ingest and query performance |
| Compression | ~1.8–2× storage reduction on historical chunks |
| Continuous aggregates | Weekly trend query: ~5.8 s raw scan → ~169 ms aggregate view |
| 1000 meters | ~8M readings in dataset |

## License

Academic project submission.
