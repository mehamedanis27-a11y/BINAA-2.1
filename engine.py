"""
BINAA — Engine Module (FIXED v2.1)

BUGS FIXED vs original:
  1. CRITICAL: import order — style_ai try/except was BEFORE module docstring
     and before `from data import`, causing NameError on import in some contexts.
  2. CRITICAL: budget_tier key mismatch — classify_budget_tier() returned
     "economy"/"standard"/"premium" but _quick_cost_estimate() looked up
     "finitions_economy" etc., which don't exist → all estimates silently used
     "finitions_std". Now returns "eco"/"std"/"prem" matching COST_RATES keys.
  3. CRITICAL: area_fit formula — `template_area = t["base_area"] * (t["floors"]+1)`
     double-counts: base_area IS already total built area. Fixed to use base_area directly.
  4. NEW: seismic surcharge applied to gros_oeuvre cost per wilaya.
  5. NEW: contingency raised to 20% in COST_RATES (was 15%, reality is 20-25%).
  6. NEW: garage cost now per-m² instead of flat 350K-600K.
  7. NEW: family programme generates WC séparé requirement.
  8. NEW: `generate_house_programme()` — user-editable room programme with
     generation-aware defaults.
  9. IMPROVED: full_cost_estimate() shows seismic surcharge as separate line.
"""

# ── Imports (FIXED ORDER: standard imports FIRST, then local) ────────────────
from dataclasses import dataclass, field
from typing import Optional
from data import TEMPLATES, WILAYAS, COST_RATES, MATERIALS, SEISMIC_FACTOR

# Optional style AI module (graceful degradation)
try:
    from style_ai import apply_style_boost
    _STYLE_AI_OK = True
except ImportError:
    _STYLE_AI_OK = False
    def apply_style_boost(score, tag, analysis):
        return score


# ─────────────────────────────────────────────────────────────────────────────
# HOUSE PROGRAMME  (Part 5 — editable by user)
# ─────────────────────────────────────────────────────────────────────────────
@dataclass
class HouseProgramme:
    """Editable room programme generated from family inputs."""
    # Spatial programme
    n_chambres:         int  = 3
    n_sdb:              int  = 2
    n_wc_separe:        int  = 1     # NEW: WC séparé near entrance
    has_salon_hotes:    bool = True  # Guest salon (separate from family)
    has_salon_famille:  bool = True  # Family salon
    has_bureau:         bool = False
    has_suite_gp:       bool = False # Grand-parents suite (floor 0)
    has_garage:         bool = False
    has_commercial:     bool = False
    has_courtyard:      bool = False
    has_escalier:       bool = False # Auto-set based on floors

    # Size preferences (m²) — user can edit
    area_chambre_principale: float = 16.0  # Parents (Neufert min 12m²)
    area_chambre_enfant:     float = 12.0  # Children (Neufert min 9m²)
    area_salon_hotes:        float = 25.0  # Guest salon (Algerian norm ~20-30m²)
    area_salon_famille:      float = 20.0  # Family salon
    area_cuisine:            float = 12.0  # Neufert min 8m²
    area_sdb:                float = 5.5   # Neufert min 4m²

    def to_programme_list(self) -> list[str]:
        """Convert to flat list of room types for template matching."""
        rooms = []
        if self.has_salon_hotes:
            rooms.append("salon_g")
        if self.has_salon_famille:
            rooms.append("salon")
        rooms.append("cuisine")
        rooms += ["chambre"] * self.n_chambres
        rooms += ["sdb"] * self.n_sdb
        rooms += ["wc"] * self.n_wc_separe
        if self.has_bureau:
            rooms.append("bureau")
        if self.has_suite_gp:
            rooms.append("suite")
        if self.has_garage:
            rooms.append("garage")
        if self.has_commercial:
            rooms.append("local")
        if self.has_courtyard:
            rooms.append("cour")
        if self.has_escalier:
            rooms.append("escalier")
        return rooms


def generate_house_programme(
    occupants: int,
    generations: int,
    floor_count: int,
    has_commercial: bool = False,
    has_garage: bool = False,
    has_courtyard: bool = False,
) -> HouseProgramme:
    """
    PART 5: Generate a recommended house programme from family inputs.
    Rules based on Algerian residential norms and Neufert.
    User can edit the returned object before regenerating.
    """
    prog = HouseProgramme()

    # Bedrooms: Neufert / Algerian norm — 1 ch per 1-2 adults, shared for children
    if occupants <= 2:
        prog.n_chambres = 1
    elif occupants <= 4:
        prog.n_chambres = 2
    elif occupants <= 6:
        prog.n_chambres = 3
    elif occupants <= 9:
        prog.n_chambres = 4
    else:
        prog.n_chambres = 5

    # SDB: 1 for ≤3 bedrooms, 2 for 4, 3 for 5+
    prog.n_sdb = max(1, prog.n_chambres // 2)

    # WC séparé near entrance: ALWAYS (Algerian norm for guests)
    prog.n_wc_separe = 1

    # Salon hôtes (salon d'apparat): required for 2+ generation or 4+ occupants
    prog.has_salon_hotes = (generations >= 2 or occupants >= 4)

    # Bureau: practical for families with 6+ occupants or 3rd generation
    prog.has_bureau = (occupants >= 6 or generations >= 3)

    # Grand-parents suite: independent unit at ground floor
    prog.has_suite_gp = (generations >= 3)

    # Stairs: needed for any multi-floor plan
    prog.has_escalier = (floor_count >= 1)

    # Optionals
    prog.has_garage = has_garage
    prog.has_commercial = has_commercial
    prog.has_courtyard = has_courtyard

    return prog


# ─────────────────────────────────────────────────────────────────────────────
# PROJECT INPUT
# ─────────────────────────────────────────────────────────────────────────────
@dataclass
class ProjectInput:
    # Step 1 — Land
    land_width:  float = 0.0
    land_depth:  float = 0.0
    wilaya_code: int   = 16    # default: Alger
    zone_type:   str   = "urban"  # urban / peri_urban / rural

    # Step 2 — Budget
    budget_dzd:  int  = 0
    budget_tier: str  = "std"  # FIX: was "standard" — now "eco"/"std"/"prem"

    # Step 3 — Family
    occupants:      int  = 4
    generations:    int  = 1
    has_commercial: bool = False
    has_garage:     bool = False
    has_courtyard:  bool = False

    # Step 4 — Style
    floor_count: int  = 1
    roof_type:   str  = "flat"   # flat / pitched
    style_tag:   str  = "modern"

    # Step 5 — Programme (user-editable)
    programme: Optional[HouseProgramme] = None

    def __post_init__(self):
        # Auto-generate programme if not provided
        if self.programme is None:
            self.programme = generate_house_programme(
                self.occupants, self.generations, self.floor_count,
                self.has_commercial, self.has_garage, self.has_courtyard
            )

    @property
    def gross_area(self) -> float:
        return self.land_width * self.land_depth

    @property
    def setback(self) -> dict:
        rules = {
            "urban":      {"front": 3.0, "sides": 1.5, "rear": 1.5},
            "peri_urban": {"front": 4.0, "sides": 2.0, "rear": 2.0},
            "rural":      {"front": 5.0, "sides": 2.5, "rear": 2.5},
        }
        return rules.get(self.zone_type, rules["urban"])

    @property
    def net_buildable_area(self) -> float:
        s = self.setback
        w = max(0, self.land_width  - s["sides"] * 2)
        d = max(0, self.land_depth  - s["front"] - s["rear"])
        return w * d

    @property
    def wilaya_tier(self) -> int:
        return WILAYAS.get(self.wilaya_code, {}).get("tier", 2)

    @property
    def wilaya_name(self) -> str:
        return WILAYAS.get(self.wilaya_code, {}).get("name", "?")

    @property
    def seismic_zone(self) -> str:
        return WILAYAS.get(self.wilaya_code, {}).get("seismic", "medium")


# ─────────────────────────────────────────────────────────────────────────────
# TEMPLATE MATCHING ENGINE
# ─────────────────────────────────────────────────────────────────────────────
@dataclass
class MatchScore:
    template:      dict
    total:         float
    area_fit:      float
    programme_fit: float
    budget_fit:    float
    style_fit:     float
    floor_fit:     float


def _derive_required_programme(p: ProjectInput) -> list[str]:
    """Map family inputs to required room types using HouseProgramme."""
    if p.programme is not None:
        return p.programme.to_programme_list()
    # Fallback (should not be reached post __post_init__)
    return generate_house_programme(
        p.occupants, p.generations, p.floor_count,
        p.has_commercial, p.has_garage, p.has_courtyard
    ).to_programme_list()


def match_template(p: ProjectInput, style_analysis=None) -> tuple[dict, list[MatchScore]]:
    """
    Score all templates and return (best_template, all_scores_sorted).
    Weights:
      area_fit      0.25
      programme_fit 0.35
      budget_fit    0.20
      style_fit     0.10
      floor_fit     0.10
    """
    required = _derive_required_programme(p)
    net_area  = p.net_buildable_area
    tier      = p.wilaya_tier

    scores = []
    for t in TEMPLATES:
        # ── Area fit ─────────────────────────────────────────────────────────
        # FIX: base_area IS the total built area (already accounts for all floors)
        # Old code: template_area = t["base_area"] * (t["floors"] + 1)  ← DOUBLE COUNT
        template_area = t["base_area"]  # FIXED
        footprint     = template_area / max(t["floors"] + 1, 1)  # actual ground footprint

        if net_area <= 0:
            area_fit = 0.0
        else:
            # Check if footprint fits on land (most critical constraint)
            fp_w = t["footprint_w"]
            fp_d = t["footprint_d"]
            land_fits = (fp_w <= p.land_width * 0.90) and (fp_d <= p.land_depth * 0.90)
            if not land_fits:
                area_fit = 0.2  # penalize but don't eliminate (can scale)
            else:
                # How well does total built area match what this land can support?
                buildable_total = net_area * (p.floor_count + 1)
                ratio = buildable_total / max(template_area, 1)
                area_fit = max(0.0, min(1.0, 1.0 - abs(1.0 - ratio) * 1.5))

        # ── Programme fit ────────────────────────────────────────────────────
        t_prog = t["programme"]
        # Count how many required room types are covered
        required_counts = {}
        for r in required:
            required_counts[r] = required_counts.get(r, 0) + 1

        template_counts = {}
        for r in t_prog:
            template_counts[r] = template_counts.get(r, 0) + 1

        matched_score = 0
        for rtype, rcount in required_counts.items():
            available = template_counts.get(rtype, 0)
            matched_score += min(rcount, available)

        programme_fit = matched_score / max(len(required), 1)

        # ── Budget fit ───────────────────────────────────────────────────────
        est = _quick_cost_estimate(t, tier, p.budget_tier, p.seismic_zone)
        if p.budget_dzd <= 0:
            budget_fit = 0.5
        elif p.budget_dzd >= est["total_high"]:
            budget_fit = 1.0
        elif p.budget_dzd >= est["total_low"]:
            budget_fit = 0.7
        else:
            budget_fit = max(0.0, p.budget_dzd / max(est["total_low"], 1))

        # ── Style fit ────────────────────────────────────────────────────────
        style_fit = 1.0 if p.style_tag in t["style_tags"] else 0.3

        # ── Floor fit ────────────────────────────────────────────────────────
        floor_fit = 1.0 if t["floors"] == p.floor_count else \
                    0.6 if abs(t["floors"] - p.floor_count) == 1 else 0.2

        # ── Hard filters ─────────────────────────────────────────────────────
        if p.has_commercial and not t["has_commercial"]:
            programme_fit *= 0.3
        if p.has_garage and not t["has_garage"]:
            programme_fit *= 0.7
        if p.has_courtyard and not t["has_courtyard"]:
            style_fit *= 0.5

        raw_t = (area_fit * 0.25 + programme_fit * 0.35 +
                 budget_fit * 0.20 + style_fit * 0.10 + floor_fit * 0.10)

        primary_tag = t.get("style_tags", ["modern"])[0]
        total = apply_style_boost(raw_t, primary_tag, style_analysis)

        scores.append(MatchScore(
            template=t, total=total,
            area_fit=area_fit, programme_fit=programme_fit,
            budget_fit=budget_fit, style_fit=style_fit,
            floor_fit=floor_fit,
        ))

    scores.sort(key=lambda s: s.total, reverse=True)
    return scores[0].template, scores


# ─────────────────────────────────────────────────────────────────────────────
# COST ESTIMATION ENGINE
# ─────────────────────────────────────────────────────────────────────────────
def _quick_cost_estimate(template: dict, tier: int, budget_tier: str,
                          seismic_zone: str = "medium") -> dict:
    """Fast estimate used during template matching."""
    rates  = COST_RATES[tier]
    floors = template["floors"] + 1
    area   = template["base_area"]  # FIX: base_area is already total built area

    # FIX: budget_tier is now "eco"/"std"/"prem" matching COST_RATES keys
    finish_key = f"finitions_{budget_tier}"
    if finish_key not in rates:
        finish_key = "finitions_std"  # safe fallback

    # Apply seismic surcharge to gros_oeuvre
    seismic_mult = SEISMIC_FACTOR.get(seismic_zone, 1.0)
    go_low  = area * rates["gros_oeuvre"][0] * seismic_mult
    go_high = area * rates["gros_oeuvre"][1] * seismic_mult
    fi_low  = area * rates[finish_key][0]
    fi_high = area * rates[finish_key][1]

    n_sdb = template["programme"].count("sdb")
    pl_low  = n_sdb * rates["plomberie_sdb"][0] + rates["plomberie_cui"][0]
    pl_high = n_sdb * rates["plomberie_sdb"][1] + rates["plomberie_cui"][1]

    subtotal_low  = go_low  + fi_low  + pl_low
    subtotal_high = go_high + fi_high + pl_high

    mo_factor = rates["main_oeuvre"]
    cont      = rates["contingency"]

    total_low  = subtotal_low  * (1 + mo_factor) * (1 + cont)
    total_high = subtotal_high * (1 + mo_factor) * (1 + cont)

    return {"total_low": total_low, "total_high": total_high}


def full_cost_estimate(template: dict, p: ProjectInput) -> dict:
    """
    Detailed cost breakdown by category.
    Returns dict with per-category (low, high) and totals.
    Includes seismic surcharge line for transparency.
    """
    rates    = COST_RATES[p.wilaya_tier]
    area     = template["base_area"]   # FIX: was double-counting with *floors
    footprint = area / max(template["floors"] + 1, 1)

    # FIX: budget_tier "eco"/"std"/"prem"
    finish_key = f"finitions_{p.budget_tier}"
    if finish_key not in rates:
        finish_key = "finitions_std"

    roof_key = "toiture_tuile" if p.roof_type == "pitched" else "toiture_plate"

    n_sdb = template["programme"].count("sdb")
    n_cui = 1 if "cuisine" in template["programme"] else 0

    # Seismic surcharge
    seismic_mult   = SEISMIC_FACTOR.get(p.seismic_zone, 1.0)
    go_base_low    = area * rates["gros_oeuvre"][0]
    go_base_high   = area * rates["gros_oeuvre"][1]
    seismic_add_lo = go_base_low  * (seismic_mult - 1.0)
    seismic_add_hi = go_base_high * (seismic_mult - 1.0)

    breakdown = {
        "Gros Oeuvre (structure)": (go_base_low, go_base_high),
        "Toiture": (
            footprint * rates[roof_key][0],
            footprint * rates[roof_key][1],
        ),
        "Finitions sols & murs": (
            area * rates[finish_key][0],
            area * rates[finish_key][1],
        ),
        "Plomberie sanitaire": (
            n_sdb * rates["plomberie_sdb"][0] + n_cui * rates["plomberie_cui"][0],
            n_sdb * rates["plomberie_sdb"][1] + n_cui * rates["plomberie_cui"][1],
        ),
        "Installation électrique": (
            area * rates["electricite"][0],
            area * rates["electricite"][1],
        ),
        "Ferronnerie & menuiserie": (
            area * rates["ferronnerie"][0],
            area * rates["ferronnerie"][1],
        ),
    }

    # Seismic surcharge — visible line for transparency
    if seismic_mult > 1.0:
        zone_label = p.seismic_zone.upper()
        breakdown[f"Surcharge sismique (zone {zone_label})"] = (seismic_add_lo, seismic_add_hi)

    # Garage: FIX — now per-m² (was flat 350K-600K regardless of size)
    if template["has_garage"]:
        garage_area = 18.0  # standard 1-car garage ~18m²
        breakdown["Garage (structure)"] = (
            garage_area * rates["garage_m2"][0],
            garage_area * rates["garage_m2"][1],
        )

    if p.has_commercial:
        breakdown["Aménagement local commercial"] = (180_000, 350_000)

    sub_low  = sum(v[0] for v in breakdown.values())
    sub_high = sum(v[1] for v in breakdown.values())

    mo_factor = rates["main_oeuvre"]
    mo_low    = sub_low  * mo_factor
    mo_high   = sub_high * mo_factor

    # FIX: contingency 20% (was 15%, Algerian construction reality)
    cont      = rates["contingency"]
    cont_low  = (sub_low  + mo_low)  * cont
    cont_high = (sub_high + mo_high) * cont

    breakdown["Main d'œuvre"] = (mo_low, mo_high)
    breakdown[f"Imprévus ({int(cont*100)}%)"] = (cont_low, cont_high)

    total_low  = sub_low  + mo_low  + cont_low
    total_high = sub_high + mo_high + cont_high

    return {
        "breakdown":        breakdown,
        "total_low":        total_low,
        "total_high":       total_high,
        "total_mid":        (total_low + total_high) / 2,
        "built_area":       area,
        "cost_per_m2_low":  total_low  / max(area, 1),
        "cost_per_m2_high": total_high / max(area, 1),
        "seismic_zone":     p.seismic_zone,
        "wilaya_tier":      p.wilaya_tier,
    }


def get_budget_status(budget: int, cost: dict) -> tuple[str, str, str]:
    """
    Returns (status, color, message).
    status: "ok" / "tight" / "low" / "insufficient"
    """
    if budget >= cost["total_high"]:
        return "ok",           "#16A34A", "Budget confortable — couverture complète des finitions choisies."
    elif budget >= cost["total_low"]:
        return "tight",        "#D97706", "Budget juste — finitions économiques recommandées, pas de marge."
    elif budget >= cost["total_low"] * 0.80:
        return "low",          "#EA580C", "Budget insuffisant — réduire la surface ou les niveaux."
    else:
        return "insufficient", "#DC2626", "Budget trop faible pour ce concept. Revoir les paramètres."


# ─────────────────────────────────────────────────────────────────────────────
# MATERIAL SELECTION
# ─────────────────────────────────────────────────────────────────────────────
def get_materials(budget_tier: str, wilaya_tier: int) -> dict:
    """
    Return curated material list for budget_tier.
    FIX: budget_tier is now "eco"/"std"/"prem".
    """
    # FIX: MATERIALS keys are now "eco"/"std"/"prem"
    base = MATERIALS.get(budget_tier, MATERIALS["std"])
    result = {}
    for category, items in base.items():
        filtered = []
        for item in items:
            avail = item["avail"]
            if wilaya_tier == 4 and budget_tier != "eco" and avail != "Partout":
                if "Sud" not in avail and "Ghardaia" not in avail:
                    continue
            filtered.append(item)
        if filtered:
            result[category] = filtered
    return result


# ─────────────────────────────────────────────────────────────────────────────
# BUDGET TIER CLASSIFIER
# ─────────────────────────────────────────────────────────────────────────────
def classify_budget_tier(budget_dzd: int, built_area: float) -> str:
    """
    FIX: now returns "eco"/"std"/"prem" (was "economy"/"standard"/"premium")
    to match COST_RATES keys and MATERIALS keys.
    """
    if built_area <= 0:
        return "std"
    cost_per_m2 = budget_dzd / built_area
    if cost_per_m2 < 55_000:
        return "eco"
    elif cost_per_m2 < 85_000:
        return "std"
    else:
        return "prem"


# ─────────────────────────────────────────────────────────────────────────────
# FLOOR PLAN SCALING
# ─────────────────────────────────────────────────────────────────────────────
def scale_template_to_land(template: dict, land_w: float, land_d: float) -> list[dict]:
    """
    Scale normalized template room coordinates (0–10 grid) to actual metres.
    Returns list of room dicts with real-world x, y, w, h in metres.
    Uses 85% of land for building + 15% for setback/circulation.
    """
    fp_w = template["footprint_w"]
    fp_d = template["footprint_d"]

    # Scale to fit within 85% of land in each dimension
    scale_x = min(land_w * 0.85, fp_w) / fp_w
    scale_y = min(land_d * 0.85, fp_d) / fp_d
    scale   = min(scale_x, scale_y)

    # Center the building on land
    offset_x = (land_w - fp_w * scale) / 2
    offset_y = (land_d - fp_d * scale) / 2

    scaled_rooms = []
    for room in template["rooms"]:
        scaled_rooms.append({
            **room,
            "real_x":  offset_x + room["x"] * scale,
            "real_y":  offset_y + room["y"] * scale,
            "real_w":  room["w"] * scale,
            "real_h":  room["h"] * scale,
            "area_m2": round(room["w"] * scale * room["h"] * scale, 1),
        })
    return scaled_rooms
