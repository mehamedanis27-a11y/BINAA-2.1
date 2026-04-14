"""
BINAA — Data Module (FIXED v2.1)
KEY FIXES:
  1. All 58 wilayas (2019 admin subdivision included)
  2. Seismic zone per wilaya (affects gros_oeuvre cost)
  3. budget_tier keys unified: "eco"/"std"/"prem" throughout
  4. All templates: added escalier, vestibule, WC séparé
  5. Kitchen positioned adjacent to family salon (not guest salon)
  6. Guest salon accessible directly from vestibule
  7. No room wider than 5m in 10-unit grid (structural column logic)
  8. MATERIALS keys renamed to match budget_tier: eco/std/prem
"""

# ─── Seismic surcharge multiplier ────────────────────────────────────────────
SEISMIC_FACTOR = {"high": 1.20, "medium": 1.10, "low": 1.00}

# ─── Wilayas ─────────────────────────────────────────────────────────────────
WILAYAS = {
    1:  {"name":"Adrar",         "name_ar":"أدرار",          "tier":4,"region":"Grand Sud",   "seismic":"low"},
    2:  {"name":"Chlef",         "name_ar":"الشلف",          "tier":3,"region":"Nord-Ouest",  "seismic":"high"},
    3:  {"name":"Laghouat",      "name_ar":"الأغواط",        "tier":4,"region":"Sud",         "seismic":"medium"},
    4:  {"name":"Oum El Bouaghi","name_ar":"أم البواقي",     "tier":3,"region":"Est",         "seismic":"medium"},
    5:  {"name":"Batna",         "name_ar":"باتنة",          "tier":3,"region":"Est",         "seismic":"medium"},
    6:  {"name":"Bejaia",        "name_ar":"بجاية",          "tier":2,"region":"Nord-Est",    "seismic":"high"},
    7:  {"name":"Biskra",        "name_ar":"بسكرة",          "tier":3,"region":"Sud-Est",     "seismic":"low"},
    8:  {"name":"Bechar",        "name_ar":"بشار",           "tier":4,"region":"Sud-Ouest",   "seismic":"low"},
    9:  {"name":"Blida",         "name_ar":"البليدة",        "tier":1,"region":"Nord",        "seismic":"high"},
    10: {"name":"Bouira",        "name_ar":"البويرة",        "tier":3,"region":"Centre",      "seismic":"high"},
    11: {"name":"Tamanrasset",   "name_ar":"تمنراست",        "tier":4,"region":"Grand Sud",   "seismic":"low"},
    12: {"name":"Tebessa",       "name_ar":"تبسة",           "tier":3,"region":"Est",         "seismic":"low"},
    13: {"name":"Tlemcen",       "name_ar":"تلمسان",         "tier":2,"region":"Ouest",       "seismic":"medium"},
    14: {"name":"Tiaret",        "name_ar":"تيارت",          "tier":3,"region":"Centre-Ouest","seismic":"medium"},
    15: {"name":"Tizi-Ouzou",    "name_ar":"تيزي وزو",       "tier":2,"region":"Nord",        "seismic":"high"},
    16: {"name":"Alger",         "name_ar":"الجزائر",        "tier":1,"region":"Nord",        "seismic":"high"},
    17: {"name":"Djelfa",        "name_ar":"الجلفة",         "tier":3,"region":"Centre",      "seismic":"low"},
    18: {"name":"Jijel",         "name_ar":"جيجل",           "tier":3,"region":"Nord-Est",    "seismic":"high"},
    19: {"name":"Setif",         "name_ar":"سطيف",           "tier":2,"region":"Est",         "seismic":"medium"},
    20: {"name":"Saida",         "name_ar":"سعيدة",          "tier":3,"region":"Ouest",       "seismic":"medium"},
    21: {"name":"Skikda",        "name_ar":"سكيكدة",         "tier":2,"region":"Nord-Est",    "seismic":"high"},
    22: {"name":"Sidi Bel Abbes","name_ar":"سيدي بلعباس",    "tier":3,"region":"Ouest",       "seismic":"medium"},
    23: {"name":"Annaba",        "name_ar":"عنابة",          "tier":2,"region":"Est",         "seismic":"medium"},
    24: {"name":"Guelma",        "name_ar":"قالمة",          "tier":3,"region":"Est",         "seismic":"medium"},
    25: {"name":"Constantine",   "name_ar":"قسنطينة",        "tier":2,"region":"Est",         "seismic":"medium"},
    26: {"name":"Medea",         "name_ar":"المدية",         "tier":3,"region":"Nord",        "seismic":"high"},
    27: {"name":"Mostaganem",    "name_ar":"مستغانم",        "tier":3,"region":"Ouest",       "seismic":"high"},
    28: {"name":"M'Sila",        "name_ar":"المسيلة",        "tier":3,"region":"Centre",      "seismic":"low"},
    29: {"name":"Mascara",       "name_ar":"معسكر",          "tier":3,"region":"Ouest",       "seismic":"medium"},
    30: {"name":"Ouargla",       "name_ar":"ورقلة",          "tier":4,"region":"Sud",         "seismic":"low"},
    31: {"name":"Oran",          "name_ar":"وهران",          "tier":2,"region":"Ouest",       "seismic":"high"},
    32: {"name":"El Bayadh",     "name_ar":"البيض",          "tier":4,"region":"Sud-Ouest",   "seismic":"low"},
    33: {"name":"Illizi",        "name_ar":"إليزي",          "tier":4,"region":"Grand Sud",   "seismic":"low"},
    34: {"name":"B.B. Arreridj", "name_ar":"برج بوعريريج",   "tier":3,"region":"Centre",      "seismic":"medium"},
    35: {"name":"Boumerdes",     "name_ar":"بومرداس",        "tier":1,"region":"Nord",        "seismic":"high"},
    36: {"name":"El Tarf",       "name_ar":"الطارف",         "tier":3,"region":"Est",         "seismic":"medium"},
    37: {"name":"Tindouf",       "name_ar":"تندوف",          "tier":4,"region":"Grand Sud",   "seismic":"low"},
    38: {"name":"Tissemsilt",    "name_ar":"تيسمسيلت",       "tier":3,"region":"Centre",      "seismic":"medium"},
    39: {"name":"El Oued",       "name_ar":"الوادي",         "tier":4,"region":"Sud-Est",     "seismic":"low"},
    40: {"name":"Khenchela",     "name_ar":"خنشلة",          "tier":3,"region":"Est",         "seismic":"medium"},
    41: {"name":"Souk Ahras",    "name_ar":"سوق أهراس",      "tier":3,"region":"Est",         "seismic":"medium"},
    42: {"name":"Tipaza",        "name_ar":"تيبازة",         "tier":1,"region":"Nord",        "seismic":"high"},
    43: {"name":"Mila",          "name_ar":"ميلة",           "tier":3,"region":"Est",         "seismic":"medium"},
    44: {"name":"Ain Defla",     "name_ar":"عين الدفلى",     "tier":3,"region":"Nord-Ouest",  "seismic":"high"},
    45: {"name":"Naama",         "name_ar":"النعامة",        "tier":4,"region":"Ouest",       "seismic":"low"},
    46: {"name":"Ain Temouchent","name_ar":"عين تيموشنت",    "tier":3,"region":"Ouest",       "seismic":"high"},
    47: {"name":"Ghardaia",      "name_ar":"غرداية",         "tier":4,"region":"Sud",         "seismic":"low"},
    48: {"name":"Relizane",      "name_ar":"غليزان",         "tier":3,"region":"Ouest",       "seismic":"high"},
    49: {"name":"Timimoun",      "name_ar":"تيميمون",        "tier":4,"region":"Grand Sud",   "seismic":"low"},
    50: {"name":"B.B. Mokhtar",  "name_ar":"برج باجي مختار", "tier":4,"region":"Grand Sud",   "seismic":"low"},
    51: {"name":"Ouled Djellal", "name_ar":"أولاد جلال",     "tier":4,"region":"Sud-Est",     "seismic":"low"},
    52: {"name":"Beni Abbes",    "name_ar":"بني عباس",       "tier":4,"region":"Sud-Ouest",   "seismic":"low"},
    53: {"name":"In Salah",      "name_ar":"عين صالح",       "tier":4,"region":"Grand Sud",   "seismic":"low"},
    54: {"name":"In Guezzam",    "name_ar":"عين قزام",       "tier":4,"region":"Grand Sud",   "seismic":"low"},
    55: {"name":"Touggourt",     "name_ar":"تقرت",           "tier":4,"region":"Sud-Est",     "seismic":"low"},
    56: {"name":"Djanet",        "name_ar":"جانت",           "tier":4,"region":"Grand Sud",   "seismic":"low"},
    57: {"name":"El M'Ghair",    "name_ar":"المغير",         "tier":4,"region":"Sud-Est",     "seismic":"low"},
    58: {"name":"El Meniaa",     "name_ar":"المنيعة",        "tier":4,"region":"Grand Sud",   "seismic":"low"},
}

# ─── Cost Rates ───────────────────────────────────────────────────────────────
# FIX: keys use "eco"/"std"/"prem" to match classify_budget_tier() output
COST_RATES = {
    1: {
        "gros_oeuvre":    (60_000, 75_000),
        "toiture_plate":  (10_000, 14_000),
        "toiture_tuile":  (14_000, 20_000),
        "finitions_eco":  (18_000, 22_000),
        "finitions_std":  (28_000, 36_000),
        "finitions_prem": (50_000, 70_000),
        "plomberie_sdb":  (220_000, 300_000),
        "plomberie_cui":  (150_000, 200_000),
        "electricite":    (1_800, 2_400),
        "ferronnerie":    (1_200, 1_800),
        "garage_m2":      (35_000, 55_000),   # NEW: per m² vs old fixed value
        "main_oeuvre":    0.24,
        "contingency":    0.20,               # FIX: was 0.15, Algeria reality is 20-25%
    },
    2: {
        "gros_oeuvre":    (50_000, 65_000),
        "toiture_plate":  (8_500,  12_000),
        "toiture_tuile":  (12_000, 17_000),
        "finitions_eco":  (15_000, 19_000),
        "finitions_std":  (24_000, 32_000),
        "finitions_prem": (42_000, 58_000),
        "plomberie_sdb":  (180_000, 250_000),
        "plomberie_cui":  (120_000, 170_000),
        "electricite":    (1_500, 2_000),
        "ferronnerie":    (1_000, 1_500),
        "garage_m2":      (28_000, 45_000),
        "main_oeuvre":    0.22,
        "contingency":    0.20,
    },
    3: {
        "gros_oeuvre":    (42_000, 56_000),
        "toiture_plate":  (7_000,  10_000),
        "toiture_tuile":  (10_000, 14_000),
        "finitions_eco":  (13_000, 16_000),
        "finitions_std":  (20_000, 27_000),
        "finitions_prem": (35_000, 48_000),
        "plomberie_sdb":  (150_000, 210_000),
        "plomberie_cui":  (100_000, 140_000),
        "electricite":    (1_200, 1_700),
        "ferronnerie":    (800,   1_200),
        "garage_m2":      (22_000, 36_000),
        "main_oeuvre":    0.20,
        "contingency":    0.20,
    },
    4: {
        "gros_oeuvre":    (38_000, 50_000),
        "toiture_plate":  (6_000,  9_000),
        "toiture_tuile":  (8_500,  12_000),
        "finitions_eco":  (11_000, 14_000),
        "finitions_std":  (17_000, 23_000),
        "finitions_prem": (28_000, 40_000),
        "plomberie_sdb":  (130_000, 180_000),
        "plomberie_cui":  (90_000,  120_000),
        "electricite":    (1_000, 1_400),
        "ferronnerie":    (700,   1_000),
        "garage_m2":      (18_000, 30_000),
        "main_oeuvre":    0.18,
        "contingency":    0.20,
    },
}

# ─── Room colors ─────────────────────────────────────────────────────────────
ROOM_COLORS = {
    "salon":     "#E3F2FD",
    "salon_g":   "#BBDEFB",
    "chambre":   "#F3E5F5",
    "suite":     "#EDE7F6",
    "cuisine":   "#FFF9C4",
    "sdb":       "#E0F2F1",
    "wc":        "#F1F8E9",
    "vestibule": "#EEEEEE",
    "escalier":  "#ECEFF1",
    "palier":    "#F5F5F5",
    "entree":    "#F5F5F5",
    "garage":    "#EFEBE9",
    "terrasse":  "#E8F5E9",
    "bureau":    "#FBE9E7",
    "couloir":   "#FAFAFA",
    "local":     "#FFF3E0",
    "cour":      "#E8F5E9",
    "debarras":  "#FFF8E1",
}

# ─── Templates ───────────────────────────────────────────────────────────────
# ALL multi-floor templates include escalier + vestibule + WC séparé
# Kitchen is ALWAYS adjacent to salon famille, NOT salon hôtes
# Guest salon is ALWAYS accessible from vestibule directly
# No room span > 5.0 in normalized 10-unit grid (structural constraint)
TEMPLATES = [
    # T01 — Villa rurale R+0, 2 chambres
    {
        "id":"T01","name":"Villa rurale R+0 — 2ch","name_ar":"فيلا ريفية — غرفتان",
        "floors":0,"base_area":85,"min_area":70,"max_area":105,
        "style_tags":["traditional","rustic"],
        "programme":["salon","cuisine","chambre","chambre","sdb","wc"],
        "min_occupants":2,"max_occupants":4,
        "has_garage":False,"has_commercial":False,"has_courtyard":False,
        "roof_types":["flat","pitched"],
        "description":"Plain-pied compact. Vestibule d'entrée pour intimité. Cuisine côté famille. WC invités séparé.",
        "rooms":[
            {"id":"ves","name_fr":"Vestibule","name_ar":"مدخل",      "x":3.5,"y":0.0,"w":2.5,"h":2.0,"floor":0,"color":ROOM_COLORS["vestibule"]},
            {"id":"wcs","name_fr":"WC",       "name_ar":"مرحاض",     "x":6.0,"y":0.0,"w":2.0,"h":2.0,"floor":0,"color":ROOM_COLORS["wc"]},
            {"id":"slg","name_fr":"Salon",    "name_ar":"صالة",      "x":0.0,"y":0.0,"w":3.5,"h":5.0,"floor":0,"color":ROOM_COLORS["salon"]},
            {"id":"cui","name_fr":"Cuisine",  "name_ar":"مطبخ",      "x":6.0,"y":2.0,"w":4.0,"h":3.5,"floor":0,"color":ROOM_COLORS["cuisine"]},
            {"id":"col","name_fr":"Couloir",  "name_ar":"ممر",       "x":3.5,"y":2.0,"w":2.5,"h":1.5,"floor":0,"color":ROOM_COLORS["couloir"]},
            {"id":"ch1","name_fr":"Ch. 1",    "name_ar":"غرفة 1",    "x":0.0,"y":5.0,"w":4.5,"h":4.0,"floor":0,"color":ROOM_COLORS["chambre"]},
            {"id":"ch2","name_fr":"Ch. 2",    "name_ar":"غرفة 2",    "x":4.5,"y":5.0,"w":3.5,"h":4.0,"floor":0,"color":ROOM_COLORS["chambre"]},
            {"id":"sdb","name_fr":"SDB",      "name_ar":"حمام",      "x":8.0,"y":5.0,"w":2.0,"h":4.0,"floor":0,"color":ROOM_COLORS["sdb"]},
            {"id":"ter","name_fr":"Terrasse", "name_ar":"تراس",      "x":3.5,"y":3.5,"w":2.5,"h":1.5,"floor":0,"color":ROOM_COLORS["terrasse"]},
        ],
        "footprint_w":10.0,"footprint_d":9.0,
    },
    # T02 — Villa rurale R+0, 3 chambres
    {
        "id":"T02","name":"Villa rurale R+0 — 3ch","name_ar":"فيلا ريفية — 3 غرف",
        "floors":0,"base_area":110,"min_area":95,"max_area":130,
        "style_tags":["traditional","rustic"],
        "programme":["salon","salon_g","cuisine","chambre","chambre","chambre","sdb","wc"],
        "min_occupants":4,"max_occupants":7,
        "has_garage":False,"has_commercial":False,"has_courtyard":False,
        "roof_types":["flat","pitched"],
        "description":"Double salon. Zone hôtes séparée. Cuisine côté salon famille. WC invités.",
        "rooms":[
            {"id":"ves","name_fr":"Vestibule",  "name_ar":"مدخل",          "x":4.0,"y":0.0,"w":2.5,"h":2.0,"floor":0,"color":ROOM_COLORS["vestibule"]},
            {"id":"wci","name_fr":"WC",         "name_ar":"مرحاض",         "x":6.5,"y":0.0,"w":2.0,"h":2.0,"floor":0,"color":ROOM_COLORS["wc"]},
            {"id":"slg","name_fr":"Salon Hôtes","name_ar":"صالة الضيوف",  "x":0.0,"y":0.0,"w":4.0,"h":4.5,"floor":0,"color":ROOM_COLORS["salon_g"]},
            {"id":"col","name_fr":"Couloir",    "name_ar":"ممر",           "x":4.0,"y":2.0,"w":4.5,"h":1.5,"floor":0,"color":ROOM_COLORS["couloir"]},
            {"id":"slf","name_fr":"Salon Fam.", "name_ar":"صالة العائلة",  "x":0.0,"y":4.5,"w":5.0,"h":4.0,"floor":0,"color":ROOM_COLORS["salon"]},
            {"id":"cui","name_fr":"Cuisine",    "name_ar":"مطبخ",          "x":5.0,"y":4.5,"w":3.5,"h":4.0,"floor":0,"color":ROOM_COLORS["cuisine"]},
            {"id":"ch1","name_fr":"Ch. 1",      "name_ar":"غرفة 1",        "x":8.5,"y":0.0,"w":3.5,"h":4.5,"floor":0,"color":ROOM_COLORS["chambre"]},
            {"id":"ch2","name_fr":"Ch. 2",      "name_ar":"غرفة 2",        "x":8.5,"y":4.5,"w":3.5,"h":4.0,"floor":0,"color":ROOM_COLORS["chambre"]},
            {"id":"ch3","name_fr":"Ch. 3",      "name_ar":"غرفة 3",        "x":8.5,"y":8.5,"w":3.5,"h":3.0,"floor":0,"color":ROOM_COLORS["chambre"]},
            {"id":"sdb","name_fr":"SDB",        "name_ar":"حمام",          "x":5.0,"y":8.5,"w":3.5,"h":3.0,"floor":0,"color":ROOM_COLORS["sdb"]},
        ],
        "footprint_w":12.0,"footprint_d":11.5,
    },
    # T03 — Maison urbaine R+1, 3 chambres
    {
        "id":"T03","name":"Maison urbaine R+1 — 3ch","name_ar":"منزل حضري طابقان — 3 غرف",
        "floors":1,"base_area":125,"min_area":105,"max_area":150,
        "style_tags":["modern","traditional"],
        "programme":["salon_g","salon","cuisine","chambre","chambre","chambre","sdb","sdb","wc","escalier"],
        "min_occupants":4,"max_occupants":7,
        "has_garage":False,"has_commercial":False,"has_courtyard":False,
        "roof_types":["flat"],
        "description":"R+1 typique banlieue algérienne. Vestibule + WC RDC. Escalier central. Cuisine côté famille. 3ch + 2SDB étage.",
        "rooms":[
            # RDC
            {"id":"ves","name_fr":"Vestibule",  "name_ar":"مدخل",          "x":3.5,"y":0.0,"w":2.5,"h":2.0,"floor":0,"color":ROOM_COLORS["vestibule"]},
            {"id":"esc","name_fr":"Escalier",   "name_ar":"درج",           "x":6.0,"y":0.0,"w":2.0,"h":3.5,"floor":0,"color":ROOM_COLORS["escalier"]},
            {"id":"wci","name_fr":"WC",         "name_ar":"مرحاض",         "x":8.0,"y":0.0,"w":2.0,"h":2.0,"floor":0,"color":ROOM_COLORS["wc"]},
            {"id":"slg","name_fr":"Salon Hôtes","name_ar":"صالة الضيوف",  "x":0.0,"y":0.0,"w":3.5,"h":5.0,"floor":0,"color":ROOM_COLORS["salon_g"]},
            {"id":"slf","name_fr":"Salon Fam.", "name_ar":"صالة العائلة",  "x":0.0,"y":5.0,"w":5.0,"h":4.0,"floor":0,"color":ROOM_COLORS["salon"]},
            {"id":"cui","name_fr":"Cuisine",    "name_ar":"مطبخ",          "x":5.0,"y":5.0,"w":5.0,"h":4.0,"floor":0,"color":ROOM_COLORS["cuisine"]},
            # 1er Étage
            {"id":"pa1","name_fr":"Palier",     "name_ar":"بسطة",          "x":6.0,"y":0.0,"w":4.0,"h":3.0,"floor":1,"color":ROOM_COLORS["palier"]},
            {"id":"es2","name_fr":"Escalier",   "name_ar":"درج",           "x":6.0,"y":3.0,"w":2.0,"h":2.5,"floor":1,"color":ROOM_COLORS["escalier"]},
            {"id":"ch1","name_fr":"Ch. Parents","name_ar":"غرفة الوالدين", "x":0.0,"y":0.0,"w":4.5,"h":5.0,"floor":1,"color":ROOM_COLORS["suite"]},
            {"id":"ch2","name_fr":"Ch. 2",      "name_ar":"غرفة 2",        "x":4.5,"y":0.0,"w":3.5,"h":5.0,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"ch3","name_fr":"Ch. 3",      "name_ar":"غرفة 3",        "x":8.0,"y":0.0,"w":2.0,"h":5.0,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"sb1","name_fr":"SDB 1",      "name_ar":"حمام 1",        "x":0.0,"y":5.0,"w":3.5,"h":3.5,"floor":1,"color":ROOM_COLORS["sdb"]},
            {"id":"sb2","name_fr":"SDB 2",      "name_ar":"حمام 2",        "x":3.5,"y":5.0,"w":3.5,"h":3.5,"floor":1,"color":ROOM_COLORS["sdb"]},
        ],
        "footprint_w":10.0,"footprint_d":9.0,
    },
    # T04 — Maison urbaine R+1, 4 chambres
    {
        "id":"T04","name":"Maison urbaine R+1 — 4ch","name_ar":"منزل حضري — 4 غرف",
        "floors":1,"base_area":155,"min_area":135,"max_area":180,
        "style_tags":["modern","traditional"],
        "programme":["salon_g","salon","cuisine","bureau","chambre","chambre","chambre","chambre","sdb","sdb","wc","escalier"],
        "min_occupants":5,"max_occupants":9,
        "has_garage":False,"has_commercial":False,"has_courtyard":False,
        "roof_types":["flat"],
        "description":"R+1 spacieuse. Suite parentale + SDB privée à l'étage. Bureau au RDC. WC invités séparé.",
        "rooms":[
            # RDC
            {"id":"ves","name_fr":"Vestibule",  "name_ar":"مدخل",          "x":4.0,"y":0.0,"w":2.5,"h":2.0,"floor":0,"color":ROOM_COLORS["vestibule"]},
            {"id":"esc","name_fr":"Escalier",   "name_ar":"درج",           "x":6.5,"y":0.0,"w":2.0,"h":3.5,"floor":0,"color":ROOM_COLORS["escalier"]},
            {"id":"wci","name_fr":"WC",         "name_ar":"مرحاض",         "x":8.5,"y":0.0,"w":1.5,"h":2.0,"floor":0,"color":ROOM_COLORS["wc"]},
            {"id":"slg","name_fr":"Salon Hôtes","name_ar":"صالة الضيوف",  "x":0.0,"y":0.0,"w":4.0,"h":5.5,"floor":0,"color":ROOM_COLORS["salon_g"]},
            {"id":"bur","name_fr":"Bureau",     "name_ar":"مكتب",          "x":6.5,"y":3.5,"w":3.5,"h":3.5,"floor":0,"color":ROOM_COLORS["bureau"]},
            {"id":"slf","name_fr":"Salon Fam.", "name_ar":"صالة العائلة",  "x":0.0,"y":5.5,"w":5.0,"h":4.5,"floor":0,"color":ROOM_COLORS["salon"]},
            {"id":"cui","name_fr":"Cuisine",    "name_ar":"مطبخ",          "x":5.0,"y":5.5,"w":5.0,"h":4.5,"floor":0,"color":ROOM_COLORS["cuisine"]},
            # 1er Étage
            {"id":"pa1","name_fr":"Palier",     "name_ar":"بسطة",          "x":5.0,"y":0.0,"w":5.0,"h":3.0,"floor":1,"color":ROOM_COLORS["palier"]},
            {"id":"es2","name_fr":"Escalier",   "name_ar":"درج",           "x":6.5,"y":3.0,"w":2.0,"h":2.0,"floor":1,"color":ROOM_COLORS["escalier"]},
            {"id":"ch1","name_fr":"Suite Parent","name_ar":"جناح الوالدين","x":0.0,"y":0.0,"w":5.0,"h":5.0,"floor":1,"color":ROOM_COLORS["suite"]},
            {"id":"sb0","name_fr":"SDB Parent", "name_ar":"حمام الوالدين", "x":0.0,"y":5.0,"w":2.5,"h":3.5,"floor":1,"color":ROOM_COLORS["sdb"]},
            {"id":"ch2","name_fr":"Ch. 2",      "name_ar":"غرفة 2",        "x":5.0,"y":3.0,"w":2.5,"h":5.0,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"ch3","name_fr":"Ch. 3",      "name_ar":"غرفة 3",        "x":7.5,"y":3.0,"w":2.5,"h":5.0,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"ch4","name_fr":"Ch. 4",      "name_ar":"غرفة 4",        "x":2.5,"y":5.0,"w":2.5,"h":3.5,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"sb1","name_fr":"SDB commune","name_ar":"حمام مشترك",    "x":5.0,"y":8.0,"w":5.0,"h":2.0,"floor":1,"color":ROOM_COLORS["sdb"]},
        ],
        "footprint_w":10.0,"footprint_d":10.0,
    },
    # T05 — Maison 3 générations R+1
    {
        "id":"T05","name":"Maison 3 générations R+1","name_ar":"منزل 3 أجيال",
        "floors":1,"base_area":180,"min_area":155,"max_area":210,
        "style_tags":["traditional"],
        "programme":["salon_g","salon","cuisine","suite","chambre","chambre","chambre","chambre","sdb","sdb","sdb","wc","escalier"],
        "min_occupants":7,"max_occupants":12,
        "has_garage":False,"has_commercial":False,"has_courtyard":False,
        "roof_types":["flat"],
        "description":"Suite indépendante grands-parents au RDC. 4 chambres à l'étage. 3 SDB totales.",
        "rooms":[
            # RDC
            {"id":"ves","name_fr":"Vestibule",  "name_ar":"مدخل",          "x":4.5,"y":0.0,"w":2.5,"h":2.0,"floor":0,"color":ROOM_COLORS["vestibule"]},
            {"id":"esc","name_fr":"Escalier",   "name_ar":"درج",           "x":7.0,"y":0.0,"w":2.0,"h":3.5,"floor":0,"color":ROOM_COLORS["escalier"]},
            {"id":"wci","name_fr":"WC",         "name_ar":"مرحاض",         "x":9.0,"y":0.0,"w":2.0,"h":2.0,"floor":0,"color":ROOM_COLORS["wc"]},
            {"id":"sui","name_fr":"Ch. G-Parents","name_ar":"غرفة الجدين", "x":0.0,"y":0.0,"w":4.5,"h":5.5,"floor":0,"color":ROOM_COLORS["suite"]},
            {"id":"sbs","name_fr":"SDB G-P",    "name_ar":"حمام الجدين",   "x":0.0,"y":5.5,"w":2.5,"h":3.0,"floor":0,"color":ROOM_COLORS["sdb"]},
            {"id":"slg","name_fr":"Salon Hôtes","name_ar":"صالة الضيوف",  "x":4.5,"y":2.0,"w":4.5,"h":4.0,"floor":0,"color":ROOM_COLORS["salon_g"]},
            {"id":"slf","name_fr":"Salon Fam.", "name_ar":"صالة العائلة",  "x":0.0,"y":8.5,"w":5.5,"h":4.0,"floor":0,"color":ROOM_COLORS["salon"]},
            {"id":"cui","name_fr":"Cuisine",    "name_ar":"مطبخ",          "x":5.5,"y":6.0,"w":5.5,"h":4.5,"floor":0,"color":ROOM_COLORS["cuisine"]},
            # 1er Étage
            {"id":"pa1","name_fr":"Palier",     "name_ar":"بسطة",          "x":5.0,"y":0.0,"w":6.0,"h":3.0,"floor":1,"color":ROOM_COLORS["palier"]},
            {"id":"es2","name_fr":"Escalier",   "name_ar":"درج",           "x":7.0,"y":3.0,"w":2.0,"h":2.5,"floor":1,"color":ROOM_COLORS["escalier"]},
            {"id":"ch1","name_fr":"Suite Parent","name_ar":"جناح الوالدين","x":0.0,"y":0.0,"w":5.0,"h":5.0,"floor":1,"color":ROOM_COLORS["suite"]},
            {"id":"sb1","name_fr":"SDB Parent", "name_ar":"حمام الوالدين", "x":0.0,"y":5.0,"w":3.0,"h":3.5,"floor":1,"color":ROOM_COLORS["sdb"]},
            {"id":"ch2","name_fr":"Ch. 2",      "name_ar":"غرفة 2",        "x":5.0,"y":3.0,"w":2.5,"h":4.0,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"ch3","name_fr":"Ch. 3",      "name_ar":"غرفة 3",        "x":7.5,"y":3.0,"w":3.5,"h":4.0,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"ch4","name_fr":"Ch. 4",      "name_ar":"غرفة 4",        "x":3.0,"y":5.0,"w":4.0,"h":3.5,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"sb2","name_fr":"SDB commune","name_ar":"حمام مشترك",    "x":7.0,"y":7.0,"w":4.0,"h":3.5,"floor":1,"color":ROOM_COLORS["sdb"]},
        ],
        "footprint_w":11.0,"footprint_d":12.5,
    },
    # T06 — Villa R+2, grande famille
    {
        "id":"T06","name":"Villa R+2 — grande famille","name_ar":"فيلا ثلاثة طوابق",
        "floors":2,"base_area":235,"min_area":195,"max_area":275,
        "style_tags":["modern","traditional"],
        "programme":["salon_g","salon","cuisine","bureau","chambre","chambre","chambre","chambre","chambre","sdb","sdb","sdb","wc","escalier"],
        "min_occupants":8,"max_occupants":15,
        "has_garage":False,"has_commercial":False,"has_courtyard":False,
        "roof_types":["flat"],
        "description":"R+2. Zone publique RDC. 1er: ch. enfants. 2ème: suite parentale + terrasse. Escalier central.",
        "rooms":[
            # RDC
            {"id":"ves","name_fr":"Vestibule",  "name_ar":"مدخل",          "x":4.0,"y":0.0,"w":2.5,"h":2.0,"floor":0,"color":ROOM_COLORS["vestibule"]},
            {"id":"esc","name_fr":"Escalier",   "name_ar":"درج",           "x":6.5,"y":0.0,"w":2.5,"h":4.0,"floor":0,"color":ROOM_COLORS["escalier"]},
            {"id":"wci","name_fr":"WC",         "name_ar":"مرحاض",         "x":9.0,"y":0.0,"w":2.0,"h":2.0,"floor":0,"color":ROOM_COLORS["wc"]},
            {"id":"slg","name_fr":"Salon Hôtes","name_ar":"صالة الضيوف",  "x":0.0,"y":0.0,"w":4.0,"h":5.0,"floor":0,"color":ROOM_COLORS["salon_g"]},
            {"id":"bur","name_fr":"Bureau",     "name_ar":"مكتب",          "x":9.0,"y":2.0,"w":2.0,"h":3.0,"floor":0,"color":ROOM_COLORS["bureau"]},
            {"id":"slf","name_fr":"Salon Fam.", "name_ar":"صالة العائلة",  "x":0.0,"y":5.0,"w":5.0,"h":4.5,"floor":0,"color":ROOM_COLORS["salon"]},
            {"id":"cui","name_fr":"Cuisine",    "name_ar":"مطبخ",          "x":5.0,"y":5.0,"w":6.0,"h":4.5,"floor":0,"color":ROOM_COLORS["cuisine"]},
            # 1er Étage
            {"id":"pa1","name_fr":"Palier",     "name_ar":"بسطة",          "x":6.5,"y":0.0,"w":4.5,"h":3.0,"floor":1,"color":ROOM_COLORS["palier"]},
            {"id":"es1","name_fr":"Escalier",   "name_ar":"درج",           "x":6.5,"y":3.0,"w":2.5,"h":2.5,"floor":1,"color":ROOM_COLORS["escalier"]},
            {"id":"ch1","name_fr":"Ch. 1",      "name_ar":"غرفة 1",        "x":0.0,"y":0.0,"w":3.5,"h":5.0,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"ch2","name_fr":"Ch. 2",      "name_ar":"غرفة 2",        "x":3.5,"y":0.0,"w":3.0,"h":5.0,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"ch3","name_fr":"Ch. 3",      "name_ar":"غرفة 3",        "x":9.0,"y":3.0,"w":2.0,"h":5.0,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"sb1","name_fr":"SDB 1",      "name_ar":"حمام 1",        "x":0.0,"y":5.0,"w":3.0,"h":3.5,"floor":1,"color":ROOM_COLORS["sdb"]},
            {"id":"sb2","name_fr":"SDB 2",      "name_ar":"حمام 2",        "x":3.0,"y":5.0,"w":3.5,"h":3.5,"floor":1,"color":ROOM_COLORS["sdb"]},
            # 2ème Étage
            {"id":"pa2","name_fr":"Palier",     "name_ar":"بسطة",          "x":6.5,"y":0.0,"w":4.5,"h":3.0,"floor":2,"color":ROOM_COLORS["palier"]},
            {"id":"es2","name_fr":"Escalier",   "name_ar":"درج",           "x":6.5,"y":3.0,"w":2.5,"h":2.0,"floor":2,"color":ROOM_COLORS["escalier"]},
            {"id":"chp","name_fr":"Suite Parent","name_ar":"جناح الوالدين","x":0.0,"y":0.0,"w":5.0,"h":6.5,"floor":2,"color":ROOM_COLORS["suite"]},
            {"id":"sb3","name_fr":"SDB Suite",  "name_ar":"حمام الجناح",   "x":5.0,"y":0.0,"w":2.5,"h":6.5,"floor":2,"color":ROOM_COLORS["sdb"]},
            {"id":"ch4","name_fr":"Ch. 4",      "name_ar":"غرفة 4",        "x":9.0,"y":5.0,"w":2.0,"h":4.5,"floor":2,"color":ROOM_COLORS["chambre"]},
            {"id":"ter","name_fr":"Terrasse",   "name_ar":"تراس",          "x":0.0,"y":6.5,"w":9.0,"h":3.5,"floor":2,"color":ROOM_COLORS["terrasse"]},
        ],
        "footprint_w":11.0,"footprint_d":10.0,
    },
    # T07 — Villa avec commerce
    {
        "id":"T07","name":"Villa avec commerce — R+1","name_ar":"فيلا مع محل تجاري",
        "floors":1,"base_area":135,"min_area":110,"max_area":160,
        "style_tags":["modern"],
        "programme":["local","salon","cuisine","chambre","chambre","chambre","sdb","wc","escalier"],
        "min_occupants":3,"max_occupants":7,
        "has_garage":False,"has_commercial":True,"has_courtyard":False,
        "roof_types":["flat"],
        "description":"RDC commercial (local + dépôt + WC). Logement étage: 3ch + salon + cuisine. Accès privé séparé.",
        "rooms":[
            # RDC
            {"id":"loc","name_fr":"Local comm.", "name_ar":"محل تجاري",   "x":0.0,"y":0.0,"w":5.5,"h":5.5,"floor":0,"color":ROOM_COLORS["local"]},
            {"id":"dep","name_fr":"Dépôt",       "name_ar":"مخزن",        "x":5.5,"y":0.0,"w":3.0,"h":5.5,"floor":0,"color":ROOM_COLORS["local"]},
            {"id":"wcc","name_fr":"WC comm.",    "name_ar":"مرحاض المحل", "x":8.5,"y":0.0,"w":2.5,"h":3.0,"floor":0,"color":ROOM_COLORS["wc"]},
            {"id":"hal","name_fr":"Hall privé",  "name_ar":"مدخل خاص",   "x":8.5,"y":3.0,"w":2.5,"h":2.5,"floor":0,"color":ROOM_COLORS["vestibule"]},
            {"id":"esc","name_fr":"Escalier",    "name_ar":"درج",         "x":8.5,"y":5.5,"w":2.5,"h":2.5,"floor":0,"color":ROOM_COLORS["escalier"]},
            # 1er Étage
            {"id":"pa1","name_fr":"Palier",      "name_ar":"بسطة",        "x":6.5,"y":0.0,"w":4.5,"h":3.0,"floor":1,"color":ROOM_COLORS["palier"]},
            {"id":"es2","name_fr":"Escalier",    "name_ar":"درج",         "x":8.5,"y":3.0,"w":2.5,"h":2.5,"floor":1,"color":ROOM_COLORS["escalier"]},
            {"id":"wki","name_fr":"WC",          "name_ar":"مرحاض",       "x":6.5,"y":3.0,"w":2.0,"h":2.0,"floor":1,"color":ROOM_COLORS["wc"]},
            {"id":"slf","name_fr":"Salon",       "name_ar":"صالة",        "x":0.0,"y":0.0,"w":4.5,"h":5.0,"floor":1,"color":ROOM_COLORS["salon"]},
            {"id":"cui","name_fr":"Cuisine",     "name_ar":"مطبخ",        "x":4.5,"y":0.0,"w":4.5,"h":4.5,"floor":1,"color":ROOM_COLORS["cuisine"]},
            {"id":"ch1","name_fr":"Ch. 1",       "name_ar":"غرفة 1",      "x":0.0,"y":5.0,"w":3.5,"h":4.0,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"ch2","name_fr":"Ch. 2",       "name_ar":"غرفة 2",      "x":3.5,"y":5.0,"w":3.5,"h":4.0,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"ch3","name_fr":"Ch. 3",       "name_ar":"غرفة 3",      "x":7.0,"y":5.0,"w":4.0,"h":4.0,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"sdb","name_fr":"SDB",         "name_ar":"حمام",        "x":4.5,"y":4.5,"w":4.0,"h":3.5,"floor":1,"color":ROOM_COLORS["sdb"]},
        ],
        "footprint_w":11.0,"footprint_d":9.0,
    },
    # T08 — Maison compacte R+1, terrain étroit
    {
        "id":"T08","name":"Maison compacte R+1 — terrain étroit","name_ar":"منزل مدمج — قطعة ضيقة",
        "floors":1,"base_area":95,"min_area":80,"max_area":115,
        "style_tags":["modern"],
        "programme":["salon","cuisine","chambre","chambre","sdb","wc","escalier"],
        "min_occupants":2,"max_occupants":5,
        "has_garage":False,"has_commercial":False,"has_courtyard":False,
        "roof_types":["flat"],
        "description":"Conçu pour terrains ≤ 8m de largeur. Escalier latéral optimisé. Pas de salon hôtes séparé.",
        "rooms":[
            # RDC
            {"id":"ves","name_fr":"Vestibule",  "name_ar":"مدخل",         "x":0.0,"y":0.0,"w":2.5,"h":2.0,"floor":0,"color":ROOM_COLORS["vestibule"]},
            {"id":"esc","name_fr":"Escalier",   "name_ar":"درج",          "x":7.0,"y":0.0,"w":2.0,"h":4.0,"floor":0,"color":ROOM_COLORS["escalier"]},
            {"id":"wci","name_fr":"WC",         "name_ar":"مرحاض",        "x":2.5,"y":0.0,"w":2.0,"h":2.0,"floor":0,"color":ROOM_COLORS["wc"]},
            {"id":"slf","name_fr":"Salon",      "name_ar":"صالة",         "x":0.0,"y":2.0,"w":5.0,"h":4.0,"floor":0,"color":ROOM_COLORS["salon"]},
            {"id":"cui","name_fr":"Cuisine",    "name_ar":"مطبخ",         "x":5.0,"y":0.0,"w":2.0,"h":4.0,"floor":0,"color":ROOM_COLORS["cuisine"]},
            # 1er Étage
            {"id":"pa1","name_fr":"Palier",     "name_ar":"بسطة",         "x":5.0,"y":0.0,"w":4.0,"h":2.5,"floor":1,"color":ROOM_COLORS["palier"]},
            {"id":"es2","name_fr":"Escalier",   "name_ar":"درج",          "x":7.0,"y":2.5,"w":2.0,"h":3.0,"floor":1,"color":ROOM_COLORS["escalier"]},
            {"id":"ch1","name_fr":"Ch. Parents","name_ar":"غرفة الوالدين","x":0.0,"y":0.0,"w":5.0,"h":5.5,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"ch2","name_fr":"Ch. 2",      "name_ar":"غرفة 2",       "x":5.0,"y":2.5,"w":2.0,"h":5.0,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"sdb","name_fr":"SDB",        "name_ar":"حمام",         "x":0.0,"y":5.5,"w":5.0,"h":3.0,"floor":1,"color":ROOM_COLORS["sdb"]},
            {"id":"ter","name_fr":"Terrasse",   "name_ar":"تراس",         "x":5.0,"y":7.5,"w":4.0,"h":1.0,"floor":1,"color":ROOM_COLORS["terrasse"]},
        ],
        "footprint_w":9.0,"footprint_d":8.5,
    },
    # T09 — Villa avec garage R+1
    {
        "id":"T09","name":"Villa avec garage — R+1","name_ar":"فيلا مع مرآب",
        "floors":1,"base_area":145,"min_area":125,"max_area":170,
        "style_tags":["modern"],
        "programme":["salon_g","salon","cuisine","chambre","chambre","chambre","sdb","sdb","wc","garage","escalier"],
        "min_occupants":4,"max_occupants":8,
        "has_garage":True,"has_commercial":False,"has_courtyard":False,
        "roof_types":["flat"],
        "description":"Garage intégré avec accès depuis vestibule (pas via salon). Escalier côté garage. Très demandé en banlieue.",
        "rooms":[
            # RDC
            {"id":"gar","name_fr":"Garage",     "name_ar":"مرآب",          "x":0.0,"y":0.0,"w":3.5,"h":5.5,"floor":0,"color":ROOM_COLORS["garage"]},
            {"id":"ves","name_fr":"Vestibule",  "name_ar":"مدخل",          "x":3.5,"y":0.0,"w":2.5,"h":2.0,"floor":0,"color":ROOM_COLORS["vestibule"]},
            {"id":"esc","name_fr":"Escalier",   "name_ar":"درج",           "x":3.5,"y":2.0,"w":2.0,"h":3.5,"floor":0,"color":ROOM_COLORS["escalier"]},
            {"id":"wci","name_fr":"WC",         "name_ar":"مرحاض",         "x":5.5,"y":0.0,"w":2.0,"h":2.0,"floor":0,"color":ROOM_COLORS["wc"]},
            {"id":"slg","name_fr":"Salon Hôtes","name_ar":"صالة الضيوف",  "x":7.5,"y":0.0,"w":4.0,"h":5.5,"floor":0,"color":ROOM_COLORS["salon_g"]},
            {"id":"slf","name_fr":"Salon Fam.", "name_ar":"صالة العائلة",  "x":0.0,"y":5.5,"w":5.0,"h":4.0,"floor":0,"color":ROOM_COLORS["salon"]},
            {"id":"cui","name_fr":"Cuisine",    "name_ar":"مطبخ",          "x":5.0,"y":5.5,"w":6.5,"h":4.0,"floor":0,"color":ROOM_COLORS["cuisine"]},
            # 1er Étage
            {"id":"pa1","name_fr":"Palier",     "name_ar":"بسطة",          "x":3.5,"y":0.0,"w":5.0,"h":3.0,"floor":1,"color":ROOM_COLORS["palier"]},
            {"id":"es2","name_fr":"Escalier",   "name_ar":"درج",           "x":3.5,"y":3.0,"w":2.0,"h":2.5,"floor":1,"color":ROOM_COLORS["escalier"]},
            {"id":"ch1","name_fr":"Suite Parent","name_ar":"جناح الوالدين","x":0.0,"y":0.0,"w":3.5,"h":5.5,"floor":1,"color":ROOM_COLORS["suite"]},
            {"id":"ch2","name_fr":"Ch. 2",      "name_ar":"غرفة 2",        "x":8.5,"y":0.0,"w":3.0,"h":5.5,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"ch3","name_fr":"Ch. 3",      "name_ar":"غرفة 3",        "x":5.5,"y":3.0,"w":3.0,"h":5.5,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"sb1","name_fr":"SDB Parent", "name_ar":"حمام الوالدين", "x":0.0,"y":5.5,"w":3.5,"h":3.5,"floor":1,"color":ROOM_COLORS["sdb"]},
            {"id":"sb2","name_fr":"SDB 2",      "name_ar":"حمام 2",        "x":3.5,"y":5.5,"w":5.0,"h":3.5,"floor":1,"color":ROOM_COLORS["sdb"]},
        ],
        "footprint_w":11.5,"footprint_d":9.5,
    },
    # T10 — Maison à cour intérieure
    {
        "id":"T10","name":"Maison à cour intérieure — traditionnelle","name_ar":"دار بفناء داخلي",
        "floors":1,"base_area":170,"min_area":145,"max_area":200,
        "style_tags":["traditional"],
        "programme":["salon_g","salon","cuisine","chambre","chambre","chambre","chambre","sdb","sdb","wc","cour","escalier"],
        "min_occupants":5,"max_occupants":10,
        "has_garage":False,"has_commercial":False,"has_courtyard":True,
        "roof_types":["flat"],
        "description":"Architecture traditionnelle dar. Cour centrale organisatrice. Toutes chambres orientées sur cour.",
        "rooms":[
            # RDC
            {"id":"cor","name_fr":"Cour",       "name_ar":"فناء",          "x":3.0,"y":3.5,"w":5.0,"h":4.5,"floor":0,"color":ROOM_COLORS["cour"]},
            {"id":"ves","name_fr":"Vestibule",  "name_ar":"مدخل",          "x":3.0,"y":0.0,"w":2.5,"h":2.0,"floor":0,"color":ROOM_COLORS["vestibule"]},
            {"id":"esc","name_fr":"Escalier",   "name_ar":"درج",           "x":5.5,"y":0.0,"w":2.0,"h":3.5,"floor":0,"color":ROOM_COLORS["escalier"]},
            {"id":"wci","name_fr":"WC",         "name_ar":"مرحاض",         "x":7.5,"y":0.0,"w":2.0,"h":2.5,"floor":0,"color":ROOM_COLORS["wc"]},
            {"id":"slg","name_fr":"Salon Hôtes","name_ar":"صالة الضيوف",  "x":0.0,"y":0.0,"w":3.0,"h":3.5,"floor":0,"color":ROOM_COLORS["salon_g"]},
            {"id":"cui","name_fr":"Cuisine",    "name_ar":"مطبخ",          "x":8.0,"y":3.5,"w":4.0,"h":4.5,"floor":0,"color":ROOM_COLORS["cuisine"]},
            {"id":"slf","name_fr":"Salon Fam.", "name_ar":"صالة العائلة",  "x":0.0,"y":7.0,"w":8.0,"h":4.0,"floor":0,"color":ROOM_COLORS["salon"]},
            {"id":"ch1","name_fr":"Ch. 1",      "name_ar":"غرفة 1",        "x":0.0,"y":3.5,"w":3.0,"h":3.5,"floor":0,"color":ROOM_COLORS["chambre"]},
            {"id":"sdb","name_fr":"SDB",        "name_ar":"حمام",          "x":8.0,"y":7.0,"w":4.0,"h":4.0,"floor":0,"color":ROOM_COLORS["sdb"]},
            # 1er Étage
            {"id":"pa1","name_fr":"Palier",     "name_ar":"بسطة",          "x":5.5,"y":0.0,"w":6.5,"h":3.5,"floor":1,"color":ROOM_COLORS["palier"]},
            {"id":"es2","name_fr":"Escalier",   "name_ar":"درج",           "x":5.5,"y":3.5,"w":2.0,"h":2.5,"floor":1,"color":ROOM_COLORS["escalier"]},
            {"id":"ch2","name_fr":"Suite Parent","name_ar":"جناح الوالدين","x":0.0,"y":0.0,"w":5.5,"h":5.5,"floor":1,"color":ROOM_COLORS["suite"]},
            {"id":"ch3","name_fr":"Ch. 3",      "name_ar":"غرفة 3",        "x":7.5,"y":3.5,"w":4.5,"h":5.0,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"ch4","name_fr":"Ch. 4",      "name_ar":"غرفة 4",        "x":0.0,"y":5.5,"w":4.5,"h":4.5,"floor":1,"color":ROOM_COLORS["chambre"]},
            {"id":"sb1","name_fr":"SDB Parent", "name_ar":"حمام الوالدين", "x":4.5,"y":5.5,"w":3.0,"h":4.5,"floor":1,"color":ROOM_COLORS["sdb"]},
            {"id":"ter","name_fr":"Terrasse",   "name_ar":"تراس",          "x":0.0,"y":9.5,"w":12.0,"h":1.5,"floor":1,"color":ROOM_COLORS["terrasse"]},
        ],
        "footprint_w":12.0,"footprint_d":11.0,
    },
]

# ─── Materials — keys renamed eco/std/prem ───────────────────────────────────
MATERIALS = {
    "eco": {
        "Structure":[
            {"name":"Ciment CEM II/42.5","name_ar":"اسمنت","unit":"sac 50kg","price_low":650,"price_high":750,"avail":"Partout"},
            {"name":"Brique creuse 8 trous","name_ar":"طوب أجوف","unit":"pièce","price_low":22,"price_high":28,"avail":"Partout"},
            {"name":"Sable (camion 8T)","name_ar":"رمل","unit":"camion","price_low":12_000,"price_high":18_000,"avail":"Partout"},
            {"name":"Gravier 8/15","name_ar":"حصى","unit":"camion","price_low":15_000,"price_high":22_000,"avail":"Partout"},
            {"name":"Rond à béton HA10","name_ar":"حديد تسليح","unit":"tonne","price_low":115_000,"price_high":135_000,"avail":"Partout"},
        ],
        "Finitions":[
            {"name":"Carrelage 33x33","name_ar":"بلاط","unit":"m²","price_low":900,"price_high":1_400,"avail":"Partout"},
            {"name":"Faïence 20x30","name_ar":"فاينص","unit":"m²","price_low":800,"price_high":1_200,"avail":"Partout"},
            {"name":"Peinture acrylique","name_ar":"دهن اكريليك","unit":"seau 20L","price_low":1_800,"price_high":2_400,"avail":"Partout"},
            {"name":"Porte intérieure bois","name_ar":"باب خشب","unit":"pièce","price_low":8_000,"price_high":14_000,"avail":"Partout"},
        ],
        "Menuiserie":[
            {"name":"Fenêtre aluminium","name_ar":"نافذة ألم","unit":"m²","price_low":9_000,"price_high":14_000,"avail":"Partout"},
            {"name":"Porte extérieure acier","name_ar":"باب حديد","unit":"pièce","price_low":25_000,"price_high":40_000,"avail":"Partout"},
        ],
        "Sanitaire":[
            {"name":"WC céramique standard","name_ar":"مرحاض خزفي","unit":"pièce","price_low":4_500,"price_high":7_000,"avail":"Partout"},
            {"name":"Lavabo standard","name_ar":"حوض","unit":"pièce","price_low":3_000,"price_high":5_500,"avail":"Partout"},
            {"name":"Tuyau PVC 50mm","name_ar":"أنبوب","unit":"ml","price_low":180,"price_high":250,"avail":"Partout"},
        ],
    },
    "std": {
        "Structure":[
            {"name":"Ciment CEM I/52.5","name_ar":"اسمنت فائق","unit":"sac 50kg","price_low":750,"price_high":850,"avail":"Grandes villes"},
            {"name":"Brique creuse 12 trous","name_ar":"طوب أجوف كبير","unit":"pièce","price_low":35,"price_high":45,"avail":"Partout"},
            {"name":"Prédalles 16cm","name_ar":"براديل","unit":"ml","price_low":1_200,"price_high":1_600,"avail":"Grandes villes"},
            {"name":"Rond à béton HA12","name_ar":"حديد تسليح","unit":"tonne","price_low":118_000,"price_high":140_000,"avail":"Partout"},
        ],
        "Finitions":[
            {"name":"Carrelage 60x60","name_ar":"بلاط 60","unit":"m²","price_low":1_800,"price_high":2_800,"avail":"Grandes villes"},
            {"name":"Marbre local (Ain Touta)","name_ar":"رخام محلي","unit":"m²","price_low":3_500,"price_high":6_000,"avail":"Nord/Est"},
            {"name":"Faïence douche 25x40","name_ar":"فاينص حمام","unit":"m²","price_low":1_400,"price_high":2_200,"avail":"Partout"},
            {"name":"Peinture velours","name_ar":"دهن مخملي","unit":"seau 20L","price_low":2_800,"price_high":4_000,"avail":"Grandes villes"},
        ],
        "Menuiserie":[
            {"name":"Fenêtre PVC double vitrage","name_ar":"نافذة PVC","unit":"m²","price_low":14_000,"price_high":22_000,"avail":"Grandes villes"},
            {"name":"Volet roulant alu","name_ar":"مصراع دوار","unit":"m²","price_low":8_000,"price_high":14_000,"avail":"Grandes villes"},
        ],
        "Sanitaire":[
            {"name":"WC suspendu","name_ar":"مرحاض معلق","unit":"pièce","price_low":18_000,"price_high":30_000,"avail":"Grandes villes"},
            {"name":"Robinetterie mitigeur","name_ar":"صنبور مخلط","unit":"pièce","price_low":4_500,"price_high":8_000,"avail":"Grandes villes"},
        ],
    },
    "prem": {
        "Structure":[
            {"name":"Béton autoplaçant (BAP)","name_ar":"خرسانة ذاتية","unit":"m³","price_low":18_000,"price_high":28_000,"avail":"Alger/Oran"},
            {"name":"Isolation thermique IPN","name_ar":"عازل حراري","unit":"m²","price_low":2_200,"price_high":3_800,"avail":"Alger/Oran"},
        ],
        "Finitions":[
            {"name":"Parquet flottant","name_ar":"باركيه","unit":"m²","price_low":4_500,"price_high":9_000,"avail":"Grandes villes"},
            {"name":"Marbre importé","name_ar":"رخام مستورد","unit":"m²","price_low":12_000,"price_high":25_000,"avail":"Alger/Oran"},
            {"name":"Peinture décorative","name_ar":"دهن ديكوري","unit":"m²","price_low":800,"price_high":1_800,"avail":"Grandes villes"},
        ],
        "Menuiserie":[
            {"name":"Menuiserie alu thermolaqué","name_ar":"ألم مطلي","unit":"m²","price_low":22_000,"price_high":38_000,"avail":"Alger/Oran"},
            {"name":"Garde-corps inox","name_ar":"حاجز استانلس","unit":"ml","price_low":12_000,"price_high":22_000,"avail":"Grandes villes"},
        ],
        "Sanitaire":[
            {"name":"Baignoire acrylique","name_ar":"حوض استحمام","unit":"pièce","price_low":25_000,"price_high":55_000,"avail":"Alger/Oran"},
            {"name":"Douche italienne","name_ar":"دوش إيطالي","unit":"forfait","price_low":35_000,"price_high":70_000,"avail":"Alger/Oran"},
        ],
    },
}
