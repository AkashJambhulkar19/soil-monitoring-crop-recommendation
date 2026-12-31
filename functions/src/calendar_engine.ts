/**
 * Pure Calendar Rescheduling Engine
 * Evaluates tasks against weather forecasts and soil sensor telemetry.
 * All logic is deterministic and unit-testable.
 */

export interface FarmTask {
  id: string;
  type: "sowing" | "irrigation" | "fertilizer" | "spraying" | "weeding" | "harvest";
  title: string;
  dueDate: string; // ISO Date YYYY-MM-DD
  status: "pending" | "completed" | "postponed" | "skipped";
  reason: string;
  quantity?: number;
  unit?: string;
  changedFrom?: string;
  changeReason?: string;
}

export interface WeatherDay {
  date: string; // YYYY-MM-DD
  rain_sum_mm: number;
  temp_max_c: number;
  temp_min_c: number;
  humidity_mean_pct: number;
  wind_max_kmh: number;
}

export interface SensorTelemetry {
  soil_moisture_pct: number;
  soil_temp_c?: number;
  air_temp_c?: number;
  humidity_pct?: number;
}

export interface RescheduleResult {
  updatedTask: FarmTask;
  hasChanged: boolean;
  changeReason: string | null;
  newAlerts: string[];
}

/**
 * Reschedules a task based on forecast and sensor readings.
 */
export function evaluateTaskRescheduling(
  task: FarmTask,
  forecast: WeatherDay[],
  telemetry?: SensorTelemetry,
  moistureThresholdPct: number = 35,
  rainPostponeThresholdMm: number = 10.0
): RescheduleResult {
  const result: RescheduleResult = {
    updatedTask: { ...task },
    hasChanged: false,
    changeReason: null,
    newAlerts: [],
  };

  // Only pending tasks can be rescheduled
  if (task.status !== "pending") {
    return result;
  }

  // Find weather forecast matching task due date
  const forecastForDay = forecast.find((f) => f.date === task.dueDate);
  const next24hRain = forecastForDay ? forecastForDay.rain_sum_mm : 0;

  // 1. Rain-skip / postpone rule for Irrigation
  if (task.type === "irrigation") {
    if (next24hRain >= rainPostponeThresholdMm) {
      const oldDate = task.dueDate;
      const targetDate = new Date(oldDate);
      targetDate.setDate(targetDate.getDate() + 2); // Shift by 2 days
      const newDueDate = targetDate.toISOString().split("T")[0];

      result.hasChanged = true;
      result.changeReason = `Irrigation moved to ${newDueDate}: ${next24hRain.toFixed(1)} mm rain forecast on ${oldDate}.`;
      result.updatedTask.changedFrom = oldDate;
      result.updatedTask.dueDate = newDueDate;
      result.updatedTask.changeReason = result.changeReason;
      result.newAlerts.push(result.changeReason);
      return result;
    }

    // Moisture-based deferral if field is already saturated
    if (telemetry && telemetry.soil_moisture_pct >= (moistureThresholdPct + 8)) {
      const oldDate = task.dueDate;
      const targetDate = new Date(oldDate);
      targetDate.setDate(targetDate.getDate() + 1);
      const newDueDate = targetDate.toISOString().split("T")[0];

      result.hasChanged = true;
      result.changeReason = `Irrigation postponed: current soil moisture is adequate (${telemetry.soil_moisture_pct}% vs threshold ${moistureThresholdPct}%).`;
      result.updatedTask.changedFrom = oldDate;
      result.updatedTask.dueDate = newDueDate;
      result.updatedTask.changeReason = result.changeReason;
      result.newAlerts.push(result.changeReason);
      return result;
    }
  }

  // 2. Rain & Wind rule for Pesticide / Fertilizer Foliar Spraying
  if (task.type === "spraying") {
    if (next24hRain >= 4.0 || (forecastForDay && forecastForDay.wind_max_kmh >= 25)) {
      const oldDate = task.dueDate;
      const targetDate = new Date(oldDate);
      targetDate.setDate(targetDate.getDate() + 1);
      const newDueDate = targetDate.toISOString().split("T")[0];

      result.hasChanged = true;
      result.changeReason = `Spraying deferred to ${newDueDate}: Adverse weather (${next24hRain.toFixed(1)} mm rain / high wind).`;
      result.updatedTask.changedFrom = oldDate;
      result.updatedTask.dueDate = newDueDate;
      result.updatedTask.changeReason = result.changeReason;
      result.newAlerts.push(result.changeReason);
      return result;
    }
  }

  return result;
}
