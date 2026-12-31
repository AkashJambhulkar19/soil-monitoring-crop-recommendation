import json
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

CROPS_RAW = [
    {
        "id": "rice",
        "name": "Rice (Paddy)",
        "hindi_name": "धान / चावल",
        "marathi_name": "भात / तांदूळ",
        "crop_group": "Cereal",
        "temp_min": 20, "temp_max": 35,
        "ph_min": 5.5, "ph_max": 7.0,
        "n_min": 80, "n_max": 120,
        "p_min": 40, "p_max": 60,
        "k_min": 40, "k_max": 60,
        "water_min": 450, "water_max": 700,
        "soil": "Clay loam to loam; puddled fields for transplanted lowland systems",
        "duration": "90–150 days (variety/system dependent)",
        "seasons": ["kharif", "rabi", "summer"],
        "suggestions": "Maintain level fields and reliable water; consider AWD where suitable; use locally recommended varieties; split nitrogen and monitor blast, bacterial leaf blight and planthoppers.",
        "caveats": "Nutrient rate varies strongly by state, variety, yield target and transplanted/direct-seeded system."
    },
    {
        "id": "wheat",
        "name": "Wheat",
        "hindi_name": "गेहूं",
        "marathi_name": "गहू",
        "crop_group": "Cereal",
        "temp_min": 15, "temp_max": 25,
        "ph_min": 6.0, "ph_max": 7.5,
        "n_min": 100, "n_max": 150,
        "p_min": 40, "p_max": 60,
        "k_min": 30, "k_max": 60,
        "water_min": 450, "water_max": 650,
        "soil": "Well-drained loam to clay loam",
        "duration": "110–150 days",
        "seasons": ["rabi"],
        "suggestions": "Sow at the locally recommended time; irrigate at critical stages such as crown-root initiation; avoid waterlogging; monitor rusts and weeds.",
        "caveats": "Adjust NPK using soil test and irrigation regime."
    },
    {
        "id": "maize",
        "name": "Maize (Corn)",
        "hindi_name": "मक्का",
        "marathi_name": "मका",
        "crop_group": "Cereal",
        "temp_min": 18, "temp_max": 32,
        "ph_min": 5.5, "ph_max": 7.5,
        "n_min": 100, "n_max": 150,
        "p_min": 40, "p_max": 60,
        "k_min": 30, "k_max": 60,
        "water_min": 500, "water_max": 800,
        "soil": "Well-drained sandy loam to clay loam",
        "duration": "90–120 days",
        "seasons": ["kharif", "rabi", "zaid"],
        "suggestions": "Ensure drainage; avoid moisture stress around tasseling, silking and grain filling; use balanced split nitrogen; monitor fall armyworm.",
        "caveats": "Rates differ for grain, fodder and hybrid systems."
    },
    {
        "id": "sorghum",
        "name": "Sorghum (Jowar)",
        "hindi_name": "ज्वार",
        "marathi_name": "ज्वारी",
        "crop_group": "Cereal",
        "temp_min": 25, "temp_max": 35,
        "ph_min": 6.0, "ph_max": 8.0,
        "n_min": 40, "n_max": 80,
        "p_min": 20, "p_max": 40,
        "k_min": 20, "k_max": 40,
        "water_min": 450, "water_max": 650,
        "soil": "Well-drained loam to clay loam; tolerates drier soils",
        "duration": "100–130 days",
        "seasons": ["kharif", "rabi"],
        "suggestions": "Use locally adapted drought-tolerant varieties; conserve soil moisture; timely weed control; monitor shoot fly and grain mold.",
        "caveats": "Rabi sorghum management differs from kharif."
    },
    {
        "id": "pearl_millet",
        "name": "Pearl Millet (Bajra)",
        "hindi_name": "बाजरा",
        "marathi_name": "बाजरी",
        "crop_group": "Cereal",
        "temp_min": 25, "temp_max": 35,
        "ph_min": 6.0, "ph_max": 8.0,
        "n_min": 40, "n_max": 80,
        "p_min": 20, "p_max": 40,
        "k_min": 0, "k_max": 30,
        "water_min": 350, "water_max": 500,
        "soil": "Sandy loam to loam; well drained",
        "duration": "75–100 days",
        "seasons": ["kharif", "summer"],
        "suggestions": "Prefer drought-tolerant hybrids/varieties; sow with onset of monsoon; avoid excess nitrogen in low-rainfall settings; monitor downy mildew.",
        "caveats": "Fertilizer needs depend on rainfall and soil fertility."
    },
    {
        "id": "finger_millet",
        "name": "Finger Millet (Ragi)",
        "hindi_name": "रागी / मडुआ",
        "marathi_name": "नाचणी / रागी",
        "crop_group": "Cereal",
        "temp_min": 20, "temp_max": 30,
        "ph_min": 5.0, "ph_max": 7.5,
        "n_min": 40, "n_max": 60,
        "p_min": 20, "p_max": 40,
        "k_min": 20, "k_max": 40,
        "water_min": 400, "water_max": 600,
        "soil": "Red loam, lateritic and well-drained soils",
        "duration": "100–120 days",
        "seasons": ["kharif"],
        "suggestions": "Use quality seed and recommended spacing; maintain early weed control; avoid prolonged waterlogging; consider locally recommended organic inputs.",
        "caveats": "Transplanted and direct-sown systems differ."
    },
    {
        "id": "chickpea",
        "name": "Chickpea (Chana)",
        "hindi_name": "चना",
        "marathi_name": "हरभरा / चना",
        "crop_group": "Pulse",
        "temp_min": 18, "temp_max": 30,
        "ph_min": 6.0, "ph_max": 8.0,
        "n_min": 20, "n_max": 30,
        "p_min": 40, "p_max": 60,
        "k_min": 20, "k_max": 40,
        "water_min": 300, "water_max": 450,
        "soil": "Well-drained loam to clay loam; avoid saline/waterlogged soils",
        "duration": "100–120 days",
        "seasons": ["rabi"],
        "suggestions": "Avoid excess irrigation; protect flowering and pod formation from stress; use Rhizobium/PSB inoculants where recommended; monitor wilt and pod borer.",
        "caveats": "Pulse crops fix atmospheric N; starter N is generally modest."
    },
    {
        "id": "pigeon_pea",
        "name": "Pigeon Pea (Tur / Arhar)",
        "hindi_name": "अरहर / तुअर",
        "marathi_name": "तूर",
        "crop_group": "Pulse",
        "temp_min": 20, "temp_max": 35,
        "ph_min": 6.0, "ph_max": 7.5,
        "n_min": 20, "n_max": 30,
        "p_min": 40, "p_max": 60,
        "k_min": 20, "k_max": 40,
        "water_min": 600, "water_max": 1000,
        "soil": "Well-drained medium to deep soils",
        "duration": "150–240 days",
        "seasons": ["kharif"],
        "suggestions": "Select duration suited to rainfall and region; ensure drainage; maintain recommended plant population; monitor wilt, sterility mosaic and pod borer.",
        "caveats": "Long-duration crop; water range varies with duration and climate."
    },
    {
        "id": "green_gram",
        "name": "Green Gram (Moong)",
        "hindi_name": "मूंग",
        "marathi_name": "मूग",
        "crop_group": "Pulse",
        "temp_min": 25, "temp_max": 35,
        "ph_min": 6.0, "ph_max": 7.5,
        "n_min": 15, "n_max": 25,
        "p_min": 30, "p_max": 40,
        "k_min": 20, "k_max": 30,
        "water_min": 300, "water_max": 500,
        "soil": "Well-drained sandy loam to loam",
        "duration": "60–75 days",
        "seasons": ["kharif", "zaid", "summer"],
        "suggestions": "Use healthy seed and suitable Rhizobium inoculation; avoid waterlogging; timely harvest; monitor yellow mosaic virus and whitefly.",
        "caveats": "Short-duration varieties and seasons differ."
    },
    {
        "id": "black_gram",
        "name": "Black Gram (Urad)",
        "hindi_name": "उड़द",
        "marathi_name": "उडीद",
        "crop_group": "Pulse",
        "temp_min": 25, "temp_max": 35,
        "ph_min": 6.0, "ph_max": 7.5,
        "n_min": 15, "n_max": 25,
        "p_min": 30, "p_max": 40,
        "k_min": 20, "k_max": 30,
        "water_min": 300, "water_max": 500,
        "soil": "Well-drained loam to clay loam",
        "duration": "70–90 days",
        "seasons": ["kharif", "rabi", "summer"],
        "suggestions": "Ensure drainage; use certified seed; monitor yellow mosaic virus, whitefly and leaf spots; avoid excess vegetative growth.",
        "caveats": "Rates are indicative; local package of practices takes priority."
    },
    {
        "id": "lentil",
        "name": "Lentil (Masoor)",
        "hindi_name": "मसूर",
        "marathi_name": "मसूर",
        "crop_group": "Pulse",
        "temp_min": 15, "temp_max": 25,
        "ph_min": 6.0, "ph_max": 8.0,
        "n_min": 20, "n_max": 30,
        "p_min": 40, "p_max": 60,
        "k_min": 20, "k_max": 40,
        "water_min": 300, "water_max": 450,
        "soil": "Well-drained loam to clay loam",
        "duration": "100–120 days",
        "seasons": ["rabi"],
        "suggestions": "Sow in cool season; avoid waterlogging; conserve residual soil moisture; monitor rust and wilt.",
        "caveats": "Often grown on residual moisture; irrigation needs vary."
    },
    {
        "id": "soybean",
        "name": "Soybean",
        "hindi_name": "सोयाबीन",
        "marathi_name": "सोयाबीन",
        "crop_group": "Pulse/Oilseed",
        "temp_min": 20, "temp_max": 30,
        "ph_min": 6.0, "ph_max": 7.5,
        "n_min": 20, "n_max": 30,
        "p_min": 40, "p_max": 80,
        "k_min": 40, "k_max": 60,
        "water_min": 450, "water_max": 700,
        "soil": "Well-drained loam to clay loam",
        "duration": "90–120 days",
        "seasons": ["kharif"],
        "suggestions": "Use certified seed and recommended Bradyrhizobium inoculant; ensure drainage; avoid water stress at flowering/pod filling; monitor girdle beetle and yellow mosaic.",
        "caveats": "N fixation reduces N need; use locally recommended starter N and soil-test-based P/K."
    },
    {
        "id": "groundnut",
        "name": "Groundnut (Peanut)",
        "hindi_name": "मूंगफली",
        "marathi_name": "भुईमूग",
        "crop_group": "Oilseed",
        "temp_min": 22, "temp_max": 30,
        "ph_min": 5.5, "ph_max": 7.0,
        "n_min": 20, "n_max": 30,
        "p_min": 40, "p_max": 60,
        "k_min": 40, "k_max": 60,
        "water_min": 500, "water_max": 700,
        "soil": "Loose, friable, well-drained sandy loam to loam",
        "duration": "100–130 days",
        "seasons": ["kharif", "rabi", "summer"],
        "suggestions": "Maintain friable soil for pegging and pod development; ensure calcium availability as locally advised; avoid waterlogging; monitor leaf spots and rust.",
        "caveats": "Gypsum/calcium recommendation depends on soil test and production system."
    },
    {
        "id": "mustard",
        "name": "Mustard (Sarson / Rai)",
        "hindi_name": "सरसों / राई",
        "marathi_name": "मोहरी",
        "crop_group": "Oilseed",
        "temp_min": 10, "temp_max": 25,
        "ph_min": 6.0, "ph_max": 8.0,
        "n_min": 60, "n_max": 100,
        "p_min": 30, "p_max": 50,
        "k_min": 20, "k_max": 40,
        "water_min": 300, "water_max": 450,
        "soil": "Well-drained loam to sandy loam",
        "duration": "110–140 days",
        "seasons": ["rabi"],
        "suggestions": "Sow at recommended time; avoid moisture stress at flowering and pod filling; monitor aphids and Alternaria blight.",
        "caveats": "Mustard group includes several species and varieties."
    },
    {
        "id": "sunflower",
        "name": "Sunflower",
        "hindi_name": "सूरजमुखी",
        "marathi_name": "सूर्यफूल",
        "crop_group": "Oilseed",
        "temp_min": 20, "temp_max": 30,
        "ph_min": 6.0, "ph_max": 8.0,
        "n_min": 60, "n_max": 100,
        "p_min": 40, "p_max": 60,
        "k_min": 30, "k_max": 60,
        "water_min": 600, "water_max": 1000,
        "soil": "Well-drained loam to clay loam",
        "duration": "90–110 days",
        "seasons": ["kharif", "rabi", "zaid"],
        "suggestions": "Avoid water stress at flowering and seed filling; maintain pollinator activity; monitor head rot and capitulum borer.",
        "caveats": "Water range depends on season and evaporative demand."
    },
    {
        "id": "sesame",
        "name": "Sesame (Til)",
        "hindi_name": "तिल",
        "marathi_name": "तीळ",
        "crop_group": "Oilseed",
        "temp_min": 25, "temp_max": 35,
        "ph_min": 5.5, "ph_max": 7.5,
        "n_min": 30, "n_max": 50,
        "p_min": 20, "p_max": 40,
        "k_min": 20, "k_max": 30,
        "water_min": 300, "water_max": 500,
        "soil": "Well-drained sandy loam to loam",
        "duration": "80–100 days",
        "seasons": ["kharif", "summer", "rabi"],
        "suggestions": "Avoid waterlogging; use timely sowing and weed control; maintain drainage; monitor phyllody and leaf webber.",
        "caveats": "Sensitive to prolonged wet conditions."
    },
    {
        "id": "cotton",
        "name": "Cotton (Kapas)",
        "hindi_name": "कपास",
        "marathi_name": "कापूस",
        "crop_group": "Fibre crop",
        "temp_min": 21, "temp_max": 35,
        "ph_min": 5.5, "ph_max": 8.0,
        "n_min": 80, "n_max": 150,
        "p_min": 40, "p_max": 60,
        "k_min": 40, "k_max": 60,
        "water_min": 700, "water_max": 1300,
        "soil": "Deep, well-drained black cotton soil or suitable loam",
        "duration": "150–180 days",
        "seasons": ["kharif"],
        "suggestions": "Use regionally approved varieties; avoid excessive nitrogen; monitor sucking pests and bollworms; manage irrigation carefully during flowering and boll development.",
        "caveats": "Nutrient and water demand vary by hybrid, soil depth and irrigation."
    },
    {
        "id": "sugarcane",
        "name": "Sugarcane",
        "hindi_name": "गन्ना",
        "marathi_name": "ऊस",
        "crop_group": "Commercial crop",
        "temp_min": 25, "temp_max": 35,
        "ph_min": 6.0, "ph_max": 8.0,
        "n_min": 150, "n_max": 250,
        "p_min": 60, "p_max": 100,
        "k_min": 60, "k_max": 120,
        "water_min": 1500, "water_max": 2500,
        "soil": "Deep, fertile, well-drained loam to clay loam",
        "duration": "10–18 months",
        "seasons": ["kharif", "rabi", "all_season"],
        "suggestions": "Use healthy setts and recommended varieties; apply nutrients in splits; use trash mulching and efficient irrigation; maintain drainage and monitor borers/red rot.",
        "caveats": "Long duration; rates should follow state-specific package and soil test."
    },
    {
        "id": "tomato",
        "name": "Tomato",
        "hindi_name": "टमाटर",
        "marathi_name": "टोमॅटो",
        "crop_group": "Vegetable",
        "temp_min": 18, "temp_max": 30,
        "ph_min": 5.5, "ph_max": 7.0,
        "n_min": 100, "n_max": 150,
        "p_min": 50, "p_max": 80,
        "k_min": 50, "k_max": 100,
        "water_min": 400, "water_max": 800,
        "soil": "Well-drained sandy loam to loam, rich in organic matter",
        "duration": "90–140 days",
        "seasons": ["kharif", "rabi", "zaid", "all_season"],
        "suggestions": "Use healthy seedlings; stake indeterminate types; maintain uniform moisture; rotate crops; monitor early/late blight, bacterial wilt and fruit borer.",
        "caveats": "Nutrient needs vary by open-field/protected cultivation and yield target."
    },
    {
        "id": "potato",
        "name": "Potato",
        "hindi_name": "आलू",
        "marathi_name": "बटाटा",
        "crop_group": "Vegetable",
        "temp_min": 15, "temp_max": 25,
        "ph_min": 5.0, "ph_max": 6.5,
        "n_min": 100, "n_max": 180,
        "p_min": 60, "p_max": 100,
        "k_min": 80, "k_max": 150,
        "water_min": 500, "water_max": 700,
        "soil": "Loose, well-drained sandy loam to loam",
        "duration": "90–120 days",
        "seasons": ["rabi"],
        "suggestions": "Use certified seed tubers; earth up; maintain even moisture during tuber initiation and bulking; avoid excess N late; monitor late blight.",
        "caveats": "Rates vary by cultivar, soil and seed/ware production."
    },
    {
        "id": "onion",
        "name": "Onion",
        "hindi_name": "प्याज़",
        "marathi_name": "कांदा",
        "crop_group": "Vegetable",
        "temp_min": 13, "temp_max": 25,
        "ph_min": 6.0, "ph_max": 7.5,
        "n_min": 80, "n_max": 120,
        "p_min": 40, "p_max": 60,
        "k_min": 40, "k_max": 80,
        "water_min": 350, "water_max": 550,
        "soil": "Well-drained loam to sandy loam",
        "duration": "100–150 days",
        "seasons": ["kharif", "rabi", "late_kharif"],
        "suggestions": "Maintain uniform moisture during bulb development; reduce irrigation near maturity; cure bulbs properly; monitor thrips and purple blotch.",
        "caveats": "Season and storage type strongly affect management."
    },
    {
        "id": "brinjal",
        "name": "Brinjal (Eggplant)",
        "hindi_name": "बैंगन",
        "marathi_name": "वांगी",
        "crop_group": "Vegetable",
        "temp_min": 22, "temp_max": 32,
        "ph_min": 5.5, "ph_max": 7.0,
        "n_min": 100, "n_max": 150,
        "p_min": 50, "p_max": 75,
        "k_min": 50, "k_max": 75,
        "water_min": 500, "water_max": 700,
        "soil": "Well-drained fertile loam",
        "duration": "120–180 days",
        "seasons": ["kharif", "rabi", "zaid", "all_season"],
        "suggestions": "Use healthy seedlings; rotate crops; remove infested shoots/fruits; monitor shoot and fruit borer; avoid waterlogging.",
        "caveats": "Long harvest period; nutrient schedule may be split."
    },
    {
        "id": "cabbage",
        "name": "Cabbage",
        "hindi_name": "पत्ता गोभी",
        "marathi_name": "कोबी",
        "crop_group": "Vegetable",
        "temp_min": 15, "temp_max": 25,
        "ph_min": 5.5, "ph_max": 7.0,
        "n_min": 100, "n_max": 150,
        "p_min": 50, "p_max": 80,
        "k_min": 50, "k_max": 100,
        "water_min": 350, "water_max": 500,
        "soil": "Well-drained fertile loam",
        "duration": "90–120 days",
        "seasons": ["rabi"],
        "suggestions": "Choose season-appropriate varieties; maintain moisture during head formation; monitor diamondback moth and black rot.",
        "caveats": "Rates depend on variety and head size target."
    },
    {
        "id": "cauliflower",
        "name": "Cauliflower",
        "hindi_name": "फूल गोभी",
        "marathi_name": "फ्लॉवर",
        "crop_group": "Vegetable",
        "temp_min": 15, "temp_max": 25,
        "ph_min": 5.5, "ph_max": 7.0,
        "n_min": 100, "n_max": 150,
        "p_min": 50, "p_max": 80,
        "k_min": 50, "k_max": 100,
        "water_min": 350, "water_max": 500,
        "soil": "Well-drained fertile loam",
        "duration": "90–120 days",
        "seasons": ["rabi", "kharif"],
        "suggestions": "Select variety by maturity group and local temperature; maintain steady moisture; monitor curd quality, black rot and borers.",
        "caveats": "Temperature-sensitive; variety selection is critical."
    },
    {
        "id": "okra",
        "name": "Okra (Bhindi)",
        "hindi_name": "भिंडी",
        "marathi_name": "भेंडी",
        "crop_group": "Vegetable",
        "temp_min": 22, "temp_max": 35,
        "ph_min": 6.0, "ph_max": 7.5,
        "n_min": 80, "n_max": 120,
        "p_min": 40, "p_max": 60,
        "k_min": 40, "k_max": 60,
        "water_min": 400, "water_max": 600,
        "soil": "Well-drained sandy loam to loam",
        "duration": "45–65 days to first picking",
        "seasons": ["kharif", "zaid", "summer"],
        "suggestions": "Harvest tender pods frequently; maintain drainage; monitor yellow vein mosaic virus and fruit/shoot borers; use resistant varieties where available.",
        "caveats": "Frequent picking and pest scouting are important."
    },
    {
        "id": "banana",
        "name": "Banana",
        "hindi_name": "केला",
        "marathi_name": "केळी",
        "crop_group": "Fruit",
        "temp_min": 20, "temp_max": 35,
        "ph_min": 5.5, "ph_max": 7.5,
        "n_min": 200, "n_max": 300,
        "p_min": 50, "p_max": 100,
        "k_min": 250, "k_max": 400,
        "water_min": 1200, "water_max": 2200,
        "soil": "Deep, fertile, well-drained loam",
        "duration": "11–15 months",
        "seasons": ["all_season", "kharif"],
        "suggestions": "Use healthy tissue-culture plants or suckers; provide drainage, mulch and drip irrigation; potassium is important; support bunches where needed.",
        "caveats": "Per-hectare annual rates vary by cultivar, plant density and crop cycle."
    },
    {
        "id": "mango",
        "name": "Mango",
        "hindi_name": "आम",
        "marathi_name": "आंबा",
        "crop_group": "Fruit",
        "temp_min": 24, "temp_max": 35,
        "ph_min": 5.5, "ph_max": 7.5,
        "n_min": 100, "n_max": 200,
        "p_min": 50, "p_max": 100,
        "k_min": 100, "k_max": 200,
        "water_min": 750, "water_max": 1200,
        "soil": "Deep, well-drained loam to lateritic soils",
        "duration": "Perennial; bearing from 3–5 years",
        "seasons": ["all_season", "kharif"],
        "suggestions": "Select locally adapted varieties; avoid waterlogging; prune and maintain canopy; monitor hopper, powdery mildew and fruit fly.",
        "caveats": "Fertilizer is often prescribed per tree by age/size, not a single per-ha rate."
    },
    {
        "id": "turmeric",
        "name": "Turmeric",
        "hindi_name": "हल्दी",
        "marathi_name": "हळद",
        "crop_group": "Spice",
        "temp_min": 20, "temp_max": 30,
        "ph_min": 5.5, "ph_max": 7.5,
        "n_min": 60, "n_max": 120,
        "p_min": 40, "p_max": 60,
        "k_min": 60, "k_max": 120,
        "water_min": 1000, "water_max": 1500,
        "soil": "Loose, fertile, well-drained loam rich in organic matter",
        "duration": "7–9 months",
        "seasons": ["kharif"],
        "suggestions": "Use healthy disease-free rhizomes; mulch; maintain moisture but avoid standing water; rotate and monitor rhizome rot.",
        "caveats": "Rates vary by variety, soil and organic manure use."
    },
    {
        "id": "chilli",
        "name": "Chilli",
        "hindi_name": "मिर्च",
        "marathi_name": "मिरची",
        "crop_group": "Spice/Vegetable",
        "temp_min": 20, "temp_max": 30,
        "ph_min": 5.5, "ph_max": 7.0,
        "n_min": 100, "n_max": 150,
        "p_min": 40, "p_max": 60,
        "k_min": 40, "k_max": 80,
        "water_min": 600, "water_max": 900,
        "soil": "Well-drained loam to clay loam",
        "duration": "120–180 days",
        "seasons": ["kharif", "rabi", "zaid", "all_season"],
        "suggestions": "Use healthy seedlings; maintain drainage; monitor thrips, mites, leaf curl and fruit rot; harvest at appropriate maturity.",
        "caveats": "Fresh and dry chilli systems have different nutrient and water needs."
    },
    {
        "id": "pomegranate",
        "name": "Pomegranate",
        "hindi_name": "अनार",
        "marathi_name": "डाळिंब",
        "crop_group": "Fruit",
        "temp_min": 20, "temp_max": 35,
        "ph_min": 5.5, "ph_max": 7.5,
        "n_min": 100, "n_max": 150,
        "p_min": 40, "p_max": 60,
        "k_min": 100, "k_max": 150,
        "water_min": 600, "water_max": 1000,
        "soil": "Well-drained light to medium soils; avoid waterlogging",
        "duration": "Perennial; commercial bearing from 2–3 years",
        "seasons": ["all_season"],
        "suggestions": "Use drip irrigation and regulated water management; prune and sanitize; monitor bacterial blight and fruit cracking; use locally advised bahar treatment.",
        "caveats": "Fertilizer rates vary by tree age, spacing, bahar and yield."
    }
]

def build_crop_entry(c, existing_crops_by_id):
    cid = c["id"]
    # If crop already exists in existing crops, retain detailed stages and schedules while enriching
    existing = existing_crops_by_id.get(cid, {})

    # Determine RDF mid-values
    # Note: Keep exact RDF for the 6 core crops so tests like wheat worked case remain 100% identical!
    if existing and "standard_rdf_kg_ha" in existing:
        rdf = existing["standard_rdf_kg_ha"]
    else:
        rdf = {
            "n": int(round((c["n_min"] + c["n_max"]) / 2.0)),
            "p2o5": int(round((c["p_min"] + c["p_max"]) / 2.0)),
            "k2o": int(round((c["k_min"] + c["k_max"]) / 2.0))
        }

    # Schedules
    if existing and "fertilizer_schedule" in existing:
        sched = existing["fertilizer_schedule"]
    else:
        sched = {
            "basal": {
                "days_after_sowing": 0,
                "n_percent": 33.3,
                "p_percent": 100,
                "k_percent": 50,
                "description": "Basal application at planting/sowing: 1/3 N, full P, and half K."
            },
            "first_top_dress": {
                "days_after_sowing": 30,
                "n_percent": 33.3,
                "p_percent": 0,
                "k_percent": 0,
                "stage": "Active Vegetative",
                "description": "First top dressing with Nitrogen during active vegetative growth."
            },
            "second_top_dress": {
                "days_after_sowing": 60,
                "n_percent": 33.4,
                "p_percent": 0,
                "k_percent": 50,
                "stage": "Reproductive Initiation",
                "description": "Second top dressing before flowering with remaining N and K."
            }
        }

    # Stages
    if existing and "stages" in existing:
        stages = existing["stages"]
    else:
        stages = [
            {
                "stage_id": "establishment",
                "name": "Establishment & Seedling",
                "start_day": 0,
                "end_day": 25,
                "soil_moisture_min_pct": 35,
                "kc_factor": 0.45
            },
            {
                "stage_id": "vegetative",
                "name": "Vegetative & Canopy Development",
                "start_day": 26,
                "end_day": 60,
                "soil_moisture_min_pct": 40,
                "kc_factor": 0.85
            },
            {
                "stage_id": "flowering",
                "name": "Flowering & Fruit/Seed Set",
                "start_day": 61,
                "end_day": 90,
                "soil_moisture_min_pct": 45,
                "kc_factor": 1.15,
                "critical_irrigation": True
            },
            {
                "stage_id": "maturity",
                "name": "Ripening & Maturity",
                "start_day": 91,
                "end_day": 120,
                "soil_moisture_min_pct": 30,
                "kc_factor": 0.65
            }
        ]

    disease_rules = existing.get("disease_risk_rules", [
        {
            "disease_id": f"{cid}_foliar_blight",
            "name": f"{c['name']} Foliar Blight",
            "temp_c_range": [c["temp_min"], c["temp_max"]],
            "humidity_min_pct": 85,
            "consecutive_hours": 30,
            "warning": f"Warm humid weather favors foliar pathogens in {c['name']}."
        }
    ])

    return {
        "id": cid,
        "name": c["name"],
        "hindi_name": c["hindi_name"],
        "marathi_name": c["marathi_name"],
        "crop_group": c["crop_group"],
        "verified": False,
        "source": existing.get("source", "KrishiMitra AI / ICAR Package of Practices (Placeholder, verify against ICAR / state agricultural university package of practices)"),
        "season": c["seasons"],
        "optimum_ranges": {
            "ph": [c["ph_min"], c["ph_max"]],
            "n_kg_ha": [c["n_min"], c["n_max"]],
            "p_kg_ha": [c["p_min"], c["p_max"]],
            "k_kg_ha": [c["k_min"], c["k_max"]],
            "temperature_c": [float(c["temp_min"]), float(c["temp_max"])],
            "rainfall_mm": [c["water_min"], c["water_max"]]
        },
        "standard_rdf_kg_ha": rdf,
        "seasonal_water_requirement_mm": [c["water_min"], c["water_max"]],
        "preferred_soil_drainage": c["soil"],
        "duration": c["duration"],
        "practical_suggestions": c["suggestions"],
        "important_caveats": c["caveats"],
        "fertilizer_schedule": sched,
        "stages": stages,
        "disease_risk_rules": disease_rules
    }

def main():
    crops_path = os.path.join(DATA_DIR, "crops.json")
    with open(crops_path, "r", encoding="utf-8") as f:
        existing_data = json.load(f)

    existing_crops_by_id = {c["id"]: c for c in existing_data.get("crops", [])}

    updated_crops = []
    for c in CROPS_RAW:
        entry = build_crop_entry(c, existing_crops_by_id)
        updated_crops.append(entry)

    new_data = {
        "_disclaimer": "Advisory only. Confirm with your local KVK / soil testing lab.",
        "_source_note": "KrishiMitra AI Indian Crop Knowledge Base (30 crops) - compiled for precision agricultural prototyping and preliminary screening.",
        "total_crops": len(updated_crops),
        "crops": updated_crops
    }

    with open(crops_path, "w", encoding="utf-8") as f:
        json.dump(new_data, f, indent=2, ensure_ascii=False)

    print(f"Successfully updated {crops_path} with {len(updated_crops)} crops!")

if __name__ == "__main__":
    main()
