"""
Smart Grid MQTT data simulator.

Publishes synthetic energy-meter readings to an MQTT broker.
Each message is a JSON payload matching the energy_readings schema.

Usage:
    pip install paho-mqtt
    python DataGenerator.py

Environment variables (optional):
    MQTT_HOST       default localhost
    MQTT_PORT       default 1883
    MQTT_TOPIC      default smart_grid/readings
    METER_COUNT     default 1000
    METER_ID_START  default 1000000000
    INTERVAL_SEC    default 5
"""

from __future__ import annotations

import json
import math
import os
import random
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "smart_grid/readings")
METER_COUNT = int(os.getenv("METER_COUNT", "1000"))
METER_ID_START = int(os.getenv("METER_ID_START", "1000000000"))
INTERVAL_SEC = float(os.getenv("INTERVAL_SEC", "5"))


def hour_factor(hour: int) -> float:
    """Higher load during morning and evening peaks."""
    return 1.0 + 0.6 * math.sin((hour - 6) * math.pi / 12)


def build_reading(meter_id: int) -> dict:
    now = datetime.now(timezone.utc)
    hour = now.hour
    base_power = random.uniform(2.0, 8.0) * hour_factor(hour)
    voltage = random.uniform(218.0, 235.0)
    current = (base_power * 1000) / voltage if voltage else 0.0
    frequency = random.uniform(49.8, 50.2)
    energy = base_power * (INTERVAL_SEC / 3600.0)

    return {
        "meter_id": meter_id,
        "timestamp": now.isoformat(),
        "power": round(base_power, 2),
        "voltage": round(voltage, 1),
        "current": round(current, 2),
        "frequency": round(frequency, 2),
        "energy": round(energy, 4),
    }


def main() -> None:
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
    client.loop_start()

    meter_ids = [METER_ID_START + i for i in range(METER_COUNT)]
    print(f"Publishing to {MQTT_HOST}:{MQTT_PORT} topic={MQTT_TOPIC}")
    print(f"Meters={METER_COUNT}, interval={INTERVAL_SEC}s")

    try:
        while True:
            batch_size = min(50, METER_COUNT)
            sample = random.sample(meter_ids, batch_size)
            for meter_id in sample:
                payload = build_reading(meter_id)
                client.publish(MQTT_TOPIC, json.dumps(payload), qos=1)
            time.sleep(INTERVAL_SEC)
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
