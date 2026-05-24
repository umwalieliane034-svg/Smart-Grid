"""
MQTT subscriber for smart-grid energy readings.

Subscribes to meter payloads and inserts them into TimescaleDB
energy_readings hypertable.

Usage:
    pip install paho-mqtt psycopg2-binary python-dotenv
    python mqtt_subscriber.py

Environment variables:
    MQTT_HOST       default localhost
    MQTT_PORT       default 1883
    MQTT_TOPIC      default smart_grid/readings
    DB_HOST         default localhost
    DB_NAME         default smart_grid
    DB_USER         default postgres
    DB_PASSWORD     default 123
"""

from __future__ import annotations

import json
import os
from datetime import datetime

import paho.mqtt.client as mqtt
import psycopg2
from psycopg2.extras import execute_values

MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "smart_grid/readings")

DB_PARAMS = {
    "host": os.getenv("DB_HOST", "localhost"),
    "dbname": os.getenv("DB_NAME", "smart_grid"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "123"),
}

INSERT_SQL = """
INSERT INTO energy_readings
    (meter_id, timestamp, power, voltage, current, frequency, energy)
VALUES %s
"""

_buffer: list[tuple] = []
BATCH_SIZE = 100


def get_connection():
    return psycopg2.connect(**DB_PARAMS)


def parse_reading(payload: bytes) -> tuple | None:
    try:
        data = json.loads(payload.decode("utf-8"))
        ts = datetime.fromisoformat(data["timestamp"].replace("Z", "+00:00"))
        return (
            int(data["meter_id"]),
            ts,
            float(data["power"]),
            float(data["voltage"]),
            float(data["current"]),
            float(data.get("frequency", 50.0)),
            float(data["energy"]),
        )
    except (KeyError, ValueError, json.JSONDecodeError) as exc:
        print(f"Skipping invalid payload: {exc}")
        return None


def flush_buffer() -> None:
    global _buffer
    if not _buffer:
        return

    rows = _buffer
    _buffer = []

    with get_connection() as conn:
        with conn.cursor() as cur:
            execute_values(cur, INSERT_SQL, rows)
        conn.commit()

    print(f"Inserted {len(rows)} readings")


def on_connect(client, userdata, flags, reason_code, properties=None):
    if reason_code == 0:
        client.subscribe(MQTT_TOPIC, qos=1)
        print(f"Connected — subscribed to {MQTT_TOPIC}")
    else:
        print(f"Connection failed: {reason_code}")


def on_message(client, userdata, msg):
    row = parse_reading(msg.payload)
    if row is None:
        return

    _buffer.append(row)
    if len(_buffer) >= BATCH_SIZE:
        flush_buffer()


def main() -> None:
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
    print(f"Subscriber listening on {MQTT_HOST}:{MQTT_PORT}")
    client.loop_forever()


if __name__ == "__main__":
    main()
