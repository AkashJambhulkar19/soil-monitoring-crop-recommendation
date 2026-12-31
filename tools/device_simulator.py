#!/usr/bin/env python3
"""
ESP32 Hardware Field Node Simulator
Simulates field node telemetry, local autonomous loop, and command listening.
Matches the Firebase Realtime Database schema:
  /farms/{uid}/plots/{plotId}/nodes/{nodeId}/telemetry
  /farms/{uid}/plots/{plotId}/nodes/{nodeId}/commands
  /farms/{uid}/plots/{plotId}/nodes/{nodeId}/status
  /farms/{uid}/plots/{plotId}/nodes/{nodeId}/config
"""

import time
import math
import json
import os
import sys
import argparse
from typing import Dict, Any, List

class FieldNodeSimulator:
    def __init__(
        self,
        node_id: str = "NODE_ESP32_P01",
        uid: str = "demo_farmer_uid",
        plot_id: str = "plot_wheat_01",
        moisture_threshold_pct: float = 35.0,
        max_run_time_sec: int = 1800,
        cooldown_sec: int = 900
    ):
        self.node_id = node_id
        self.uid = uid
        self.plot_id = plot_id
        self.moisture_threshold_pct = moisture_threshold_pct
        self.max_run_time_sec = max_run_time_sec
        self.cooldown_sec = cooldown_sec

        # Dynamic physical simulation state
        self.soil_moisture_pct = 38.5
        self.air_temp_c = 26.0
        self.humidity_pct = 60.0
        self.soil_temp_c = 24.0

        # Pump actuator state
        self.pump_state = "off"
        self.pump_start_time = 0
        self.last_pump_stop_time = 0
        self.total_water_liters = 0.0

        # Command & offline buffer
        self.offline_buffer: List[Dict[str, Any]] = []
        self.is_online = True

    def step_physics(self, delta_seconds: float = 5.0):
        """
        Advances environmental physics simulation.
        - Without pump: soil moisture naturally dries by evaporation.
        - With pump: soil moisture rises and water is consumed.
        """
        now = time.time()

        if self.pump_state == "on":
            run_duration = now - self.pump_start_time

            # Safety Limit 1: Max run time cut-off
            if run_duration >= self.max_run_time_sec:
                self.set_pump("off", reason="SAFETY_MAX_RUNTIME_EXCEEDED")
            else:
                # Pump moistens soil (+0.4% per step) and adds water (10 L/min flow rate)
                self.soil_moisture_pct = min(85.0, self.soil_moisture_pct + (0.4 * (delta_seconds / 5.0)))
                self.total_water_liters += (10.0 / 60.0) * delta_seconds

                # Auto upper hysteresis shutoff
                if self.soil_moisture_pct >= (self.moisture_threshold_pct + 8.0):
                    self.set_pump("off", reason="TARGET_MOISTURE_HYSTERESIS_REACHED")
        else:
            # Soil moisture decays slowly due to crop transpiration and sun
            self.soil_moisture_pct = max(15.0, self.soil_moisture_pct - (0.05 * (delta_seconds / 5.0)))

            # Local Autonomous Loop (runs without cloud dependency)
            if self.soil_moisture_pct < self.moisture_threshold_pct:
                # Check cooldown
                if (now - self.last_pump_stop_time) >= self.cooldown_sec:
                    self.set_pump("on", reason="AUTONOMOUS_LOW_MOISTURE_TRIGGER")

        # Diurnal temperature fluctuation
        hour_angle = (now % 86400) / 86400 * 2 * math.pi
        self.air_temp_c = round(25.0 + 7.0 * math.sin(hour_angle - math.pi / 2), 1)
        self.humidity_pct = round(65.0 - 20.0 * math.sin(hour_angle - math.pi / 2), 1)
        self.soil_temp_c = round(self.air_temp_c - 2.5, 1)

    def set_pump(self, state: str, reason: str = "MANUAL_COMMAND") -> bool:
        now = time.time()
        if state == "on":
            # Cooldown check
            if self.last_pump_stop_time > 0 and (now - self.last_pump_stop_time) < self.cooldown_sec:
                remaining = int(self.cooldown_sec - (now - self.last_pump_stop_time))
                print(f"[{self.node_id}] PUMP ON REJECTED: Cooldown active ({remaining}s remaining).")
                return False

            self.pump_state = "on"
            self.pump_start_time = now
            print(f"[{self.node_id}] PUMP STARTED. Reason: {reason}")
            return True
        else:
            if self.pump_state == "on":
                run_time = int(now - self.pump_start_time)
                self.last_pump_stop_time = now
                self.pump_state = "off"
                print(f"[{self.node_id}] PUMP STOPPED after {run_time}s. Reason: {reason}")
            return True

    def generate_telemetry_payload(self) -> Dict[str, Any]:
        """
        Generates schema-compliant telemetry JSON.
        """
        now = int(time.time())
        run_duration_s = int(time.time() - self.pump_start_time) if self.pump_state == "on" else 0

        payload = {
            "ts": now,
            "sensors": {
                "soil_moisture_pct": round(self.soil_moisture_pct, 1),
                "soil_temp_c": self.soil_temp_c,
                "air_temp_c": self.air_temp_c,
                "humidity_pct": self.humidity_pct
            },
            "pump": {
                "state": self.pump_state,
                "last_run_s": run_duration_s,
                "water_used_liters": round(self.total_water_liters, 1)
            }
        }
        return payload

    def generate_status_payload(self) -> Dict[str, Any]:
        return {
            "node_id": self.node_id,
            "online": self.is_online,
            "last_seen": int(time.time()),
            "battery_pct": 94,
            "firmware_version": "v1.2.0-esp32",
            "active_mode": "automatic"
        }

    def process_incoming_command(self, cmd_payload: Dict[str, Any]):
        cmd = cmd_payload.get("action") or cmd_payload.get("command")
        if cmd == "pump_on":
            self.set_pump("on", reason="CLOUD_API_COMMAND")
        elif cmd == "pump_off":
            self.set_pump("off", reason="CLOUD_API_COMMAND")
        elif cmd == "update_threshold":
            new_thresh = cmd_payload.get("moisture_threshold_pct")
            if new_thresh is not None:
                self.moisture_threshold_pct = float(new_thresh)
                print(f"[{self.node_id}] Moisture threshold updated to {self.moisture_threshold_pct}%")

def run_simulation(cycles: int = 5, interval: float = 1.0):
    node = FieldNodeSimulator()
    print("=" * 65)
    print(f"📡 Starting Field Node Simulator [{node.node_id}]")
    print(f"   Target: /farms/{node.uid}/plots/{node.plot_id}/nodes/{node.node_id}/telemetry")
    print("=" * 65)

    for i in range(1, cycles + 1):
        node.step_physics(delta_seconds=5.0)
        telemetry = node.generate_telemetry_payload()
        status = node.generate_status_payload()
        print(f"\n[CYCLE {i}/{cycles}] TS: {telemetry['ts']}")
        print(f"  Soil Moisture: {telemetry['sensors']['soil_moisture_pct']}% | Pump: {telemetry['pump']['state'].upper()}")
        print(f"  Air Temp: {telemetry['sensors']['air_temp_c']}°C | Humidity: {telemetry['sensors']['humidity_pct']}%")
        print(f"  Status: {'ONLINE' if status['online'] else 'OFFLINE'} | Water Used: {telemetry['pump']['water_used_liters']} L")
        time.sleep(interval)

    print("\n✅ Simulation cycle completed.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Field Node Simulator")
    parser.add_argument("--cycles", type=int, default=5, help="Number of telemetry cycles to run")
    parser.add_argument("--interval", type=float, default=1.0, help="Interval between cycles in seconds")
    args = parser.parse_args()

    run_simulation(cycles=args.cycles, interval=args.interval)
