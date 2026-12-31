import json
import os
import subprocess
import sys
from datetime import date, timedelta

import pydeck as pdk
import streamlit as st
from PIL import Image

try:
    from streamlit_js_eval import get_geolocation
    HAS_LIVE_GPS = True
except Exception:
    get_geolocation = None
    HAS_LIVE_GPS = False

# Ensure project root is importable
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from tools.crop_recommendation_engine import CropRecommendationEngine
from tools.daily_calendar_engine import DailyCalendarEngine
from tools.disease_diagnostic_engine import DiseaseDiagnosticEngine
from tools.disease_risk_engine import DiseaseRiskEngine
from tools.fertilizer_engine import FertilizerEngine
from tools.farm_registry import load_registered_farms, save_registered_farm
from tools.gap_analysis_engine import GapAnalysisEngine
from tools.india_geo_engine import IndiaGeoEngine
from tools.irrigation_controller import IrrigationController
from tools.location_analysis_engine import LocationAnalysisEngine
from tools.moisture_engine import MoistureEngine
from tools.unit_engine import convert_from_hectares, convert_to_hectares

st.set_page_config(
    page_title="KrishiMitra AI: Smart Soil & Crop Advisory",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Clean & Accessible Styling (explicit dark text on light cards for light/dark theme safety)
st.markdown(
    """
<style>
    .main-header { font-size: 2.1rem; color: #1B5E20; font-weight: 700; margin-bottom: 2px; }
    .sub-header { color: #33691E; font-size: 1.0rem; margin-bottom: 12px; }
    .clean-card {
        background-color: #FFFFFF;
        color: #212121;
        border: 1.5px solid #E0E0E0;
        padding: 18px;
        border-radius: 12px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.04);
        margin-bottom: 14px;
    }
    .suggestion-box {
        background-color: #F1F8E9;
        color: #1B5E20;
        border: 1px solid #C5E1A5;
        border-radius: 8px;
        padding: 10px 14px;
        font-size: 0.94rem;
    }
    .today-card {
        background-color: #FFEBEE;
        color: #212121;
        border: 1.5px solid #EF9A9A;
        border-left: 6px solid #C62828;
        padding: 16px;
        border-radius: 10px;
        margin-bottom: 10px;
    }
    .overdue-card {
        background-color: #FFF8E1;
        color: #212121;
        border: 1.5px solid #FFE082;
        border-left: 6px solid #EF6C00;
        padding: 16px;
        border-radius: 10px;
        margin-bottom: 10px;
    }
    .upcoming-card {
        background-color: #FFFDE7;
        color: #212121;
        border: 1px solid #FFF59D;
        border-left: 5px solid #F9A825;
        padding: 12px 16px;
        border-radius: 8px;
        margin-bottom: 8px;
    }
    .completed-card {
        background-color: #E8F5E9;
        color: #1B5E20;
        border: 1.5px solid #A5D6A7;
        border-left: 6px solid #2E7D32;
        padding: 14px 16px;
        border-radius: 10px;
        margin-bottom: 10px;
    }
    .hero-badge-green { background-color: #E8F5E9; color: #1B5E20; padding: 6px 14px; border-radius: 20px; font-weight: 600; font-size: 0.95rem; display: inline-block; }
    .hero-badge-amber { background-color: #FFF8E1; color: #8D6E00; padding: 6px 14px; border-radius: 20px; font-weight: 600; font-size: 0.95rem; display: inline-block; }
    .hero-badge-orange { background-color: #FFF3E0; color: #E65100; padding: 6px 14px; border-radius: 20px; font-weight: 600; font-size: 0.95rem; display: inline-block; }
    .hero-badge-red { background-color: #FFEBEE; color: #C62828; padding: 6px 14px; border-radius: 20px; font-weight: 600; font-size: 0.95rem; display: inline-block; }
    .fert-bag {
        background-color: #F1F8E9;
        color: #212121;
        border: 2px solid #81C784;
        padding: 16px;
        border-radius: 10px;
        text-align: center;
        height: 100%;
    }
    .disclaimer-text { color: #757575; font-size: 0.85rem; font-style: italic; }
</style>
""",
    unsafe_allow_html=True,
)

# Clean Top Header
st.markdown('<div class="main-header">🌾 KrishiMitra AI: Smart Farming Advisory</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Actionable soil, crop & irrigation guidance — focused on Maharashtra smallholder farmers</div>', unsafe_allow_html=True)

# Navigation
menu = st.sidebar.radio(
    "Menu",
    [
        "📋 Farmer Profile & Land",
        "🌱 Mode A: What to Plant? (Crop Advice)",
        "⚖️ Mode B: Fertilizer & Soil Health",
        "💧 Soil Moisture & Watering Guide",
        "📅 Daily Calendar & Reminders",
        "🔬 Plant Disease Doctor",
        "📡 ESP32 Smart Device Status",
        "🧪 System Test & Verification",
    ],
)


# Load Knowledge Base Data using absolute paths
@st.cache_data
def load_data():
    data_dir = os.path.join(BASE_DIR, "data")
    with open(os.path.join(data_dir, "crops.json"), "r", encoding="utf-8") as f:
        crops_data = json.load(f)
    with open(os.path.join(data_dir, "fertilizers.json"), "r", encoding="utf-8") as f:
        fert_data = json.load(f)
    with open(os.path.join(data_dir, "units.json"), "r", encoding="utf-8") as f:
        units_data = json.load(f)
    with open(os.path.join(data_dir, "diseases.json"), "r", encoding="utf-8") as f:
        disease_data = json.load(f)
    with open(os.path.join(data_dir, "moisture_guide.json"), "r", encoding="utf-8") as f:
        moisture_data = json.load(f)
    with open(os.path.join(data_dir, "maharashtra_regions.json"), "r", encoding="utf-8") as f:
        mh_regions_data = json.load(f)
    return crops_data, fert_data, units_data, disease_data, moisture_data, mh_regions_data


crops_db, fert_db, units_db, disease_db, moisture_db, mh_regions_db = load_data()
MH_REGIONS = mh_regions_db["regions"]

# Location Analysis Engine (34 Maharashtra districts + 5-yr Open-Meteo history)
@st.cache_resource
def get_location_engine():
    return LocationAnalysisEngine()

loc_engine = get_location_engine()


@st.cache_resource
def get_india_geo_engine():
    return IndiaGeoEngine()


geo_engine = get_india_geo_engine()


def state_name_to_key(state_name: str) -> str:
    s = (state_name or "").strip().lower()
    if "maharashtra" in s:
        return "maharashtra"
    for k in units_db["bigha_by_state"].keys():
        if k != "default" and k.replace("_", " ") in s:
            return k
    return "default"


def render_farm_map(lat: float, lon: float, label: str = "Your Land", zoom: int = 12):
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=[{"lat": float(lat), "lon": float(lon), "name": label}],
        get_position="[lon, lat]",
        get_fill_color="[27, 94, 32, 230]",
        get_line_color="[255, 255, 255, 255]",
        line_width_min_pixels=2,
        get_radius=max(120, int(2500 / max(1, (zoom - 6)))),
        radius_min_pixels=8,
        radius_max_pixels=20,
        pickable=True,
    )
    view = pdk.ViewState(latitude=float(lat), longitude=float(lon), zoom=zoom, pitch=0)
    st.pydeck_chart(
        pdk.Deck(
            map_style=None,
            initial_view_state=view,
            layers=[layer],
            tooltip={"text": "{name}\nLat: {lat}\nLon: {lon}"},
        ),
        height=300,
    )

SOIL_TEXTURE_OPTIONS = {
    "loam": "Loam (Normal balanced field soil)",
    "clay": "Clay / Black Cotton Soil (Heavy Vertisol)",
    "clay_loam": "Clay Loam (Moderately heavy soil)",
    "sandy_loam": "Sandy Loam (Light / Lateritic coastal soil)",
    "silt_loam": "Silt Loam (Smooth, high water holding)",
    "sand": "Sand (Coarse, drains very fast)",
}
IRRIGATION_OPTIONS = [
    "Medium / Rainfed Canal (~650 mm)",
    "High / Assured Tube Well / River (~1000 mm)",
    "Low / Dryland / Limited Water (~380 mm)",
]

# Session state initialization (persisted across page navigation)
if "farmer_profile" not in st.session_state:
    default_ha = convert_to_hectares(2.0, "acre", "maharashtra")
    default_dist_prof = loc_engine.get_district_profile("Nashik") or {}
    st.session_state.farmer_profile = {
        "farm_id": "",
        "name": "Ramesh Patil",
        "customer_email": "",
        "state_key": "maharashtra",
        "mh_region": "north_maharashtra",
        "district": "Nashik",
        "taluka": "Nashik",
        "village": "Nashik",
        "gat_no": "",
        "lat": float(default_dist_prof.get("lat", 19.9975)),
        "lon": float(default_dist_prof.get("lon", 73.7898)),
        "unit_type": "acre",
        "raw_area": 2.0,
        "area_ha": default_ha,
        "area_acres": convert_from_hectares(default_ha, "acre", "maharashtra"),
        "soil_texture_key": default_dist_prof.get("soil_texture_key", "loam"),
        "irrigation_source": "Medium / Rainfed Canal (~650 mm)",
        "previous_crop": "none",
        "locked": False,
        "live_weather_override": None,
    }

# Compact Active Farm Summary in Sidebar
_prof = st.session_state.farmer_profile
_gunthas = convert_from_hectares(_prof["area_ha"], "guntha", _prof["state_key"])
_loc_label = (
    f"{_prof['district']} ({MH_REGIONS[_prof['mh_region']]['short_name']})"
    if _prof["state_key"] == "maharashtra" and _prof.get("mh_region") in MH_REGIONS
    else units_db["bigha_by_state"].get(_prof["state_key"], {}).get("state_name", _prof["state_key"].replace("_", " ").title())
)
_lock_badge = "🔒 Fixed" if _prof.get("locked") else "✏️ Draft"
st.sidebar.markdown("---")
st.sidebar.markdown(
    f"**📍 Active Farm ({_lock_badge})**\n\n"
    f"👤 {_prof['name']}\n\n"
    f"🗺️ {_loc_label}\n\n"
    f"🌐 `{_prof.get('lat', 0):.3f}, {_prof.get('lon', 0):.3f}`\n\n"
    f"🌾 {_prof['area_acres']:.2f} ac ({_gunthas:.0f} Guntha)"
)
if "completed_task_ids" not in st.session_state:
    st.session_state.completed_task_ids = set()
if "custom_reminders" not in st.session_state:
    st.session_state.custom_reminders = []
if "device_controller" not in st.session_state:
    st.session_state.device_controller = IrrigationController(
        node_id="NODE_ESP32_P01",
        moisture_threshold_pct=35.0,
        max_run_time_sec=1800,
        cooldown_sec=0,  # demo UI allows immediate manual testing; firmware enforces 15-min cooldown
    )
if "sensor_snapshot" not in st.session_state:
    st.session_state.sensor_snapshot = {
        "moisture_pct": 24.5,
        "soil_temp_c": 23.4,
        "humidity_pct": 68.0,
        "soil_texture": "loam",
    }
if "last_test_output" not in st.session_state:
    st.session_state.last_test_output = None


def analyze_leaf_image_heuristic(img: Image.Image) -> dict:
    """
    Transparent RGB heuristic check for leaf photos when no trained CNN weights
    (.tflite / .h5) are present in ml/disease_model/.
    Clearly labeled as a preliminary visual estimate — NOT a trained ML classifier.
    """
    rgb_img = img.convert("RGB").resize((128, 128))
    pixels = list(rgb_img.getdata())
    total = max(1, len(pixels))

    green_count = 0
    yellow_count = 0
    brown_dark_count = 0
    bright_bg_count = 0

    for r, g, b in pixels:
        if r > 220 and g > 220 and b > 220:
            bright_bg_count += 1
        elif g > r * 1.12 and g > b * 1.12 and g > 50:
            green_count += 1
        elif r > 140 and g > 120 and b < 110 and abs(r - g) < 55:
            yellow_count += 1
        elif r > 55 and g > 30 and r > g and b < 90 and (r + g + b) < 380:
            brown_dark_count += 1

    leaf_pixels = max(1, green_count + yellow_count + brown_dark_count)
    leaf_coverage_pct = round((leaf_pixels / total) * 100.0, 1)
    green_pct = round((green_count / leaf_pixels) * 100.0, 1)
    yellow_pct = round((yellow_count / leaf_pixels) * 100.0, 1)
    brown_pct = round((brown_dark_count / leaf_pixels) * 100.0, 1)

    return {
        "leaf_coverage_pct": leaf_coverage_pct,
        "green_pct": green_pct,
        "yellow_pct": yellow_pct,
        "brown_pct": brown_pct,
        "background_pct": round((bright_bg_count / total) * 100.0, 1),
    }


def show_kvk_disclaimer():
    st.markdown("---")
    st.caption(
        "ℹ️ **Advisory Notice:** All recommendations are estimates for educational and planning purposes. "
        "Confirm final fertilizer and disease treatments with your local Krishi Vigyan Kendra (KVK) or agricultural extension officer."
    )


# -------------------------------------------------------------
# Module 1: Farm Registration & Fixed Land Setup (Login Details)
# -------------------------------------------------------------
if menu == "📋 Farmer Profile & Land":
    st.subheader("Farm Registration & Fixed Land Profile")
    st.write(
        "Enter your **exact fixed land location** once using **Live GPS** or the **official India LGD directory** "
        "(all **36 States/UTs**, **763 Districts**, **6,921 Talukas**, **662,269 Villages**, and **4,814 Cities/Towns**). "
        "This drives **5-year historical weather comparison**, **district soil analysis**, **traditional crops**, and **customer sorting**."
    )

    profile = st.session_state.farmer_profile
    is_locked = bool(profile.get("locked", False))
    unit_options = ["acre", "guntha", "hectare", "bigha"]
    crop_id_options = ["none"] + [c["id"] for c in crops_db["crops"]]
    crop_label_map = {"none": "None / First Crop / Fallow"}
    for c in crops_db["crops"]:
        crop_label_map[c["id"]] = f"{c['name']} ({c.get('hindi_name', '')})"

    if is_locked:
        st.success(
            f"🔒 **Land Profile Locked & Active** for **{profile['name']}** — "
            f"**{profile.get('village') or profile['district']}, {profile['district']}** (`{profile['lat']:.4f}, {profile['lon']:.4f}`) · "
            f"All crop, soil, moisture, and calendar analyses are anchored to this fixed land."
        )
        if st.button("✏️ Unlock & Edit Land Details"):
            st.session_state.farmer_profile["locked"] = False
            st.rerun()

    # Live GPS Location Detection Bar (only runs when user toggles ON)
    if not is_locked:
        with st.container():
            gps_c1, gps_c2 = st.columns([2, 3])
            with gps_c1:
                use_live_gps = st.checkbox(
                    "🛰️ Detect My Live GPS Location (Browser)",
                    value=False,
                    help="Uses your phone/laptop GPS to capture exact latitude & longitude and auto-fill nearest village/district.",
                )
            with gps_c2:
                if use_live_gps and HAS_LIVE_GPS:
                    gps_data = get_geolocation(component_key="farm_live_gps")
                    if gps_data and isinstance(gps_data, dict) and "coords" in gps_data:
                        coords = gps_data["coords"]
                        g_lat = float(coords["latitude"])
                        g_lon = float(coords["longitude"])
                        g_acc = coords.get("accuracy")
                        gps_sig = f"{g_lat:.5f},{g_lon:.5f}"
                        if st.session_state.get("_last_applied_gps") != gps_sig:
                            st.session_state["_last_applied_gps"] = gps_sig
                            st.session_state.farmer_profile["lat"] = g_lat
                            st.session_state.farmer_profile["lon"] = g_lon
                            st.session_state.farmer_profile["live_weather_override"] = None
                            st.session_state.farmer_profile["gps_accuracy_m"] = g_acc
                            rev = geo_engine.reverse_geocode(g_lat, g_lon)
                            if rev:
                                st.session_state.farmer_profile["gps_address"] = rev.get("display_name", "")
                                if rev.get("state"):
                                    st.session_state.farmer_profile["state_name"] = rev["state"]
                                    st.session_state.farmer_profile["state_key"] = state_name_to_key(rev["state"])
                                if rev.get("district"):
                                    st.session_state.farmer_profile["district_lgd_name"] = rev["district"]
                                    st.session_state.farmer_profile["district"] = geo_engine.resolve_maharashtra_district_key(rev["district"])
                                if rev.get("subdistrict"):
                                    st.session_state.farmer_profile["taluka"] = rev["subdistrict"]
                                if rev.get("village"):
                                    st.session_state.farmer_profile["village"] = rev["village"]
                            elif st.session_state.farmer_profile.get("state_key") == "maharashtra":
                                nearest = loc_engine.find_nearest_district(g_lat, g_lon)
                                if nearest:
                                    st.session_state.farmer_profile["district"] = nearest["district"]
                                    st.session_state.farmer_profile["mh_region"] = nearest["division"]
                                    st.session_state.farmer_profile["soil_texture_key"] = nearest["soil_texture_key"]
                            st.toast(f"Live GPS detected: {g_lat:.5f}, {g_lon:.5f}", icon="🛰️")
                            st.rerun()
                        acc_txt = f" (±{g_acc:.0f} m accuracy)" if g_acc else ""
                        st.success(f"🛰️ Live GPS active: `{g_lat:.5f}, {g_lon:.5f}`{acc_txt}")
                    else:
                        st.info("Waiting for browser GPS permission... (Allow location access in the browser popup.)")
                elif use_live_gps and not HAS_LIVE_GPS:
                    st.warning("`streamlit-js-eval` is not installed. Enter coordinates or click **Pinpoint Selected Place** below.")
                elif profile.get("gps_address"):
                    st.caption(f"Last detected address: {profile['gps_address']}")

    all_states = geo_engine.list_states()
    state_name_list = [s["name"] for s in all_states]
    state_code_map = {s["name"]: s["code"] for s in all_states}

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 👤 Customer & Official India Location (LGD)")
        farmer_name = st.text_input("Full Name *", value=profile["name"], disabled=is_locked)
        customer_email = st.text_input(
            "Email / Customer ID (Optional — for record sorting)",
            value=profile.get("customer_email", ""),
            disabled=is_locked,
            placeholder="e.g., ramesh.patil@example.com or MH-NSK-001",
        )

        # State selector (all 36 official LGD States & UTs, Maharashtra pinned first!)
        cur_state_name = profile.get("state_name", "Maharashtra")
        if cur_state_name not in state_name_list and state_name_list:
            matched_st = geo_engine.find_state_by_name(cur_state_name)
            cur_state_name = matched_st["name"] if matched_st else state_name_list[0]

        if state_name_list:
            s_idx = state_name_list.index(cur_state_name) if cur_state_name in state_name_list else 0
            selected_state_name = st.selectbox("State / UT * (All 36)", state_name_list, index=s_idx, disabled=is_locked)
            selected_state_code = state_code_map[selected_state_name]
            state_key = state_name_to_key(selected_state_name)
        else:
            selected_state_name = "Maharashtra"
            selected_state_code = 27
            state_key = "maharashtra"

        # District selector (all 763 official LGD districts!)
        lgd_districts = geo_engine.list_districts(selected_state_code)
        lgd_dist_names = [d["name"] for d in lgd_districts]
        lgd_dist_codes = {d["name"]: d["code"] for d in lgd_districts}

        cur_dist_raw = profile.get("district_lgd_name") or profile.get("district", "Nashik")
        matched_d = geo_engine.find_district_by_name(selected_state_code, cur_dist_raw)
        cur_dist_lgd = matched_d["name"] if matched_d else (lgd_dist_names[0] if lgd_dist_names else cur_dist_raw)

        if lgd_dist_names:
            d_idx = lgd_dist_names.index(cur_dist_lgd) if cur_dist_lgd in lgd_dist_names else 0
            selected_dist_lgd = st.selectbox(
                f"District * ({len(lgd_dist_names)} in {selected_state_name})",
                lgd_dist_names,
                index=d_idx,
                disabled=is_locked,
            )
            selected_dist_code = lgd_dist_codes[selected_dist_lgd]
        else:
            selected_dist_lgd = st.text_input("District *", value=cur_dist_raw, disabled=is_locked)
            selected_dist_code = None

        # Canonical district name (handles Maharashtra renamed districts e.g. Aurangabad -> Chhatrapati Sambhajinagar)
        district = (
            geo_engine.resolve_maharashtra_district_key(selected_dist_lgd)
            if state_key == "maharashtra"
            else selected_dist_lgd
        )
        dist_prof = loc_engine.get_district_profile(district) if state_key == "maharashtra" else None
        mh_region = dist_prof["division"] if dist_prof else profile.get("mh_region", "north_maharashtra")

        # Rural (Taluka -> Village) vs Urban (City / Town) selector
        place_type_opts = ["Village (Taluka → Gram)", "City / Town (Urban Local Body)"]
        cur_ptype = profile.get("place_type", place_type_opts[0])
        pt_idx = place_type_opts.index(cur_ptype) if cur_ptype in place_type_opts else 0
        place_type = st.radio("Area Type", place_type_opts, index=pt_idx, horizontal=True, disabled=is_locked)

        taluka = profile.get("taluka", "")
        village = profile.get("village", "")
        if "Village" in place_type and selected_dist_code is not None:
            subdists = geo_engine.list_subdistricts(selected_dist_code)
            sd_names = [sd["name"] for sd in subdists]
            sd_codes = {sd["name"]: sd["code"] for sd in subdists}
            if sd_names:
                t_idx = next((i for i, n in enumerate(sd_names) if n.lower() == (taluka or "").lower()), 0)
                taluka = st.selectbox(
                    f"Taluka / Tehsil / Sub-District * ({len(sd_names)} in {selected_dist_lgd})",
                    sd_names,
                    index=t_idx,
                    disabled=is_locked,
                )
                sd_code = sd_codes[taluka]
                vills = geo_engine.list_villages(sd_code)
                if vills:
                    v_labels = [
                        f"{v['name']} ({v['local_name']})" if v.get("local_name") else v["name"]
                        for v in vills
                    ]
                    v_names = [v["name"] for v in vills]
                    v_idx = next((i for i, n in enumerate(v_names) if n.lower() == (village or "").lower()), 0)
                    sel_v_idx = st.selectbox(
                        f"Village / Gram * ({len(vills)} in {taluka})",
                        range(len(v_names)),
                        index=v_idx,
                        format_func=lambda i: v_labels[i],
                        disabled=is_locked,
                    )
                    village = v_names[sel_v_idx]
                else:
                    village = st.text_input("Village / Gram *", value=village, disabled=is_locked)
            else:
                taluka = st.text_input("Taluka / Tehsil *", value=taluka, disabled=is_locked)
                village = st.text_input("Village / Gram *", value=village, disabled=is_locked)
        else:
            ulbs = geo_engine.list_urban_bodies(selected_state_code)
            if ulbs:
                u_labels = [
                    f"{u['name']} ({u['local_name']})" if u.get("local_name") else u["name"]
                    for u in ulbs
                ]
                u_names = [u["name"] for u in ulbs]
                u_idx = next(
                    (i for i, n in enumerate(u_names) if n.lower() in {(village or "").lower(), selected_dist_lgd.lower()}),
                    0,
                )
                sel_u_idx = st.selectbox(
                    f"City / Town / Municipality * ({len(ulbs)} in {selected_state_name})",
                    range(len(u_names)),
                    index=u_idx,
                    format_func=lambda i: u_labels[i],
                    disabled=is_locked,
                )
                village = u_names[sel_u_idx]
                taluka = selected_dist_lgd
            else:
                village = st.text_input("City / Town *", value=village, disabled=is_locked)
                taluka = selected_dist_lgd

        gat_no = st.text_input(
            "7/12 Survey / Gat Number (Optional)",
            value=profile.get("gat_no", ""),
            disabled=is_locked,
            placeholder="e.g., Gat No. 142/2",
        )

        # Auto-sync coords & soil suggestion when district changes while unlocked
        prev_dist = profile.get("district")
        if (not is_locked) and dist_prof and district != prev_dist:
            default_lat = float(dist_prof["lat"])
            default_lon = float(dist_prof["lon"])
            default_tex = dist_prof["soil_texture_key"]
            live_override = None
        else:
            default_lat = float(profile.get("lat", dist_prof["lat"] if dist_prof else 19.9975))
            default_lon = float(profile.get("lon", dist_prof["lon"] if dist_prof else 73.7898))
            default_tex = profile.get("soil_texture_key", dist_prof["soil_texture_key"] if dist_prof else "loam")
            live_override = profile.get("live_weather_override")

        gc1, gc2 = st.columns(2)
        with gc1:
            lat = st.number_input("GPS Latitude", 6.0, 38.0, default_lat, format="%.5f", disabled=is_locked)
        with gc2:
            lon = st.number_input("GPS Longitude", 67.0, 98.0, default_lon, format="%.5f", disabled=is_locked)

        if not is_locked:
            if st.button("📍 Pinpoint Exact Village / Town Coordinates", use_container_width=True):
                q = f"{village}, {taluka}, {selected_dist_lgd}, {selected_state_name}"
                with st.spinner(f"Searching coordinates for {q}..."):
                    hit = geo_engine.geocode_place(q)
                    if hit is None:
                        hit = geo_engine.geocode_place(f"{taluka}, {selected_dist_lgd}, {selected_state_name}")
                    if hit:
                        st.session_state.farmer_profile["lat"] = hit[0]
                        st.session_state.farmer_profile["lon"] = hit[1]
                        st.session_state.farmer_profile["gps_address"] = hit[2]
                        st.session_state.farmer_profile["live_weather_override"] = None
                        st.toast(f"Pinpointed: {hit[0]:.5f}, {hit[1]:.5f}", icon="📍")
                        st.rerun()
                    else:
                        st.warning("Could not resolve exact coordinates online right now (offline or rate limit). You can type exact GPS or use Live GPS.")

    with col2:
        st.markdown("#### 🗺️ Exact Land Map Preview")
        render_farm_map(
            lat,
            lon,
            label=f"{village or taluka}, {district}" + (f" ({gat_no})" if gat_no else ""),
            zoom=12 if (village and village.lower() != district.lower()) else 9,
        )

        st.markdown("#### 🌾 Fixed Land Characteristics")
        unit_idx = unit_options.index(profile["unit_type"]) if profile["unit_type"] in unit_options else 0
        unit_type = st.selectbox(
            "Land Unit *",
            unit_options,
            index=unit_idx,
            format_func=lambda u: "Guntha (गुंठा — MH 7/12)" if u == "guntha" else u.title(),
            disabled=is_locked,
        )
        raw_area = st.number_input(
            "Total Land Size *",
            min_value=0.1,
            max_value=200.0,
            value=float(profile["raw_area"]),
            step=0.5,
            disabled=is_locked,
        )

        ha = convert_to_hectares(raw_area, unit_type, state_key)
        acres = convert_from_hectares(ha, "acre", state_key)
        gunthas = convert_from_hectares(ha, "guntha", state_key)

        if state_key == "maharashtra":
            st.info(
                f"🌾 **Normalized Land Size:** `{raw_area} {unit_type.title()}` = "
                f"**{ha:.2f} ha** · **{acres:.2f} Acres** · **{gunthas:.0f} Gunthas**"
            )
            st.caption("7/12 (Satbara) Standard: 40 Gunthas = 1 Acre · 1 Hectare ≈ 2.47 Acres.")
        else:
            st.info(f"🌾 **Normalized Land Size:** `{raw_area} {unit_type.title()}` = **{ha:.2f} ha** / **{acres:.2f} Acres**")

        tex_keys_list = list(SOIL_TEXTURE_OPTIONS.keys())
        tex_idx = tex_keys_list.index(default_tex) if default_tex in tex_keys_list else 0
        soil_texture_key = st.selectbox(
            "Primary Soil Type on This Land *",
            tex_keys_list,
            index=tex_idx,
            format_func=lambda k: SOIL_TEXTURE_OPTIONS[k],
            disabled=is_locked,
            help="Auto-suggested from your Maharashtra district; change only if your actual plot differs.",
        )

        irr_val = profile.get("irrigation_source", IRRIGATION_OPTIONS[0])
        irr_idx = IRRIGATION_OPTIONS.index(irr_val) if irr_val in IRRIGATION_OPTIONS else 0
        irrigation_source = st.selectbox(
            "Water / Irrigation Source *",
            IRRIGATION_OPTIONS,
            index=irr_idx,
            disabled=is_locked,
        )

        prev_c = profile.get("previous_crop", "none")
        prev_idx = crop_id_options.index(prev_c) if prev_c in crop_id_options else 0
        previous_crop = st.selectbox(
            "Previous Season Crop (for rotation check)",
            crop_id_options,
            index=prev_idx,
            format_func=lambda cid: crop_label_map.get(cid, cid.title()),
            disabled=is_locked,
        )

        if not is_locked:
            if st.button("🔒 Save & Lock Fixed Land Profile", type="primary", width="stretch"):
                updated = {
                    "farm_id": profile.get("farm_id", ""),
                    "name": farmer_name.strip() or "Farmer",
                    "customer_email": customer_email.strip(),
                    "state_key": state_key,
                    "state_name": selected_state_name,
                    "mh_region": mh_region,
                    "district": district,
                    "district_lgd_name": selected_dist_lgd,
                    "place_type": place_type,
                    "taluka": (taluka or district).strip(),
                    "village": (village or district).strip(),
                    "gat_no": gat_no.strip(),
                    "lat": float(lat),
                    "lon": float(lon),
                    "gps_address": profile.get("gps_address", ""),
                    "unit_type": unit_type,
                    "raw_area": float(raw_area),
                    "area_ha": ha,
                    "area_acres": acres,
                    "soil_texture_key": soil_texture_key,
                    "irrigation_source": irrigation_source,
                    "previous_crop": previous_crop,
                    "locked": True,
                    "live_weather_override": live_override,
                }
                saved = save_registered_farm(updated)
                updated["farm_id"] = saved["farm_id"]
                st.session_state.farmer_profile = updated
                st.toast("Land profile locked and saved for historical analysis!", icon="🔒")
                st.rerun()
        else:
            if st.button("🌐 Refresh Live 5-Yr Weather for Exact GPS", width="stretch"):
                with st.spinner(f"Fetching Open-Meteo 2021–2025 weather for ({lat:.4f}, {lon:.4f})..."):
                    try:
                        live_w = loc_engine.fetch_live_weather_history(float(lat), float(lon))
                        st.session_state.farmer_profile["live_weather_override"] = live_w
                        st.success(f"✅ Updated with live Open-Meteo archive data for ({lat:.4f}, {lon:.4f})!")
                    except Exception as exc:
                        st.warning(f"Offline or API error ({exc}). Using cached district 2021–2025 baseline.")

    # Live draft update while unlocked
    if not is_locked:
        st.session_state.farmer_profile.update(
            {
                "name": farmer_name.strip() or "Farmer",
                "customer_email": customer_email.strip(),
                "state_key": state_key,
                "state_name": selected_state_name,
                "mh_region": mh_region,
                "district": district,
                "district_lgd_name": selected_dist_lgd,
                "place_type": place_type,
                "taluka": (taluka or "").strip(),
                "village": (village or "").strip(),
                "gat_no": gat_no.strip(),
                "lat": float(lat),
                "lon": float(lon),
                "unit_type": unit_type,
                "raw_area": float(raw_area),
                "area_ha": ha,
                "area_acres": acres,
                "soil_texture_key": soil_texture_key,
                "irrigation_source": irrigation_source,
                "previous_crop": previous_crop,
                "live_weather_override": live_override,
            }
        )

    # Display LGD official dataset badge
    counts = geo_engine.get_counts()
    if counts["states"] > 0:
        st.caption(
            f"🇮🇳 Official Location Database (Ministry of Panchayati Raj — Local Government Directory): "
            f"**{counts['states']}** States/UTs · **{counts['districts']:,}** Districts · "
            f"**{counts['subdistricts']:,}** Talukas/Sub-districts · **{counts['villages']:,}** Villages · "
            f"**{counts['urban_bodies']:,}** Cities/Towns"
        )

    # Display 5-Year Historical Weather, Soil & Traditional Crop Baseline for this EXACT Location
    if state_key == "maharashtra" and dist_prof:
        hw = st.session_state.farmer_profile.get("live_weather_override") or dist_prof.get("historical_weather")
        crop_name_map = {c["id"]: c["name"] for c in crops_db["crops"]}
        trad_names = ", ".join(crop_name_map.get(cid, cid.title()) for cid in dist_prof.get("traditional_crops", []))
        st.markdown("---")
        st.markdown(f"### 📊 Historical Land Baseline: **{district}** ({dist_prof.get('division_name', 'Maharashtra')})")
        st.markdown(
            f"""
        <div class="clean-card" style="border-left: 6px solid #1B5E20;">
            <span class="hero-badge-green">📍 {district} · Coords {lat:.4f}, {lon:.4f}</span>
            <p style="margin: 8px 0 6px 0; color: #333;">
                <b>Typical District Soil:</b> {dist_prof['soil_type']} (Drainage: {dist_prof['drainage']})<br/>
                <b>Typical Soil pH:</b> {dist_prof['typical_ph'][0]}–{dist_prof['typical_ph'][1]} &nbsp;|&nbsp;
                <b>Organic Carbon:</b> ~{dist_prof['typical_oc_pct']}% &nbsp;|&nbsp;
                <b>SAU:</b> {dist_prof.get('sau', 'MPKV / PDKV / VNMKV / BSKKV')}<br/>
                <b>Historically Grown Crops:</b> {trad_names}
            </p>
            <div class="suggestion-box">💡 <b>Local Insight:</b> {dist_prof['notes']}</div>
        </div>
        """,
            unsafe_allow_html=True,
        )

        if hw and hw.get("seasons"):
            ws1, ws2, ws3, ws4 = st.columns(4)
            with ws1:
                st.metric("5-Yr Avg Annual Rain", f"{hw['annual_rainfall_avg_mm']:.0f} mm")
            with ws2:
                st.metric("Kharif Avg (Jun–Oct)", f"{hw['seasons']['kharif']['avg_rainfall_mm']:.0f} mm", f"{hw['seasons']['kharif']['avg_temp_c']}°C")
            with ws3:
                st.metric("Rabi Avg (Nov–Feb)", f"{hw['seasons']['rabi']['avg_rainfall_mm']:.0f} mm", f"{hw['seasons']['rabi']['avg_temp_c']}°C")
            with ws4:
                st.metric("Zaid Avg (Mar–May)", f"{hw['seasons']['zaid']['avg_rainfall_mm']:.0f} mm", f"{hw['seasons']['zaid']['avg_temp_c']}°C")

            with st.expander("📈 View 5-Year Rainfall Trend & Seasonal Weather Table (2021–2025)"):
                st.bar_chart(hw.get("annual_rainfall_by_year_mm", {}))
                rows = []
                for skey, sname in [("kharif", "Kharif (Jun–Oct)"), ("rabi", "Rabi (Nov–Feb)"), ("zaid", "Zaid / Summer (Mar–May)")]:
                    sd = hw["seasons"][skey]
                    rows.append({
                        "Season": sname,
                        "Avg Temp (°C)": sd["avg_temp_c"],
                        "Avg Max (°C)": sd["avg_max_temp_c"],
                        "Avg Min (°C)": sd["avg_min_temp_c"],
                        "Avg Rainfall (mm)": sd["avg_rainfall_mm"],
                        "Avg Humidity (%)": sd["avg_humidity_pct"],
                    })
                st.dataframe(rows, use_container_width=True, hide_index=True)
                st.caption(f"Weather Source: {hw.get('source', 'Open-Meteo ERA5 Reanalysis')} · Soil & crop baselines are unverified regional references (`verified: false`).")

    # Sortable Customer / Registered Farms Directory
    saved_farms = load_registered_farms()
    with st.expander(f"👥 Registered Farms Directory ({len(saved_farms)} saved — Sort & Filter by Location / Soil / Size)"):
        if not saved_farms:
            st.info("No locked farm profiles saved yet. Click **Save & Lock Fixed Land Profile** above to register a farm.")
        else:
            sf1, sf2 = st.columns(2)
            with sf1:
                dist_filter_opts = ["All Districts"] + sorted({f.get("district", "") for f in saved_farms if f.get("district")})
                filter_dist = st.selectbox("Filter by District", dist_filter_opts)
            with sf2:
                sort_by = st.selectbox("Sort Customers By", ["district", "area_acres", "name", "updated_at"])
            shown = [f for f in saved_farms if filter_dist == "All Districts" or f.get("district") == filter_dist]
            shown.sort(key=lambda x: x.get(sort_by, ""), reverse=(sort_by in ("area_acres", "updated_at")))
            table_rows = [
                {
                    "Customer": f.get("name"),
                    "District": f.get("district"),
                    "Taluka/Village": f"{f.get('taluka', '')} / {f.get('village', '')}".strip(" /"),
                    "Gat No.": f.get("gat_no", "-"),
                    "Acres": round(float(f.get("area_acres", 0.0)), 2),
                    "Soil": f.get("soil_texture_key", ""),
                    "Water": (f.get("irrigation_source", "")).split(" ")[0],
                    "Updated": f.get("updated_at", ""),
                }
                for f in shown
            ]
            st.dataframe(table_rows, use_container_width=True, hide_index=True)

    show_kvk_disclaimer()

# -------------------------------------------------------------
# Module 2: Mode A: Crop Recommendation (Precision Dynamic Scoring)
# -------------------------------------------------------------
elif menu == "🌱 Mode A: What to Plant? (Crop Advice)":
    st.subheader("Find the Best Crop for Your Land")
    st.write("Analyzes your **fixed land location**, **5-year historical weather (2021–2025)**, **district soil type**, **traditionally grown crops**, and live soil readings across all 30 crops.")

    profile = st.session_state.farmer_profile
    is_mh = profile["state_key"] == "maharashtra"
    dist_prof = loc_engine.get_district_profile(profile.get("district", "")) if is_mh else None
    active_mh = MH_REGIONS.get(profile.get("mh_region")) if is_mh else None
    live_override = profile.get("live_weather_override")

    if dist_prof:
        hw_preview = live_override or dist_prof.get("historical_weather") or {}
        st.info(
            f"📍 **Analyzing Land:** {dist_prof['district']} ({dist_prof.get('division_name', 'Maharashtra')}) · "
            f"GPS `{profile.get('lat', dist_prof['lat']):.4f}, {profile.get('lon', dist_prof['lon']):.4f}` &nbsp;|&nbsp; "
            f"**Soil:** {dist_prof['soil_type']} (pH `{dist_prof['typical_ph'][0]}–{dist_prof['typical_ph'][1]}`) &nbsp;|&nbsp; "
            f"**5-Yr Avg Rain:** `{hw_preview.get('annual_rainfall_avg_mm', 'N/A')} mm/yr`"
        )
    elif active_mh:
        st.info(f"📍 **Maharashtra Focus:** {active_mh['short_name']} · **{profile['district']}**")

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        chosen_season = st.selectbox(
            "When are you planning to sow?",
            ["All Seasons", "Kharif (Monsoon)", "Rabi (Winter)", "Zaid (Summer)"],
        )
    with col_s2:
        chosen_group = st.selectbox(
            "Crop Category",
            [
                "All Categories",
                "Cereal (Grains)",
                "Pulse (Dal)",
                "Oilseed",
                "Vegetables",
                "Fruits & Spices",
                "Commercial & Fibre",
            ],
        )

    # Pull 5-year historical weather for THIS exact location & season
    loc_context = (
        loc_engine.build_recommendation_context(
            district_name=profile["district"],
            season=chosen_season,
            irrigation_source=profile.get("irrigation_source", IRRIGATION_OPTIONS[0]),
            previous_crop=profile.get("previous_crop", "none"),
            live_weather_override=live_override,
        )
        if dist_prof
        else None
    )
    hist_sw = loc_context["historical_season_weather"] if loc_context else {}

    default_temp = (
        round(float(hist_sw["avg_temp_c"]))
        if hist_sw.get("avg_temp_c") is not None
        else (float(active_mh["default_temp_c"]) if active_mh else 25.0)
    )
    default_ph = (
        round(sum(dist_prof["typical_ph"]) / 2.0, 1)
        if dist_prof
        else (round(sum(active_mh["typical_ph"]) / 2.0, 1) if active_mh else 6.5)
    )
    default_water_opt = profile.get("irrigation_source", IRRIGATION_OPTIONS[0])
    default_water_idx = IRRIGATION_OPTIONS.index(default_water_opt) if default_water_opt in IRRIGATION_OPTIONS else 0

    col_w1, col_w2 = st.columns(2)
    with col_w1:
        temp_c = st.slider(
            "Expected Season Temperature (°C)",
            10.0,
            45.0,
            float(min(45.0, max(10.0, default_temp))),
            step=1.0,
            help="Auto-filled from your location's 5-year seasonal average (2021–2025); adjust for this year's forecast.",
        )
    with col_w2:
        water_choice = st.selectbox("Water Availability on Your Land", IRRIGATION_OPTIONS, index=default_water_idx)

    water_access_mm = 1000.0 if "High" in water_choice else (380.0 if "Low" in water_choice else 650.0)

    col_ph, col_n_opt = st.columns([1, 1])
    with col_ph:
        soil_ph = st.slider(
            "Soil pH Level (from Soil Test or District Baseline)",
            4.0,
            9.5,
            default_ph,
            step=0.1,
            help="Pre-filled with your district's typical soil pH. Adjust if you have a lab Soil Health Card.",
        )
    with col_n_opt:
        min_match_filter = st.slider(
            "Show crops matching at least (%)",
            min_value=0,
            max_value=85,
            value=50,
            step=5,
            help="Filter out low-scoring crops to keep the list clean",
        )

    mh_key_crops = set(dist_prof["traditional_crops"]) if dist_prof else (set(active_mh["key_crop_ids"]) if active_mh else set())
    mh_only = False
    if dist_prof:
        mh_only = st.checkbox(
            f"Show only crops traditionally grown in {dist_prof['district']} ({len(mh_key_crops)} crops)",
            value=False,
        )

    with st.expander("📝 (Optional) Soil Health Card Nutrients (N, P, K kg/ha)"):
        st.caption("Leave defaults if you haven't done an NPK chemical soil test yet. Changing these updates suitability scores live.")
        e1, e2, e3 = st.columns(3)
        with e1:
            soil_n = st.number_input("Available Nitrogen (N kg/ha)", 0.0, 400.0, 90.0, step=10.0)
        with e2:
            soil_p = st.number_input("Available Phosphorus (P kg/ha)", 0.0, 150.0, 40.0, step=5.0)
        with e3:
            soil_k = st.number_input("Available Potassium (K kg/ha)", 0.0, 400.0, 50.0, step=10.0)

    # Historical Comparison Insights Banner
    if dist_prof:
        comp_insights = loc_engine.compare_with_history(
            dist_prof,
            chosen_season,
            entered_temp_c=temp_c,
            entered_ph=soil_ph,
            entered_water_mm=water_access_mm,
            live_weather_override=live_override,
        )
        with st.expander(f"📊 Compare Your Inputs vs. {dist_prof['district']}'s 5-Year History (2021–2025)", expanded=True):
            for line in comp_insights:
                st.write(f"• {line}")

    rec_engine = CropRecommendationEngine()
    evaluated_crops = rec_engine.evaluate_all_crops(
        soil_ph=soil_ph,
        soil_n=soil_n,
        soil_p=soil_p,
        soil_k=soil_k,
        season=chosen_season,
        temperature_c=temp_c,
        water_access_mm=water_access_mm,
        category=chosen_group,
        location_profile=loc_context,
    )

    if mh_only and mh_key_crops:
        evaluated_crops = [c for c in evaluated_crops if c["crop_id"] in mh_key_crops]

    filtered_crops = [c for c in evaluated_crops if c["suitability_score"] >= min_match_filter]

    st.success(
        f"✅ Live evaluation for **pH {soil_ph}** | **Temp {temp_c:.0f}°C** | **Water ~{water_access_mm:.0f} mm** | "
        f"**NPK {soil_n:.0f}/{soil_p:.0f}/{soil_k:.0f} kg/ha** | **Season: {chosen_season}** — "
        f"**{len(filtered_crops)} of {len(evaluated_crops)} crops meet ≥{min_match_filter}% match**"
    )

    if filtered_crops:
        top = filtered_crops[0]
        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("Top Recommended Crop", top["name"], f"{top['suitability_score']}% Match")
        with m2:
            st.metric("Category", top["crop_group"])
        with m3:
            st.metric("Duration", top["duration"].split(" ")[0] + " " + ("days" if "day" in top["duration"].lower() else "cycle"))

    if not filtered_crops:
        st.warning(
            f"No crops in '{chosen_group}' match a minimum suitability of {min_match_filter}%. "
            "Try lowering the filter slider above, changing category, or choosing 'All Seasons'."
        )
    else:
        for item in filtered_crops:
            crop = item["crop"]
            score = item["suitability_score"]
            color = item["status_color"]
            if color == "green":
                badge_class, badge_icon, border_hex = "hero-badge-green", "🟢", "#2E7D32"
            elif color == "amber":
                badge_class, badge_icon, border_hex = "hero-badge-amber", "🟡", "#F57F17"
            elif color == "orange":
                badge_class, badge_icon, border_hex = "hero-badge-orange", "🟠", "#EF6C00"
            else:
                badge_class, badge_icon, border_hex = "hero-badge-red", "🔴", "#D32F2F"

            water_rng = crop.get("seasonal_water_requirement_mm", [400, 700])
            mh_tag_html = (
                f' &nbsp;<span class="hero-badge-green" style="font-size:0.8rem; padding:4px 10px;">📍 Traditional in {dist_prof["district"]}</span>'
                if dist_prof and item.get("is_local_traditional")
                else ""
            )
            loc_lines_html = ""
            if item.get("location_note"):
                loc_lines_html += f"<br/><b>📍 Location & Soil Fit:</b> {item['location_note']}"
            if item.get("weather_comparison_note"):
                loc_lines_html += f"<br/><b>🌦️ Historical Weather:</b> {item['weather_comparison_note']}"
            if item.get("rotation_note"):
                loc_lines_html += f"<br/><b>🔄 Crop Rotation:</b> {item['rotation_note']}"
            with st.container():
                st.markdown(
                    f"""
                <div class="clean-card">
                    <span class="{badge_class}">{badge_icon} {score}% Match — {item['status_label']}</span>{mh_tag_html}
                    <h3 style="margin: 8px 0 4px 0; color: #1B5E20;">{item['name']} <span style="font-size: 1.05rem; color: #555;">({item.get('hindi_name', '')} / {item.get('marathi_name', '')})</span></h3>
                    <p style="margin: 0 0 8px 0; color: #333; font-size: 0.95rem;">
                        ⏱️ <b>Duration:</b> {item.get('duration', 'N/A')} &nbsp;|&nbsp;
                        💧 <b>Water Needs:</b> {water_rng[0]}–{water_rng[1]} mm/season &nbsp;|&nbsp;
                        🌱 <b>Best Soil:</b> {crop.get('preferred_soil_drainage', 'Loam soil')}
                    </p>
                    <div style="background-color: #FAFAFA; color: #212121; border-left: 4px solid {border_hex}; padding: 10px 14px; border-radius: 4px; margin-bottom: 8px; font-size: 0.92rem;">
                        <b>🧪 Soil pH Analysis:</b> {item['ph_note']}<br/>
                        <b>🌡️ Climate Match:</b> {item['temp_note']}<br/>
                        <b>🗓️ Sowing Window:</b> {item['season_note']}<br/>
                        <b>💧 Moisture Adequacy:</b> {item['water_note']}<br/>
                        <b>🧫 Soil NPK Match:</b> {item['npk_note']}{loc_lines_html}
                    </div>
                    <div class="suggestion-box" style="margin-top: 4px;">
                        💡 <b>Farmer Advice:</b> {item.get('practical_suggestions', 'Sow with certified seeds at recommended spacing.')}
                    </div>
                </div>
                """,
                    unsafe_allow_html=True,
                )

                with st.expander(f"🔬 Check Complete Scientific Requirements for {item['name']}"):
                    d1, d2, d3 = st.columns(3)
                    with d1:
                        st.write(f"**Ideal Temperature:** {crop['optimum_ranges']['temperature_c'][0]}°C to {crop['optimum_ranges']['temperature_c'][1]}°C")
                        st.write(f"**Soil pH Range:** {crop['optimum_ranges']['ph'][0]} to {crop['optimum_ranges']['ph'][1]}")
                        st.write(
                            f"**Ideal Soil NPK (kg/ha):** N {crop['optimum_ranges']['n_kg_ha'][0]}–{crop['optimum_ranges']['n_kg_ha'][1]}, "
                            f"P {crop['optimum_ranges']['p_kg_ha'][0]}–{crop['optimum_ranges']['p_kg_ha'][1]}, "
                            f"K {crop['optimum_ranges']['k_kg_ha'][0]}–{crop['optimum_ranges']['k_kg_ha'][1]}"
                        )
                    with d2:
                        st.write("**Standard Fertilizer (RDF):**")
                        st.write(f"• Nitrogen (N): {crop['standard_rdf_kg_ha']['n']} kg/ha")
                        st.write(f"• Phosphorus (P₂O₅): {crop['standard_rdf_kg_ha']['p2o5']} kg/ha")
                        st.write(f"• Potash (K₂O): {crop['standard_rdf_kg_ha']['k2o']} kg/ha")
                    with d3:
                        if crop.get("important_caveats"):
                            st.warning(f"**Agronomic Caveat:** {crop['important_caveats']}")
                        st.caption(f"Source: {crop.get('source', 'KrishiMitra AI Database')}")

    show_kvk_disclaimer()

# -------------------------------------------------------------
# Module 3: Mode B: Fertilizer & Soil Health (Clean & Simple)
# -------------------------------------------------------------
elif menu == "⚖️ Mode B: Fertilizer & Soil Health":
    st.subheader("Fertilizer Calculator & Soil Health Plan")
    st.write("Tells you exactly how many fertilizer bags to purchase for your plot size, without doing complex math.")

    profile = st.session_state.farmer_profile
    crop_ids = [c["id"] for c in crops_db["crops"]]
    crop_names = {c["id"]: f"{c['name']} ({c.get('hindi_name', '')})" for c in crops_db["crops"]}
    default_crop_idx = crop_ids.index("wheat") if "wheat" in crop_ids else 0

    col_b1, col_b2 = st.columns(2)
    with col_b1:
        chosen_crop = st.selectbox(
            "What crop do you want to plant?",
            crop_ids,
            format_func=lambda x: crop_names[x],
            index=default_crop_idx,
        )
        default_acres = round(max(0.25, min(50.0, float(profile["area_acres"]))), 2)
        farm_acres = st.number_input("Your Plot Size (Acres)", 0.25, 200.0, default_acres, step=0.5)
        area_ha = convert_to_hectares(farm_acres, "acre", profile["state_key"])
    with col_b2:
        st.write("**Your Soil Quality (from soil test or default):**")
        is_mh_b = profile["state_key"] == "maharashtra" and profile.get("mh_region") in MH_REGIONS
        default_b_ph = round(sum(MH_REGIONS[profile["mh_region"]]["typical_ph"]) / 2.0, 1) if is_mh_b else 6.5
        s_ph = st.slider("Soil pH", 4.0, 9.5, default_b_ph, step=0.1)
        soil_fertility = st.select_slider(
            "Soil Fertility Level",
            options=["Low Fertility", "Medium / Normal", "High Fertility"],
            value="Medium / Normal",
        )
        if is_mh_b:
            st.caption(f"📍 Pre-filled for {MH_REGIONS[profile['mh_region']]['short_name']} · SAU: {MH_REGIONS[profile['mh_region']]['sau']}")

    if soil_fertility == "Low Fertility":
        default_n, default_p, default_k = 25.0, 15.0, 80.0
    elif soil_fertility == "High Fertility":
        default_n, default_p, default_k = 90.0, 50.0, 250.0
    else:
        default_n, default_p, default_k = 40.0, 30.0, 150.0

    with st.expander("📝 (Optional) Enter Exact Soil Health Card NPK & Soil Type"):
        use_custom_npk = st.checkbox("Use exact Soil Health Card NPK numbers instead of the simple fertility slider", value=False)
        cn1, cn2, cn3 = st.columns(3)
        with cn1:
            custom_n = st.number_input("Soil Nitrogen N (kg/ha)", 0.0, 500.0, default_n, step=5.0)
        with cn2:
            custom_p = st.number_input("Soil Phosphorus P (kg/ha)", 0.0, 200.0, default_p, step=5.0)
        with cn3:
            custom_k = st.number_input("Soil Potassium K (kg/ha)", 0.0, 500.0, default_k, step=10.0)
        is_sodic = st.checkbox("Field is confirmed Sodic / Alkali soil (ESP > 15% from lab test)", value=False)

    sn, sp, sk = (custom_n, custom_p, custom_k) if use_custom_npk else (default_n, default_p, default_k)

    fert_engine = FertilizerEngine()
    plan = fert_engine.calculate_balanced_fertilizer_plan(
        chosen_crop,
        {"n_kg_ha": sn, "p_kg_ha": sp, "k_kg_ha": sk, "ph": s_ph},
        area_ha,
    )

    chosen_crop_data = next(c for c in crops_db["crops"] if c["id"] == chosen_crop)
    ph_opt_min, ph_opt_max = chosen_crop_data["optimum_ranges"]["ph"]
    default_season = chosen_crop_data["season"][0] if chosen_crop_data.get("season") else "rabi"

    gap_engine = GapAnalysisEngine()
    gaps_result = gap_engine.analyze_gaps(
        chosen_crop,
        {"ph": s_ph, "n_kg_ha": sn, "p_kg_ha": sp, "k_kg_ha": sk},
        {"temperature_c": sum(chosen_crop_data["optimum_ranges"]["temperature_c"]) / 2.0},
        default_season,
        area_ha,
        is_sodic=is_sodic,
    )

    # Find ANY pH amendment (Lime for acidic, Gypsum for sodic, Elemental Sulphur for alkaline)
    ph_amendment = next(
        (
            p
            for p in gaps_result.get("corrective_plan", [])
            if any(kw in p["input"] for kw in ["Lime", "Gypsum", "Sulphur"])
        ),
        None,
    )

    st.markdown("---")
    st.markdown(f"### 📦 Recommended Fertilizer Bags to Buy ({farm_acres:.2f} Acres / {area_ha:.2f} ha)")

    b1, b2, b3, b4 = st.columns(4)
    with b1:
        st.markdown(
            f"""
        <div class="fert-bag">
            <h4 style="margin:0; color:#2E7D32;">Urea</h4>
            <h2 style="margin:4px 0; color:#1B5E20;">{plan['bags_estimate']['urea_45kg_bags']} <span style="font-size:1rem;">Bags</span></h2>
            <span style="font-size:0.9rem; color:#555;">({plan['total_scaled_kg']['urea']:.1f} kg total · 45 kg/bag)</span>
        </div>
        """,
            unsafe_allow_html=True,
        )
    with b2:
        st.markdown(
            f"""
        <div class="fert-bag">
            <h4 style="margin:0; color:#1565C0;">DAP</h4>
            <h2 style="margin:4px 0; color:#0D47A1;">{plan['bags_estimate']['dap_50kg_bags']} <span style="font-size:1rem;">Bags</span></h2>
            <span style="font-size:0.9rem; color:#555;">({plan['total_scaled_kg']['dap']:.1f} kg total · 50 kg/bag)</span>
        </div>
        """,
            unsafe_allow_html=True,
        )
    with b3:
        st.markdown(
            f"""
        <div class="fert-bag">
            <h4 style="margin:0; color:#6A1B9A;">MOP / Potash</h4>
            <h2 style="margin:4px 0; color:#4A148C;">{plan['bags_estimate']['mop_50kg_bags']} <span style="font-size:1rem;">Bags</span></h2>
            <span style="font-size:0.9rem; color:#555;">({plan['total_scaled_kg']['mop']:.1f} kg total · 50 kg/bag)</span>
        </div>
        """,
            unsafe_allow_html=True,
        )
    with b4:
        if ph_amendment:
            short_name = (
                "Lime"
                if "Lime" in ph_amendment["input"]
                else ("Gypsum (Sodic)" if "Gypsum" in ph_amendment["input"] else "Sulphur / FYM")
            )
            amend_val = f"{ph_amendment['quantity_kg']:,.0f} kg {short_name}"
            amend_color = "#C62828" if s_ph < ph_opt_min else "#E65100"
            amend_sub = f"pH {s_ph:.1f} vs ideal {ph_opt_min}–{ph_opt_max}"
        else:
            amend_val = "None Required"
            amend_color = "#2E7D32"
            amend_sub = f"pH {s_ph:.1f} is ideal ({ph_opt_min}–{ph_opt_max})"
        st.markdown(
            f"""
        <div class="fert-bag">
            <h4 style="margin:0; color:{amend_color};">Soil Amendment</h4>
            <h3 style="margin:6px 0; color:{amend_color};">{amend_val}</h3>
            <span style="font-size:0.85rem; color:#555;">{amend_sub}</span>
        </div>
        """,
            unsafe_allow_html=True,
        )

    if ph_amendment:
        st.warning(
            f"**Soil pH Correction ({ph_amendment['input']}):** {ph_amendment['reason']} "
            f"**Timing:** {ph_amendment['timing']}"
        )

    # Dynamic split schedule from selected crop
    splits = plan.get("splits", {})
    split_items_html = ""
    if splits:
        ordered_splits = sorted(splits.items(), key=lambda kv: kv[1].get("days_after_sowing", 0))
        for split_key, sdata in ordered_splits:
            label = split_key.replace("_", " ").title()
            das = sdata.get("days_after_sowing", 0)
            day_label = "At Sowing (Day 0)" if das == 0 else f"Day {das} after sowing"
            parts = []
            if sdata.get("dap_kg", 0) > 0:
                parts.append(f"<b>{sdata['dap_kg']} kg DAP</b>")
            if sdata.get("mop_kg", 0) > 0:
                parts.append(f"<b>{sdata['mop_kg']} kg MOP</b>")
            if sdata.get("urea_kg", 0) > 0:
                parts.append(f"<b>{sdata['urea_kg']} kg Urea</b>")
            dose_text = ", ".join(parts) if parts else "No chemical fertilizer in this split"
            desc = sdata.get("description", "")
            split_items_html += f"<li><b>{label} — {day_label}:</b> {dose_text}{(' — ' + desc) if desc else ''}</li>"
    else:
        split_items_html = (
            "<li><b>At Sowing Time:</b> Apply all DAP and MOP (Potash) into the furrow.</li>"
            "<li><b>Top-Dressing:</b> Split Urea evenly at early vegetative and pre-flowering irrigations.</li>"
        )

    st.markdown(
        f"""
    <div style="background-color:#E8F5E9; color:#212121; border:1px solid #C8E6C9; border-radius:8px; padding:14px; margin-top:16px;">
        <b>💡 When to Apply for {chosen_crop_data['name']}:</b>
        <ol style="margin-bottom:0; padding-left:20px;">
            {split_items_html}
        </ol>
    </div>
    """,
        unsafe_allow_html=True,
    )

    with st.expander("🔬 View Detailed Chemical Calculations & Deficits (Optional)"):
        st.write(f"**Area Normalized:** {area_ha:.4f} Hectares ({farm_acres:.2f} Acres)")
        st.write(f"**Soil Test Input Used:** N = {sn:.1f} kg/ha, P = {sp:.1f} kg/ha, K = {sk:.1f} kg/ha, pH = {s_ph:.1f}")
        st.write(f"• **Nitrogen Deficit:** {plan['deficits_kg_ha']['N']:.1f} kg N/ha")
        st.write(f"• **Phosphorus Deficit:** {plan['deficits_kg_ha']['P2O5']:.1f} kg P₂O₅/ha")
        st.write(f"• **Potash Deficit:** {plan['deficits_kg_ha']['K2O']:.1f} kg K₂O/ha")
        st.write("• **DAP Nitrogen Credit:** DAP contains 18% Nitrogen; this supplied N was automatically subtracted from your Urea bags so you never over-apply or waste money!")
        st.caption("Gypsum is recommended strictly for sodic/alkali soils (ESP > 15% or pH ≥ 8.5), never as a generic pH reducer. Formulas follow standard ICAR nutrient management practices.")

    show_kvk_disclaimer()

# -------------------------------------------------------------
# Module 4: Soil Moisture & Watering Guide (Clean & Simple)
# -------------------------------------------------------------
elif menu == "💧 Soil Moisture & Watering Guide":
    st.subheader("Smart Watering & Soil Moisture Status")
    st.write("Know exactly when your crop needs water and when you can save water.")

    m_engine = MoistureEngine()
    tex_keys = list(m_engine.textures.keys())
    tex_labels = {
        "sand": "Sand (Coarse, dries very fast)",
        "sandy_loam": "Sandy Loam (Light, good aeration)",
        "loam": "Loam (Normal balanced field soil)",
        "silt_loam": "Silt Loam (Smooth, holds high water)",
        "clay_loam": "Clay Loam (Moderately heavy soil)",
        "clay": "Clay / Black Cotton Soil (Heavy, holds water tightly)",
    }

    m_col1, m_col2 = st.columns(2)
    with m_col1:
        profile_m = st.session_state.farmer_profile
        default_tex_key = profile_m.get("soil_texture_key") or (
            MH_REGIONS[profile_m["mh_region"]]["default_soil_texture"]
            if profile_m["state_key"] == "maharashtra" and profile_m.get("mh_region") in MH_REGIONS
            else "loam"
        )
        default_tex_idx = tex_keys.index(default_tex_key) if default_tex_key in tex_keys else 0
        tex_key = st.selectbox(
            "What type of soil do you have?",
            tex_keys,
            index=default_tex_idx,
            format_func=lambda k: tex_labels.get(k, m_engine.textures[k]["name"]),
        )
        if profile_m["state_key"] == "maharashtra":
            st.caption(f"📍 Pre-selected from your fixed land profile in **{profile_m['district']}**.")
    with m_col2:
        sensor_reading = st.slider(
            "Current Soil Moisture Reading (% VWC)",
            0.0,
            65.0,
            22.0,
            step=0.5,
            help="Volumetric Water Content from sensor probe (valid sensor range: 2%–60%)",
        )

    moist_res = m_engine.calculate_faw(sensor_reading, tex_key)

    st.markdown("---")

    if not moist_res["valid"]:
        st.error(f"⚠️ **Sensor Sanity Alert:** {moist_res['message']}")
        st.info("Check probe wiring, confirm the sensor is firmly inserted in soil (not hanging in air or submerged in water), and re-read.")
    else:
        urgency = moist_res["urgency"]
        if urgency == "CRITICAL":
            badge_html = '<span class="hero-badge-red">🚨 Critical: Very Dry</span>'
        elif urgency == "HIGH":
            badge_html = '<span class="hero-badge-amber">⚠️ Warning: Moisture Dropping</span>'
        elif urgency in ["OPTIMAL", "SUFFICIENT"]:
            badge_html = '<span class="hero-badge-green">✅ Moisture is Good</span>'
        else:
            badge_html = '<span class="hero-badge-orange">🌊 Excess Moisture / Saturation</span>'

        display_faw = moist_res["faw_percent"]
        faw_caption = (
            f"{display_faw:.1f}% (above Field Capacity — excess water draining)"
            if display_faw > 100.0
            else f"{display_faw:.1f}%"
        )

        st.markdown(
            f"""
        <div class="clean-card">
            {badge_html}
            <h3 style="margin: 10px 0 6px 0; color: #212121;">{moist_res['condition']}</h3>
            <p style="margin: 0 0 6px 0; color: #333; font-size: 1rem;">{moist_res['action']}</p>
            <p style="margin: 0; color: #555;">Field soil texture: <b>{moist_res['soil_texture']}</b> &nbsp;|&nbsp; Plant Available Water (FAW): <b>{faw_caption}</b></p>
        </div>
        """,
            unsafe_allow_html=True,
        )
        st.progress(min(1.0, max(0.0, float(moist_res["faw"]))))

        with st.expander("💧 How Much Water Does an Irrigation Round Take?"):
            profile = st.session_state.farmer_profile
            wv1, wv2, wv3 = st.columns(3)
            with wv1:
                w_unit = st.selectbox("Area Unit", ["acre", "hectare", "bigha", "guntha"], index=0)
            with wv2:
                default_val = round(float(convert_from_hectares(profile["area_ha"], w_unit, profile["state_key"])), 2)
                w_area = st.number_input("Plot Size", min_value=0.1, max_value=200.0, value=max(0.1, default_val), step=0.5)
            with wv3:
                w_depth = st.number_input("Irrigation Depth (mm)", min_value=5.0, max_value=100.0, value=25.0, step=5.0)
            vol_calc = m_engine.depth_to_volume_liters(w_depth, w_area, w_unit, state=profile["state_key"])
            st.write(f"For a **{w_depth:.0f} mm watering round** on **{w_area} {w_unit.title()}** ({vol_calc['area_ha']:.2f} ha):")
            st.markdown(f"### 🚰 Total Water Required: **{vol_calc['volume_liters']:,.0f} Litres** ({vol_calc['cubic_meters']:,.1f} m³)")
            st.caption("Standard Rule: 1 mm depth over 1 hectare = 10,000 litres · 1 mm over 1 acre ≈ 4,047 litres.")

        with st.expander("🔬 View Soil Physics Details (FC, PWP, and FAW Formula)"):
            st.write(f"• **Field Capacity (FC):** {moist_res['field_capacity_pct']}% (Soil water after free drainage)")
            st.write(f"• **Permanent Wilting Point (PWP):** {moist_res['permanent_wilting_point_pct']}% (Point where roots cannot extract water)")
            st.write(f"• **Scientific Principle:** A single universal moisture percentage is invalid because 15% VWC is wet in sand, but bone-dry in heavy clay.")
            st.write(f"• **Formula:** FAW = (VWC - PWP) / (FC - PWP) = ({sensor_reading:.1f} - {moist_res['permanent_wilting_point_pct']}) / ({moist_res['field_capacity_pct']} - {moist_res['permanent_wilting_point_pct']}) = **{moist_res['faw_percent']}%**")
            st.caption(moist_res["explanation"])

    show_kvk_disclaimer()

# -------------------------------------------------------------
# Module 5: Daily Calendar & Reminders (Clean & Simple)
# -------------------------------------------------------------
elif menu == "📅 Daily Calendar & Reminders":
    st.subheader("Your Daily Farm Tasks & Reminders")
    st.write("Actionable tasks and reminders tailored to your crop's current growth stage.")

    cal_engine = DailyCalendarEngine()
    profile = st.session_state.farmer_profile

    c_crop_ids = [c["id"] for c in crops_db["crops"]]
    c_crop_choices = {c["id"]: f"{c['name']} ({c.get('hindi_name', '')})" for c in crops_db["crops"]}
    default_cal_idx = c_crop_ids.index("wheat") if "wheat" in c_crop_ids else 0

    t_col1, t_col2, t_col3 = st.columns([1.5, 1.2, 1.0])
    with t_col1:
        chosen_cal_crop = st.selectbox("Your Crop", c_crop_ids, format_func=lambda x: c_crop_choices[x], index=default_cal_idx)
    with t_col2:
        sow_date = st.date_input("When was it sown?", date.today() - timedelta(days=21))
    with t_col3:
        sim_today = st.date_input("Today's Date", date.today())

    schedule = cal_engine.generate_daily_schedule(
        crop_id=chosen_cal_crop,
        sowing_date_str=sow_date.strftime("%Y-%m-%d"),
        area_ha=profile["area_ha"],
        simulated_today_str=sim_today.strftime("%Y-%m-%d"),
    )

    for t in schedule["all_tasks"]:
        if t["task_id"] in st.session_state.completed_task_ids:
            t["completed"] = True

    due_today = [t for t in schedule["all_tasks"] if not t["completed"] and t["days_until_due"] == 0]
    overdue = [t for t in schedule["all_tasks"] if not t["completed"] and t["days_until_due"] < 0]
    upcoming = [t for t in schedule["all_tasks"] if not t["completed"] and 0 < t["days_until_due"] <= 7]
    completed = [t for t in schedule["all_tasks"] if t["completed"]]

    raw_das = schedule.get("raw_days_after_sowing", schedule["days_after_sowing"])
    age_text = (
        f"Sowing in {abs(raw_das)} days"
        if raw_das < 0
        else f"Day {schedule['days_after_sowing']} of {schedule['total_duration_days']}"
    )

    st.markdown("---")
    st.markdown(
        f"""
    <div style="background-color:#F1F8E9; color:#212121; border:1px solid #C5E1A5; border-radius:10px; padding:12px 16px; margin-bottom:14px;">
        🌾 <b>{schedule['crop_name']}</b> ({profile['area_acres']:.2f} Acres) &nbsp;|&nbsp;
        📅 <b>Crop Age:</b> {age_text} &nbsp;|&nbsp;
        🌱 <b>Current Stage:</b> <span style="color:#2E7D32; font-weight:bold;">{schedule['current_stage']}</span> &nbsp;|&nbsp;
        ✅ <b>Done:</b> {len(completed)}/{len(schedule['all_tasks'])}
    </div>
    """,
        unsafe_allow_html=True,
    )

    notif_lang = st.radio("Reminder Language / भाषा निवडा", ["English", "हिंदी (Hindi)", "मराठी (Marathi)"], horizontal=True)
    lang_code = "mr" if "मराठी" in notif_lang else ("hi" if "हिंदी" in notif_lang else "en")

    # 1. DUE TODAY
    if due_today:
        st.markdown("### 🔴 Action Due Today")
        for task in due_today:
            rem_text = task["reminders"].get(lang_code, task["description"])
            st.markdown(
                f"""
            <div class="today-card">
                <h3 style="margin:0 0 6px 0; color:#B71C1C;">{task['icon']} {task['title']}</h3>
                <p style="margin:0; font-size:1.02rem; color:#212121;">{task['description']}</p>
                <div style="background-color:#FFFFFF; color:#212121; border-radius:6px; padding:8px; margin-top:8px; border:1px solid #FFCDD2;">
                    📢 <b>Reminder:</b> <i>"{rem_text}"</i>
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )
            if st.button("✅ Mark as Completed", key=f"today_done_{task['task_id']}"):
                st.session_state.completed_task_ids.add(task["task_id"])
                st.toast("Task marked done!", icon="🎉")
                st.rerun()

    # 2. OVERDUE (if any)
    if overdue:
        st.markdown("### 🟠 Overdue Tasks")
        for task in overdue:
            days_late = abs(task["days_until_due"])
            rem_text = task["reminders"].get(lang_code, task["description"])
            st.markdown(
                f"""
            <div class="overdue-card">
                <h4 style="margin:0 0 4px 0; color:#E65100;">{task['icon']} {task['title']} ({days_late} day(s) overdue — due {task['due_date']})</h4>
                <p style="margin:0; color:#333;">{task['description']}</p>
                <div style="font-size:0.9rem; margin-top:6px;">📢 <i>"{rem_text}"</i></div>
            </div>
            """,
                unsafe_allow_html=True,
            )
            if st.button("✅ Mark as Completed", key=f"overdue_done_{task['task_id']}"):
                st.session_state.completed_task_ids.add(task["task_id"])
                st.toast("Overdue task marked done!", icon="🎉")
                st.rerun()

    if not due_today and not overdue:
        st.markdown(
            """
        <div class="completed-card">
            <h4 style="margin:0; color:#2E7D32;">🟢 All caught up for today!</h4>
            <p style="margin:4px 0 0 0; color:#333;">No urgent actions due today. Check your upcoming tasks below.</p>
        </div>
        """,
            unsafe_allow_html=True,
        )

    # 3. UPCOMING (Next 7 days)
    if upcoming:
        st.markdown("### ⏳ Upcoming in the Next 7 Days")
        for task in upcoming:
            days_left = task["days_until_due"]
            countdown = "Tomorrow" if days_left == 1 else f"In {days_left} days"
            st.markdown(
                f"""
            <div class="upcoming-card">
                <b>{task['icon']} {task['title']}</b> &nbsp;—&nbsp; <span style="color:#E65100; font-weight:bold;">Due: {task['due_date']} ({countdown})</span><br/>
                <span style="color:#444;">{task['description']}</span>
            </div>
            """,
                unsafe_allow_html=True,
            )

    # 4. Custom Reminders
    if st.session_state.custom_reminders:
        st.markdown("### 📝 My Custom Reminders")
        for idx, rem in enumerate(st.session_state.custom_reminders):
            rc1, rc2 = st.columns([4, 1])
            with rc1:
                st.markdown(
                    f"""<div class="upcoming-card"><b>🔔 {rem['title']}</b> — Due: <b>{rem['date']}</b><br/><span style="color:#444;">{rem['note']}</span></div>""",
                    unsafe_allow_html=True,
                )
            with rc2:
                if st.button("🗑️ Remove", key=f"del_rem_{idx}"):
                    st.session_state.custom_reminders.pop(idx)
                    st.rerun()

    with st.expander("➕ Add My Own Reminder"):
        r1, r2 = st.columns(2)
        with r1:
            rem_title = st.text_input("Reminder Title", placeholder="e.g., Buy Urea bags from cooperative")
        with r2:
            rem_date = st.date_input("Reminder Date", value=sim_today + timedelta(days=2), key="custom_rem_date")
        rem_note = st.text_input("Short Note (Optional)", placeholder="e.g., Bring Soil Health Card")
        if st.button("💾 Save Reminder"):
            if rem_title.strip():
                st.session_state.custom_reminders.append(
                    {"title": rem_title.strip(), "date": rem_date.strftime("%Y-%m-%d"), "note": rem_note.strip() or "Personal farm reminder"}
                )
                st.toast("Custom reminder saved!", icon="🔔")
                st.rerun()
            else:
                st.warning("Please enter a reminder title before saving.")

    # Preview notification
    if st.button("🔔 Preview Today's Reminder Notification"):
        if due_today:
            msg = due_today[0]["reminders"].get(lang_code, due_today[0]["title"])
        elif upcoming:
            msg = upcoming[0]["reminders"].get(lang_code, upcoming[0]["title"])
        else:
            msg = "All tasks are up to date today!"
        st.toast(f"🔔 KrishiMitra Reminder: {msg}", icon="📢")
        st.info(f"📢 **Notification Preview:** {msg}")

    # Completed Tasks list with Undo option
    if completed:
        with st.expander(f"✅ Completed Tasks ({len(completed)})"):
            for task in completed:
                cc1, cc2 = st.columns([4, 1])
                with cc1:
                    st.write(f"✅ **Day {task['day_offset']}:** {task['title']} ({task['due_date']})")
                with cc2:
                    if task["task_id"] in st.session_state.completed_task_ids:
                        if st.button("Undo", key=f"undo_{task['task_id']}"):
                            st.session_state.completed_task_ids.discard(task["task_id"])
                            st.rerun()

    # Full-season timeline (dynamic duration!)
    with st.expander(f"🗓️ View Complete Full-Season Task Timeline (All {schedule['total_duration_days']} Days)"):
        for task in schedule["all_tasks"]:
            is_done = task["completed"]
            st.write(f"{'✅' if is_done else '⏳'} **Day {task['day_offset']}:** {task['title']} ({task['due_date']})")
            st.caption(f"Details: {task['description']}")

    # Live Weather Rescheduling powered by DailyCalendarEngine
    with st.expander("🌦️ Weather Rescheduling (Live Rain-Skip Simulation)"):
        st.write("Test how forecasted rainfall automatically postpones upcoming irrigation tasks:")
        sim_rain = st.slider("Simulate Next 24h Rain Forecast (mm)", 0, 50, 18)
        resched = cal_engine.simulate_weather_reschedule(schedule, forecast_rain_mm=float(sim_rain), current_moisture_pct=42.0)
        if resched["has_rescheduled"]:
            st.warning(f"🌧️ **Rain Forecast ({sim_rain} mm):** {resched['rescheduled_count']} irrigation task(s) automatically postponed by 2 days!")
            for ev in resched["events"]:
                st.write(f"• **{ev['old_date']} → {ev['new_date']}:** {ev['notifications'][lang_code]}")
        elif sim_rain >= 10:
            st.info(f"🌧️ {sim_rain} mm rain forecast, but no pending irrigation tasks remain to postpone.")
        else:
            st.success(f"☀️ Weather is clear ({sim_rain} mm rain). Irrigation proceeds on normal schedule.")

    show_kvk_disclaimer()

# -------------------------------------------------------------
# Module 6: Plant Disease Doctor (Honest Photo Screening + Reference)
# -------------------------------------------------------------
elif menu == "🔬 Plant Disease Doctor":
    st.subheader("Leaf Disease Diagnostic Doctor")
    st.write("Upload a leaf photo for a preliminary visual check and browse verified-format treatment references for supported crops.")

    diag_engine = DiseaseDiagnosticEngine()
    supported_crops = diag_engine.supported_crops
    unsupported_crops = diag_engine.unsupported_crops
    all_scan_crops = supported_crops + unsupported_crops

    c_doc1, c_doc2 = st.columns(2)
    with c_doc1:
        scan_crop = st.selectbox(
            "Select Crop",
            all_scan_crops,
            format_func=lambda x: f"{x.capitalize()} {'(Supported in Database)' if x in supported_crops else '(Not Supported — Visit KVK)'}",
        )
        leaf_file = st.file_uploader("Upload Leaf Photo (JPG / PNG)", type=["jpg", "jpeg", "png"])
        img_obj = None
        if leaf_file:
            img_obj = Image.open(leaf_file)
            st.image(img_obj, caption=f"Uploaded {scan_crop.capitalize()} Leaf", use_container_width=True)

    with c_doc2:
        if scan_crop in unsupported_crops:
            st.error(
                f"⚠️ **Notice for {scan_crop.capitalize()}:** Leaf vision diagnostics are not supported for "
                f"{scan_crop.capitalize()} in the PlantVillage dataset. Please take a physical sample to your nearest Krishi Vigyan Kendra (KVK)."
            )
        else:
            st.info(
                "ℹ️ **Model Status (Transparency Notice):** No trained PlantVillage `.tflite` model weights are bundled in this local build yet "
                "(`ml/disease_model/` contains training scripts and class metadata only). "
                "After uploading a photo, we run a **preliminary RGB color/lesion pixel check** and let you match symptoms safely against our disease reference."
            )
            crop_diseases = [d for d in disease_db.get("diseases", []) if d["crop_id"] == scan_crop]
            symptom_options = ["Auto (Check Photo Only)"] + [d["name"] for d in crop_diseases] + ["Healthy Leaf (No Spots)"]
            selected_symptom = st.selectbox("Observed Leaf Symptoms (optional confirmation)", symptom_options)
            confidence_pct = st.slider(
                "Diagnostic Confidence Check (%)",
                min_value=30,
                max_value=95,
                value=80,
                step=5,
                help="Safety gate: below 60%, all treatments are automatically suppressed and KVK consultation is recommended.",
            )

            if leaf_file:
                run_diag = st.button("🔍 Analyze Uploaded Leaf", type="primary")
            else:
                st.warning("👆 Please upload a leaf photo first to start analysis.")
                run_diag = False

            if leaf_file and run_diag and img_obj is not None:
                stats = analyze_leaf_image_heuristic(img_obj)
                st.markdown("---")
                st.markdown("### 📊 Preliminary Leaf Photo Screening (Heuristic Demo)")
                p1, p2, p3 = st.columns(3)
                with p1:
                    st.metric("Healthy Green Tissue", f"{stats['green_pct']}%")
                with p2:
                    st.metric("Yellowing Pixels", f"{stats['yellow_pct']}%")
                with p3:
                    st.metric("Brown / Dark Spot Pixels", f"{stats['brown_pct']}%")
                st.caption(
                    f"Estimated leaf area in frame: {stats['leaf_coverage_pct']}% · "
                    "Note: Color screening is a preliminary visual estimate only, NOT a CNN disease classification."
                )

                # Run safety-gated DiseaseDiagnosticEngine when a symptom match is chosen
                if selected_symptom == "Auto (Check Photo Only)":
                    discolored_pct = stats["yellow_pct"] + stats["brown_pct"]
                    if stats["leaf_coverage_pct"] < 15.0:
                        st.warning("Unsure, consult your local KVK. Too little leaf area detected — please take a closer, well-lit photo.")
                    elif discolored_pct >= 20.0:
                        st.warning(
                            f"⚠️ Noticeable discoloration detected (**{discolored_pct:.1f}% yellow/brown pixels**). "
                            "Select the closest matching symptom above to view advisory options, or consult your local KVK."
                        )
                    else:
                        st.success(
                            f"🟢 Leaf photo appears predominantly green (**{stats['green_pct']}% green pixels**). "
                            "If subtle spots exist, select the observed symptom above or verify with your local KVK."
                        )
                else:
                    if selected_symptom == "Healthy Leaf (No Spots)":
                        sim_cls = f"{scan_crop.capitalize()}___healthy"
                    else:
                        matched = next((d for d in crop_diseases if d["name"] == selected_symptom), None)
                        sim_cls = matched["id"] if matched else selected_symptom

                    res = diag_engine.diagnose_crop_leaf(
                        scan_crop,
                        simulated_class=sim_cls,
                        simulated_confidence=confidence_pct / 100.0,
                    )

                    if res["status"] == "LOW_CONFIDENCE":
                        st.warning(f"⚠️ **{res['message']}** (Confidence {int(res['confidence']*100)}% < {int(res['threshold']*100)}% safety cutoff — treatments suppressed.)")
                    elif res["status"] == "HEALTHY":
                        st.success(f"✅ **{res['message']}**")
                    elif res["status"] == "UNRECOGNIZED_CLASS":
                        st.error(f"⚠️ {res['message']}")
                    elif res["status"] == "DIAGNOSED":
                        st.markdown(
                            f"""
                        <div class="clean-card">
                            <span class="hero-badge-amber">🔍 Reference Match ({int(res['confidence']*100)}% Confidence · Unverified Guide)</span>
                            <h3 style="margin:8px 0; color:#C62828;">{res['disease_name']}</h3>
                            <p><b>Symptoms:</b> {res['symptoms']}</p>
                            <div style="background-color:#E8F5E9; color:#1B5E20; border-radius:8px; padding:12px; margin-top:8px;">
                                🌿 <b>Simple Organic Solution:</b><br/>
                                {res['organic_treatment']}
                            </div>
                            <div style="background-color:#FFF3E0; color:#5D4037; border-radius:8px; padding:12px; margin-top:8px;">
                                🧪 <b>Chemical Solution (if severe):</b><br/>
                                {res['chemical_treatment']}
                            </div>
                        </div>
                        """,
                            unsafe_allow_html=True,
                        )
                        with st.expander("🔬 View Scientific Pathogen Details & Prevention"):
                            st.write(f"• **Pathogen:** {res.get('pathogen', 'Fungal infection')}")
                            st.write(f"• **Long-term Prevention:** {res.get('prevention', 'Practice crop rotation and avoid overhead watering.')}")
                            st.write(f"• **Verified by KVK:** `{res.get('verified', False)}`")
                            st.caption(f"Source: {res.get('source', 'ICAR Extension')}")

    show_kvk_disclaimer()

# -------------------------------------------------------------
# Module 7: ESP32 Smart Device Status (Stateful Interactive Control)
# -------------------------------------------------------------
elif menu == "📡 ESP32 Smart Device Status":
    st.subheader("Field Sensor & Water Pump Control")
    st.write("Interactive simulator backed by `IrrigationController`, `MoistureEngine`, and `DiseaseRiskEngine` safety rules.")

    ctrl = st.session_state.device_controller
    snap = st.session_state.sensor_snapshot
    m_engine = MoistureEngine()
    faw_snap = m_engine.calculate_faw(snap["moisture_pct"], snap["soil_texture"])

    pump_is_on = ctrl.pump_state == "on"
    c_s1, c_s2, c_s3, c_s4 = st.columns(4)
    with c_s1:
        moist_delta = f"{faw_snap['urgency']}" if faw_snap["valid"] else "SENSOR ERROR"
        st.metric("Soil Moisture", f"{snap['moisture_pct']:.1f}%", moist_delta)
    with c_s2:
        st.metric("Soil Temperature", f"{snap['soil_temp_c']:.1f} °C", "Simulated")
    with c_s3:
        st.metric("Air Humidity", f"{snap['humidity_pct']:.0f}% RH", "Simulated")
    with c_s4:
        st.metric("Pump Status", "ON 🟢" if pump_is_on else "OFF ⚪", "Running" if pump_is_on else "Ready")

    st.markdown("---")
    st.write("### 🚰 Quick Pump Switch")
    p_col1, p_col2, p_col3 = st.columns([2, 1, 1])
    with p_col1:
        pump_mins = st.selectbox("Watering Duration Limit", ["10 Minutes", "20 Minutes", "30 Minutes (Max Safety Limit)"])
    with p_col2:
        if st.button("▶️ Turn Pump ON", type="primary", disabled=pump_is_on):
            res = ctrl.start_pump(mode="manual", reason=f"Manual dashboard switch ({pump_mins})")
            if res["success"]:
                st.toast(f"Pump turned ON ({pump_mins})", icon="🚰")
                st.rerun()
            else:
                st.warning(res["message"])
    with p_col3:
        if st.button("⏹️ Turn Pump OFF", disabled=not pump_is_on):
            res = ctrl.stop_pump(reason="Manual dashboard stop")
            if res["success"]:
                st.toast(f"Pump stopped. Est. water: {res['water_used_liters']:.1f} L", icon="🛑")
                st.rerun()
            else:
                st.warning(res["message"])

    if pump_is_on:
        st.success(f"🚰 Pump is currently **RUNNING** ({pump_mins}). Safety cutoff: 30-minute automatic stop active.")

    with st.expander("🔄 Adjust Simulated Sensor Readings"):
        sc1, sc2, sc3 = st.columns(3)
        with sc1:
            new_m = st.slider("Moisture (% VWC)", 5.0, 50.0, float(snap["moisture_pct"]), 0.5)
        with sc2:
            new_t = st.slider("Temperature (°C)", 10.0, 45.0, float(snap["soil_temp_c"]), 0.5)
        with sc3:
            new_h = st.slider("Humidity (% RH)", 20.0, 100.0, float(snap["humidity_pct"]), 1.0)
        if st.button("Update Sensor Reading"):
            st.session_state.sensor_snapshot.update({"moisture_pct": new_m, "soil_temp_c": new_t, "humidity_pct": new_h})
            st.rerun()

    # Check simulated disease risk if sustained at current reading
    risk_engine = DiseaseRiskEngine()
    sample_hist = [{"temperature_c": snap["soil_temp_c"], "relative_humidity_pct": snap["humidity_pct"]} for _ in range(36)]
    risk_warnings = risk_engine.evaluate_risk("tomato", sample_hist)
    if risk_warnings:
        st.warning(f"🦠 **Sustained Microclimate Alert (Tomato reference):** If {snap['soil_temp_c']:.1f}°C & {snap['humidity_pct']:.0f}% RH persist ≥24h, risk elevated for **{', '.join(w['disease_name'] for w in risk_warnings)}**.")

    with st.expander("🔬 View Technical Telemetry, Audit Log & Hardware Safety Limits"):
        st.write("• **Device ID:** `NODE_ESP32_P01` (Simulated in local web mode — connect Firebase RTDB for live field hardware)")
        st.write("• **Max Continuous Run Time:** 30 minutes (firmware watchdog)")
        st.write("• **Rest Cooldown:** 15 minutes before restart on hardware")
        st.write("• **Dry-Run Protection:** Trips if water flow meter detects 0 pulses after 30 seconds.")
        st.write(f"• **Total Simulated Water Delivered:** {ctrl.total_water_liters:.2f} Litres")
        if ctrl.action_log:
            st.json(ctrl.action_log[-10:])

    show_kvk_disclaimer()

# -------------------------------------------------------------
# Module 8: System Test & Verification (Live Runner & In-App Docs)
# -------------------------------------------------------------
elif menu == "🧪 System Test & Verification":
    st.subheader("System Health & Verification Report")
    st.write("Run the automated CI unit test suite directly from this dashboard to verify calculations, filters, data schemas, and safety rules.")

    if st.button("▶️ Run Live Automated Test Suite", type="primary"):
        with st.spinner("Running all automated unit tests..."):
            proc = subprocess.run(
                [sys.executable, os.path.join(BASE_DIR, "run_tests.py")],
                cwd=BASE_DIR,
                capture_output=True,
                text=True,
                timeout=30,
            )
            st.session_state.last_test_output = {
                "returncode": proc.returncode,
                "stdout": proc.stdout,
                "stderr": proc.stderr,
            }

    if st.session_state.last_test_output is not None:
        out = st.session_state.last_test_output
        if out["returncode"] == 0:
            st.success("✅ **All Automated CI Tests Passed!**")
        else:
            st.error("❌ **Some tests failed. Check output below.**")
        with st.expander("🔍 View Full Test Suite Output", expanded=True):
            st.code((out["stdout"] + "\n" + out["stderr"]).strip(), language="text")
    else:
        st.info("Click **Run Live Automated Test Suite** above to execute all unit tests in `tests/` and view live results.")

    st.markdown("### 📚 Project Documentation")
    doc_files = [
        ("System Architecture Diagram", "docs/architecture_diagram.md"),
        ("Hardware Wiring & Bill of Materials", "docs/hardware_wiring_bom.md"),
        ("Setup & Deployment Guide", "docs/setup_guide.md"),
    ]
    for title, rel_path in doc_files:
        full_path = os.path.join(BASE_DIR, rel_path)
        if os.path.exists(full_path):
            with st.expander(f"📄 {title} (`{rel_path}`)"):
                with open(full_path, "r", encoding="utf-8") as df:
                    st.markdown(df.read())

    show_kvk_disclaimer()
