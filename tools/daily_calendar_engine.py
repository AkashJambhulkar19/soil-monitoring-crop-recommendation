import copy
import json
import os
from datetime import datetime, date, timedelta
from typing import Dict, Any, List, Optional

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

class DailyCalendarEngine:
    """
    Daily Calendar & Notification Engine
    Generates day-by-day actionable task schedules, daily reminders,
    multilingual notification alerts (EN, HI, MR), and dynamic weather adaptation.
    """
    def __init__(self, crops_path: Optional[str] = None):
        path = crops_path or os.path.join(DATA_DIR, "crops.json")
        with open(path, "r", encoding="utf-8") as f:
            self.crops_db = json.load(f)
        self.crops = {c["id"]: c for c in self.crops_db.get("crops", [])}

    def generate_daily_schedule(
        self,
        crop_id: str,
        sowing_date_str: str,
        area_ha: float = 0.8094, # default 2 acres
        simulated_today_str: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Builds a comprehensive day-by-day calendar from sowing date to harvest.
        Categorizes tasks into: Due Today, Upcoming Reminders, Completed, and Season Roadmap.
        """
        if crop_id not in self.crops:
            crop_id = "wheat"

        crop = self.crops[crop_id]
        sowing_date = datetime.strptime(sowing_date_str, "%Y-%m-%d").date()
        
        if simulated_today_str:
            today_date = datetime.strptime(simulated_today_str, "%Y-%m-%d").date()
        else:
            today_date = date.today()

        days_since_sowing = (today_date - sowing_date).days

        # Determine current stage
        current_stage = "Pre-Sowing / Planning"
        stages = crop.get("stages", [])
        total_duration = 120
        if stages:
            total_duration = stages[-1]["end_day"]
            if days_since_sowing < 0:
                current_stage = f"Pre-Sowing (Sowing in {abs(days_since_sowing)} days)"
            else:
                for stg in stages:
                    if stg["start_day"] <= days_since_sowing <= stg["end_day"]:
                        current_stage = stg["name"]
                        break
                if days_since_sowing > total_duration:
                    current_stage = "Harvest Completed / Post-Season"

        # Base tasks list
        all_tasks = []

        # 1. Land Prep (Day -7)
        land_prep_due = sowing_date - timedelta(days=7)
        all_tasks.append({
            "task_id": f"{crop_id}_land_prep",
            "title": f"Land Preparation for {crop['name']}",
            "type": "land_prep",
            "icon": "🚜",
            "due_date": land_prep_due.strftime("%Y-%m-%d"),
            "day_offset": -7,
            "stage": "Pre-Sowing",
            "description": "Deep summer plowing followed by cross-harrowing to achieve a fine, aerated seedbed.",
            "action_required": "Prepare field and incorporate 5 tonnes/ha FYM or compost.",
            "completed": days_since_sowing >= -1,
            "reminders": {
                "en": f"Reminder: Prepare land for {crop['name']}. Ensure weed-free, level seedbed.",
                "hi": f"स्मरणपत्र: {crop.get('hindi_name', crop['name'])} के लिए खेत तैयार करें। खरपतवार हटाएं।",
                "mr": f"आठवण: {crop.get('marathi_name', crop['name'])} साठी जमीन नांगरून मशागत पूर्ण करा."
            }
        })

        # 2. Sowing & Basal Fertilizer (Day 0)
        rdf = crop.get("standard_rdf_kg_ha", {"n": 100, "p2o5": 50, "k2o": 40})
        # Basal DAP estimate: P2O5 / 0.46
        dap_kg = round((rdf.get("p2o5", 50) / 0.46) * area_ha, 1)
        urea_basal = round((rdf.get("n", 100) * 0.33 / 0.46) * area_ha, 1)
        mop_basal = round((rdf.get("k2o", 40) / 0.60) * area_ha, 1)

        all_tasks.append({
            "task_id": f"{crop_id}_sowing",
            "title": f"Sowing & Basal Fertilizer Application",
            "type": "sowing",
            "icon": "🌱",
            "due_date": sowing_date.strftime("%Y-%m-%d"),
            "day_offset": 0,
            "stage": "Sowing (Day 0)",
            "description": f"Sow certified treated seeds. Apply basal dose: {dap_kg} kg DAP, {urea_basal} kg Urea, {mop_basal} kg MOP.",
            "action_required": "Incorporate fertilizer 5 cm below seed level to prevent seed burn.",
            "completed": days_since_sowing >= 1,
            "reminders": {
                "en": f"Today: Sowing day for {crop['name']}! Apply basal DAP ({dap_kg} kg) and seeds.",
                "hi": f"आज: {crop.get('hindi_name', crop['name'])} की बुवाई का दिन! बेसल खाद डालें।",
                "mr": f"आज: {crop.get('marathi_name', crop['name'])} पेरणीचा दिवस! बेसल खत व बियाणे टाका."
            }
        })

        # 3. Growth Stages & Fertilizer / Irrigation Tasks
        sched = crop.get("fertilizer_schedule", {})
        
        # Schedule irrigation and fertilizer per stage
        for stg in stages:
            s_day = stg["start_day"]
            if s_day > 0:
                due_d = sowing_date + timedelta(days=s_day)
                is_crit = stg.get("critical_irrigation", False)
                
                # Critical Irrigation
                if is_crit or stg.get("soil_moisture_min_pct", 35) >= 40:
                    water_depth_mm = 50.0
                    total_water_liters = int(water_depth_mm * area_ha * 10000.0)
                    all_tasks.append({
                        "task_id": f"{crop_id}_irrig_day_{s_day}",
                        "title": f"Scheduled Irrigation ({stg['name']})",
                        "type": "irrigation",
                        "icon": "💧",
                        "due_date": due_d.strftime("%Y-%m-%d"),
                        "day_offset": s_day,
                        "stage": stg["name"],
                        "description": f"Apply ~50 mm irrigation ({total_water_liters:,} Litres across field) to prevent moisture deficit.",
                        "action_required": f"Irrigate to maintain minimum {stg.get('soil_moisture_min_pct', 35)}% soil moisture.",
                        "completed": days_since_sowing > s_day,
                        "water_liters": total_water_liters,
                        "reminders": {
                            "en": f"Water Reminder: Critical irrigation due for {crop['name']} at {stg['name']}.",
                            "hi": f"सिंचाई रिमाइंडर: {stg['name']} अवस्था पर पानी लगाना आवश्यक है।",
                            "mr": f"पाणी रिमाइंडर: {stg['name']} टप्प्यावर पिकाला पाणी देणे गरजेचे आहे."
                        }
                    })

        # Top Dressing Splits
        first_td_day = sched.get("first_top_dress", {}).get("days_after_sowing", 25)
        urea_td1 = round((rdf.get("n", 100) * 0.33 / 0.46) * area_ha, 1)
        td1_due = sowing_date + timedelta(days=first_td_day)
        all_tasks.append({
            "task_id": f"{crop_id}_topdress_1",
            "title": f"1st Top-Dress Urea Application ({urea_td1} kg)",
            "type": "fertilizer",
            "icon": "🧪",
            "due_date": td1_due.strftime("%Y-%m-%d"),
            "day_offset": first_td_day,
            "stage": "Active Tillering / Vegetative",
            "description": f"Broadcast {urea_td1} kg Urea evenly across moist field following irrigation.",
            "action_required": "Apply top dress in early morning or evening when wind is calm.",
            "completed": days_since_sowing > first_td_day,
            "reminders": {
                "en": f"Fertilizer Alert: Apply 1st Urea top-dressing ({urea_td1} kg) for {crop['name']}.",
                "hi": f"उर्वरक रिमाइंडर: पहली यूरिया टॉप-ड्रेसिंग ({urea_td1} किलो) का छिड़काव करें।",
                "mr": f"खत रिमाइंडर: युरियाचा पहिला हप्ता ({urea_td1} किलो) पिकाला द्या."
            }
        })

        # Weeding / Inter-cultivation Task (Day 30-35)
        weeding_day = 32
        weed_due = sowing_date + timedelta(days=weeding_day)
        all_tasks.append({
            "task_id": f"{crop_id}_weeding",
            "title": "Weed Inspection & Inter-Cultivation",
            "type": "weeding",
            "icon": "🌿",
            "due_date": weed_due.strftime("%Y-%m-%d"),
            "day_offset": weeding_day,
            "stage": "Vegetative Growth",
            "description": "Remove nutrient-competing weeds with shallow hoeing or hand weeding.",
            "action_required": "Crucial weed-free period ends around 40 DAS.",
            "completed": days_since_sowing > weeding_day,
            "reminders": {
                "en": "Weed Alert: Inspect field and perform inter-cultivation to prevent nutrient loss.",
                "hi": "निराई-गुड़ाई अलर्ट: खेत से खरपतवार निकालें ताकि फसल को पूरा पोषण मिले।",
                "mr": "खुरपणी अलर्ट: तण नियंत्रण करा व पिकाला मोकळी हवा मिळू द्या."
            }
        })

        # Pest & Disease Scouting (Day 45)
        pest_day = 45
        pest_due = sowing_date + timedelta(days=pest_day)
        all_tasks.append({
            "task_id": f"{crop_id}_scouting",
            "title": "Disease & Pest Scouting",
            "type": "scouting",
            "icon": "🔍",
            "due_date": pest_due.strftime("%Y-%m-%d"),
            "day_offset": pest_day,
            "stage": "Pre-Flowering",
            "description": "Inspect leaf undersides and stems for insect pests, aphids, or fungal spots.",
            "action_required": "Photograph symptoms with Leaf Vision Doctor if abnormal lesions appear.",
            "completed": days_since_sowing > pest_day,
            "reminders": {
                "en": "Scouting Alert: Check crop foliage for early pest infestation or blight lesions.",
                "hi": "निगरानी अलर्ट: पत्तियों के नीचे कीट या फफूंद के धब्बों की जांच करें।",
                "mr": "पाहणी अलर्ट: पानांवर कीड किंवा रोगाची लक्षणे आहेत का ते तपासा."
            }
        })

        # 2nd Top Dressing Split (Day 50-60)
        second_td_day = sched.get("second_top_dress", {}).get("days_after_sowing", 55)
        urea_td2 = round((rdf.get("n", 100) * 0.34 / 0.46) * area_ha, 1)
        td2_due = sowing_date + timedelta(days=second_td_day)
        all_tasks.append({
            "task_id": f"{crop_id}_topdress_2",
            "title": f"2nd Top-Dress Urea Application ({urea_td2} kg)",
            "type": "fertilizer",
            "icon": "🧪",
            "due_date": td2_due.strftime("%Y-%m-%d"),
            "day_offset": second_td_day,
            "stage": "Panicle / Flowering Initiation",
            "description": f"Broadcast {urea_td2} kg Urea before flowering stage begins.",
            "action_required": "Do not apply late in season to avoid delayed grain maturity.",
            "completed": days_since_sowing > second_td_day,
            "reminders": {
                "en": f"Final Fertilizer Split: Apply {urea_td2} kg Urea before flowering.",
                "hi": f"अंतिम यूरिया डोज: फूल आने से पहले {urea_td2} किलो यूरिया डालें।",
                "mr": f"शेवटचा खत हप्ता: फुलोरा येण्यापूर्वी {urea_td2} किलो युरिया टाका."
            }
        })

        # Harvest (Final day)
        harvest_day = total_duration
        harvest_due = sowing_date + timedelta(days=harvest_day)
        all_tasks.append({
            "task_id": f"{crop_id}_harvest",
            "title": f"Crop Harvesting & Threshing ({crop['name']})",
            "type": "harvest",
            "icon": "🌾",
            "due_date": harvest_due.strftime("%Y-%m-%d"),
            "day_offset": harvest_day,
            "stage": "Maturity",
            "description": "Harvest when 85% of grain heads turn golden-brown and grain moisture drops below 14%.",
            "action_required": "Dry harvested grains properly before bagging to prevent storage molds.",
            "completed": days_since_sowing > harvest_day,
            "reminders": {
                "en": f"Harvest Reminder: {crop['name']} is reaching maturity! Plan harvest labor and storage.",
                "hi": f"कटाई रिमाइंडर: {crop.get('hindi_name', crop['name'])} पककर तैयार है! कटाई की तैयारी करें।",
                "mr": f"कापणी रिमाइंडर: {crop.get('marathi_name', crop['name'])} काढणीस तयार आहे! कापणीचे नियोजन करा."
            }
        })

        # Sort tasks by due date
        all_tasks.sort(key=lambda x: x["due_date"])

        # Categorize into Today, Upcoming, and Completed
        today_str = today_date.strftime("%Y-%m-%d")
        due_today = []
        upcoming_reminders = []
        completed_tasks = []

        for t in all_tasks:
            t_due = t["due_date"]
            t_diff = (datetime.strptime(t_due, "%Y-%m-%d").date() - today_date).days
            
            t["days_until_due"] = t_diff
            
            if t["completed"]:
                completed_tasks.append(t)
            elif t_due == today_str or t_diff == 0:
                t["urgency"] = "TODAY"
                due_today.append(t)
            elif 0 < t_diff <= 7:
                t["urgency"] = "UPCOMING"
                upcoming_reminders.append(t)
            elif t_diff < 0:
                t["urgency"] = "OVERDUE"
                due_today.append(t) # Overdue items need immediate farmer attention
            else:
                t["urgency"] = "FUTURE"

        return {
            "crop_id": crop_id,
            "crop_name": crop["name"],
            "hindi_name": crop.get("hindi_name", ""),
            "marathi_name": crop.get("marathi_name", ""),
            "sowing_date": sowing_date_str,
            "today_date": today_str,
            "raw_days_after_sowing": days_since_sowing,
            "days_after_sowing": max(0, days_since_sowing),
            "current_stage": current_stage,
            "total_duration_days": total_duration,
            "summary": {
                "total_tasks": len(all_tasks),
                "due_today_count": len(due_today),
                "upcoming_reminders_count": len(upcoming_reminders),
                "completed_count": len(completed_tasks)
            },
            "due_today": due_today,
            "upcoming_reminders": upcoming_reminders,
            "completed_tasks": completed_tasks,
            "all_tasks": all_tasks
        }

    def simulate_weather_reschedule(
        self,
        schedule: Dict[str, Any],
        forecast_rain_mm: float,
        current_moisture_pct: float
    ) -> Dict[str, Any]:
        """
        Dynamically reschedules irrigation tasks based on forecasted rain or high soil moisture.
        Emits high-priority farmer notification reminders.
        """
        updated_schedule = copy.deepcopy(schedule)
        rescheduled_events = []

        for task in updated_schedule.get("all_tasks", []):
            if task["type"] == "irrigation" and not task["completed"]:
                # If rain >= 10 mm is forecast, postpone irrigation by 2 days
                if forecast_rain_mm >= 10.0:
                    old_date_str = task["due_date"]
                    old_date = datetime.strptime(old_date_str, "%Y-%m-%d").date()
                    new_date = old_date + timedelta(days=2)
                    
                    task["due_date"] = new_date.strftime("%Y-%m-%d")
                    task["postponed"] = True
                    task["reschedule_reason"] = f"Postponed 2 days: {forecast_rain_mm:.1f} mm rain forecast."
                    
                    alert_en = f"Weather Update: Irrigation postponed from {old_date_str} to {task['due_date']} due to {forecast_rain_mm:.1f} mm predicted rainfall. Save water and prevent root hypoxia!"
                    alert_hi = f"मौसम अपडेट: {forecast_rain_mm:.1f} मिमी बारिश के पूर्वानुमान के कारण सिंचाई 2 दिन के लिए टाल दी गई है। पानी बचाएं!"
                    alert_mr = f"हवामान अपडेट: {forecast_rain_mm:.1f} मिमी पावसाचा अंदाज असल्याने पाणी देणे २ दिवस पुढे ढकलले आहे. पाणी वाचवा!"
                    
                    rescheduled_events.append({
                        "task_id": task["task_id"],
                        "old_date": old_date_str,
                        "new_date": task["due_date"],
                        "reason": task["reschedule_reason"],
                        "notifications": {
                            "en": alert_en,
                            "hi": alert_hi,
                            "mr": alert_mr
                        }
                    })

        return {
            "has_rescheduled": len(rescheduled_events) > 0,
            "rescheduled_count": len(rescheduled_events),
            "events": rescheduled_events,
            "schedule": updated_schedule
        }
