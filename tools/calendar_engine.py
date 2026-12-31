from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional

def evaluate_task_rescheduling(
    task: Dict[str, Any],
    weather_forecast: List[Dict[str, Any]],
    telemetry: Optional[Dict[str, Any]] = None,
    moisture_threshold_pct: float = 35.0,
    rain_threshold_mm: float = 10.0
) -> Dict[str, Any]:
    """
    Pure Python calendar rescheduling logic matching Cloud Functions and Flutter app.
    """
    result_task = dict(task)
    has_changed = False
    change_reason = None

    if task.get("status") != "pending":
        return {"updated_task": result_task, "has_changed": False}

    task_date_str = task.get("dueDate")
    task_date = datetime.strptime(task_date_str, "%Y-%m-%d").date()

    # Find forecast for task day
    forecast_day = next((f for f in weather_forecast if f["date"] == task_date_str), None)
    next_24h_rain = forecast_day.get("rain_sum_mm", 0.0) if forecast_day else 0.0

    task_type = task.get("type")

    # 1. Rain postponement for irrigation
    if task_type == "irrigation":
        if next_24h_rain >= rain_threshold_mm:
            new_date = task_date + timedelta(days=2)
            has_changed = True
            change_reason = (
                f"Irrigation moved to {new_date.strftime('%A')}: "
                f"{next_24h_rain:.1f} mm rain forecast on {task_date.strftime('%A')}."
            )
            result_task["changedFrom"] = task_date_str
            result_task["dueDate"] = new_date.strftime("%Y-%m-%d")
            result_task["changeReason"] = change_reason
            result_task["status"] = "postponed"
            return {"updated_task": result_task, "has_changed": True, "reason": change_reason}

        # Moisture adequacy deferral
        if telemetry and telemetry.get("soil_moisture_pct", 0.0) >= (moisture_threshold_pct + 8):
            new_date = task_date + timedelta(days=1)
            has_changed = True
            moist = telemetry.get("soil_moisture_pct")
            change_reason = f"Irrigation postponed: soil moisture is adequate ({moist}% vs threshold {moisture_threshold_pct}%)."
            result_task["changedFrom"] = task_date_str
            result_task["dueDate"] = new_date.strftime("%Y-%m-%d")
            result_task["changeReason"] = change_reason
            result_task["status"] = "postponed"
            return {"updated_task": result_task, "has_changed": True, "reason": change_reason}

    # 2. Spraying & Fertilizer foliar deferral (rain or high wind)
    if task_type in ["spraying", "fertilizer"]:
        wind_max = forecast_day.get("wind_max_kmh", 0.0) if forecast_day else 0.0
        if next_24h_rain >= 4.0 or wind_max >= 25.0:
            new_date = task_date + timedelta(days=1)
            has_changed = True
            change_reason = (
                f"{task_type.capitalize()} deferred to {new_date.strftime('%Y-%m-%d')}: "
                f"Adverse weather ({next_24h_rain:.1f} mm rain / wind {wind_max:.1f} km/h)."
            )
            result_task["changedFrom"] = task_date_str
            result_task["dueDate"] = new_date.strftime("%Y-%m-%d")
            result_task["changeReason"] = change_reason
            result_task["status"] = "postponed"
            return {"updated_task": result_task, "has_changed": True, "reason": change_reason}

    return {"updated_task": result_task, "has_changed": False}

def process_calendar_weather_adjustments(
    tasks: List[Dict[str, Any]],
    weather_forecast: List[Dict[str, Any]],
    telemetry: Optional[Dict[str, Any]] = None,
    moisture_threshold_pct: float = 35.0
) -> Dict[str, Any]:
    """
    Evaluates entire task list against weather and sensor conditions:
    - Postpones rain-affected irrigations and high-wind sprayings.
    - Adds protective alerts for extreme heat (>= 38C) or disease risk (humidity >= 85%).
    - Generates a change log per plot.
    """
    updated_tasks = []
    change_log = []
    new_alert_tasks = []

    for task in tasks:
        res = evaluate_task_rescheduling(
            task, weather_forecast, telemetry, moisture_threshold_pct=moisture_threshold_pct
        )
        updated_tasks.append(res["updated_task"])
        if res["has_changed"]:
            change_log.append({
                "taskId": task["id"],
                "taskTitle": task["title"],
                "changedFrom": task["dueDate"],
                "newDueDate": res["updated_task"]["dueDate"],
                "reason": res["reason"],
                "timestamp": datetime.now().isoformat()
            })

    # Weather-based In-Season Protective Alerts
    # 1. High Humidity Disease Risk
    high_humidity_days = [f for f in weather_forecast if f.get("humidity_mean_pct", 0) >= 85.0]
    if len(high_humidity_days) >= 2:
        alert_date = high_humidity_days[0]["date"]
        new_alert_tasks.append({
            "id": f"alert_disease_risk_{alert_date}",
            "type": "alert",
            "stage": "Weather Alert",
            "dueDate": alert_date,
            "title": "Disease Risk Alert: Fungal / Blight Scouting",
            "description": "High relative humidity (>=85%) forecast for consecutive days. Inspect leaf undersides for fungal spots.",
            "reason": "Prolonged high humidity creates optimal germination conditions for leaf blights.",
            "status": "pending",
            "changedFrom": None,
            "changeReason": "Triggered by multi-day high humidity weather forecast"
        })

    # 2. Heat Wave Protection
    heat_wave_days = [f for f in weather_forecast if f.get("temp_max_c", 0) >= 38.0]
    if len(heat_wave_days) >= 2:
        heat_date = heat_wave_days[0]["date"]
        new_alert_tasks.append({
            "id": f"alert_heat_stress_{heat_date}",
            "type": "alert",
            "stage": "Weather Alert",
            "dueDate": heat_date,
            "title": "Heat Stress Warning: Protective Mulch / Light Irrigation",
            "description": "Severe heat wave (>=38°C) expected. Apply light evening irrigation or straw mulch to protect root zone.",
            "reason": "Extreme heat accelerates soil moisture evaporation and causes canopy wilting.",
            "status": "pending",
            "changedFrom": None,
            "changeReason": "Triggered by multi-day heat wave forecast"
        })

    all_tasks = updated_tasks + new_alert_tasks
    all_tasks.sort(key=lambda t: t["dueDate"])

    return {
        "tasks": all_tasks,
        "change_log": change_log,
        "new_alert_tasks_count": len(new_alert_tasks)
    }
