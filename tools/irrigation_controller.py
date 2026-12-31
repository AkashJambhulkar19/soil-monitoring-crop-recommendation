import time
from typing import Dict, Any, List, Optional

class IrrigationController:
    """
    Precision Irrigation Controller implementing:
    - 3 Operational Modes: Manual, Scheduled, Automatic
    - Local safety limits: Max continuous runtime, cooldown between cycles, dry-run protection
    - Rain-skip integration
    - Flow sensor water volume accounting & action audit log
    """
    def __init__(
        self,
        node_id: str = "NODE_ESP32_P01",
        moisture_threshold_pct: float = 35.0,
        max_run_time_sec: int = 1800,  # 30 minutes safety shutoff
        cooldown_sec: int = 900,       # 15 minutes cooldown
        flow_rate_liters_per_min: float = 12.0, # Estimated flow rate if flow sensor pulse absent
        pulses_per_liter: float = 450.0 # Standard YF-S201 flow sensor
    ):
        self.node_id = node_id
        self.moisture_threshold_pct = moisture_threshold_pct
        self.max_run_time_sec = max_run_time_sec
        self.cooldown_sec = cooldown_sec
        self.flow_rate_liters_per_min = flow_rate_liters_per_min
        self.pulses_per_liter = pulses_per_liter

        self.mode = "automatic" # "manual", "scheduled", "automatic"
        self.pump_state = "off"
        self.pump_start_time = 0
        self.last_stop_time = 0

        # Flow tracking
        self.flow_sensor_present = True
        self.flow_pulses = 0
        self.total_water_liters = 0.0

        # Timestamped Action Audit Log
        self.action_log: List[Dict[str, Any]] = []

    def start_pump(self, mode: str, reason: str, now: Optional[float] = None) -> Dict[str, Any]:
        curr_time = now if now is not None else time.time()

        if self.pump_state == "on":
            return {"success": False, "message": "Pump is already running."}

        # Safety Check 1: Enforce cooldown period between cycles
        if self.last_stop_time > 0 and (curr_time - self.last_stop_time) < self.cooldown_sec:
            remaining = int(self.cooldown_sec - (curr_time - self.last_stop_time))
            msg = f"PUMP REJECTED: Cooldown active ({remaining}s remaining)."
            return {"success": False, "message": msg, "cooldown_remaining_sec": remaining}

        self.pump_state = "on"
        self.pump_start_time = curr_time
        entry = {
            "timestamp": int(curr_time),
            "event": "START",
            "mode": mode,
            "reason": reason,
            "soil_moisture_pct": None,
            "water_liters": 0.0
        }
        self.action_log.append(entry)
        return {"success": True, "message": f"Pump started successfully ({reason})."}

    def stop_pump(self, reason: str, now: Optional[float] = None) -> Dict[str, Any]:
        curr_time = now if now is not None else time.time()

        if self.pump_state == "off":
            return {"success": False, "message": "Pump is already off."}

        run_duration_s = int(curr_time - self.pump_start_time)
        self.last_stop_time = curr_time
        self.pump_state = "off"

        # Calculate water volume
        if self.flow_sensor_present and self.flow_pulses > 0:
            cycle_water = self.flow_pulses / self.pulses_per_liter
            self.flow_pulses = 0
        else:
            # Fallback estimation: runtime * configured flow rate
            cycle_water = (run_duration_s / 60.0) * self.flow_rate_liters_per_min

        self.total_water_liters += cycle_water

        entry = {
            "timestamp": int(curr_time),
            "event": "STOP",
            "mode": self.mode,
            "duration_s": run_duration_s,
            "water_used_liters": round(cycle_water, 2),
            "total_water_liters": round(self.total_water_liters, 2),
            "reason": reason
        }
        self.action_log.append(entry)
        return {
            "success": True,
            "duration_s": run_duration_s,
            "water_used_liters": round(cycle_water, 2),
            "reason": reason
        }

    def check_safety_limits(self, now: Optional[float] = None) -> Optional[Dict[str, Any]]:
        """
        Evaluates run-time safety limits while pump is active.
        """
        if self.pump_state != "on":
            return None

        curr_time = now if now is not None else time.time()
        elapsed = curr_time - self.pump_start_time

        # Acceptance Check: Safety limit stops run exceeding max continuous runtime
        if elapsed >= self.max_run_time_sec:
            return self.stop_pump(reason="SAFETY_LIMIT_MAX_RUNTIME_EXCEEDED", now=curr_time)

        return None

    def check_dry_run_protection(self, elapsed_sec: float, pulses_detected: int, now: Optional[float] = None) -> Optional[Dict[str, Any]]:
        """
        Dry-Run Protection: If pump has run for >= 30 seconds but 0 flow pulses detected,
        shut off immediately to prevent pump motor burnout.
        """
        if self.pump_state == "on" and self.flow_sensor_present:
            if elapsed_sec >= 30.0 and pulses_detected == 0:
                curr_time = now if now is not None else time.time()
                return self.stop_pump(reason="SAFETY_DRY_RUN_NO_FLOW_DETECTED", now=curr_time)
        return None

    def evaluate_automatic_irrigation(
        self,
        current_moisture: float,
        rain_forecast_next_24h_mm: float = 0.0,
        rain_skip_threshold_mm: float = 10.0,
        now: Optional[float] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Evaluates the local autonomous moisture hysteresis loop with rain-skip.
        """
        curr_time = now if now is not None else time.time()

        # Check safety timeout first if pump is currently on
        safety_stop = self.check_safety_limits(now=curr_time)
        if safety_stop:
            return safety_stop

        if self.pump_state == "on":
            # Upper hysteresis band: moisture reached threshold + 5%
            if current_moisture >= (self.moisture_threshold_pct + 5.0):
                return self.stop_pump(reason="TARGET_MOISTURE_HYSTERESIS_SATISFIED", now=curr_time)
        else:
            # Pump is off. If moisture falls below threshold, evaluate trigger
            if current_moisture < self.moisture_threshold_pct:
                # Rain-skip rule: If forecast rain >= 10mm, skip automatic watering
                if rain_forecast_next_24h_mm >= rain_skip_threshold_mm:
                    entry = {
                        "timestamp": int(curr_time),
                        "event": "RAIN_SKIP",
                        "mode": "automatic",
                        "reason": f"Automatic cycle skipped: {rain_forecast_next_24h_mm:.1f} mm rain forecast in next 24h.",
                        "soil_moisture_pct": current_moisture
                    }
                    self.action_log.append(entry)
                    return {"success": False, "skipped": True, "reason": entry["reason"]}

                # Trigger pump ON
                return self.start_pump(
                    mode="automatic",
                    reason=f"Soil moisture ({current_moisture}%) dropped below threshold ({self.moisture_threshold_pct}%)",
                    now=curr_time
                )

        return None
