"""
BINAA v2 — Application (FIXED v2.1)

UX / BUG FIXES vs original:
  1. budget_tier now uses "eco"/"std"/"prem" — synced with engine.py
  2. classify_budget_tier() called at result step to auto-detect tier
  3. Part 5: Programme editor UI — user can edit room counts before generating
  4. Part 6: Simplified flow — reduced confusion in step labels
  5. Wilaya selectbox shows region tag for easier selection (large list)
  6. Budget display shows seismic zone warning for high-risk wilayas
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
from data import WILAYAS
from engine import (ProjectInput, HouseProgramme, generate_house_programme,
                    match_template, full_cost_estimate, get_materials,
                    get_budget_status, classify_budget_tier, scale_template_to_land)
from visualizer import (render_floor_plan, render_3d_massing,
                        render_cost_chart, render_summary_figure)

# Optional modules (graceful degradation)
try:
    from scanner  import render_scanner_ui
    _SCANNER_OK = True
except ImportError:
    _SCANNER_OK = False
try:
    from style_ai import render_style_ai_ui
    _STYLE_OK = True
except ImportError:
    _STYLE_OK = False
try:
    from ar_viewer import render_ar_viewer_ui
    _AR_OK = True
except ImportError:
    _AR_OK = False

st.set_page_config(page_title="BINAA — بناء", page_icon="🏗️",
                   layout="wide", initial_sidebar_state="collapsed")

# ── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
html,body,[class*="css"]{font-family:'Inter',sans-serif}
.stApp{background:#F8FAFC}
.header-box{background:linear-gradient(135deg,#1A3C5E,#0F2744);color:white;
  padding:1.5rem 2rem;border-radius:12px;margin-bottom:1.2rem}
.header-box h1{font-size:2.4rem;font-weight:800;margin:0;color:#E8622A}
.header-box p{margin:0.3rem 0 0;opacity:0.8;font-size:0.95rem}
.step-badge{display:inline-block;background:#E8622A;color:white;border-radius:50%;
  width:1.9rem;height:1.9rem;line-height:1.9rem;text-align:center;
  font-weight:700;margin-right:0.4rem;font-size:0.88rem}
.step-title{font-size:1.35rem;font-weight:700;color:#1A3C5E;margin-bottom:0.8rem}
.info-c{background:#EBF2FA;border-left:4px solid #1A3C5E;padding:0.8rem 1rem;
  border-radius:6px;margin:0.6rem 0;font-size:0.88rem;color:#374151}
.warn-c{background:#FDF0EA;border-left:4px solid #E8622A;padding:0.8rem 1rem;
  border-radius:6px;margin:0.6rem 0;font-size:0.88rem}
.ok-c{background:#ECFDF5;border-left:4px solid #16A34A;padding:0.8rem 1rem;
  border-radius:6px;margin:0.6rem 0;font-size:0.88rem}
.err-c{background:#FEF2F2;border-left:4px solid #DC2626;padding:0.8rem 1rem;
  border-radius:6px;margin:0.6rem 0;font-size:0.88rem}
.metric-box{background:white;border:1px solid #E2E8F0;border-radius:10px;
  padding:0.9rem 1rem;text-align:center;box-shadow:0 1px 4px rgba(0,0,0,0.06)}
.metric-box .val{font-size:1.5rem;font-weight:700;color:#1A3C5E}
.metric-box .lbl{font-size:0.75rem;color:#64748B;margin-top:0.2rem}
.prog-outer{background:#E2E8F0;border-radius:6px;height:7px;margin-bottom:1.2rem}
.prog-inner{background:linear-gradient(90deg,#1A3C5E,#E8622A);height:7px;border-radius:6px}
div.stButton>button{background:#E8622A;color:white;border:none;border-radius:8px;
  padding:0.55rem 1.8rem;font-weight:600;font-size:0.97rem}
div.stButton>button:hover{background:#C4501F}
.disclaimer{background:#F1F5F9;border-radius:8px;padding:0.7rem 0.9rem;
  font-size:0.76rem;color:#64748B;margin-top:1.2rem;border:1px solid #E2E8F0}
</style>""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
for k, v in [("step", 0), ("lang", "fr"), ("project", ProjectInput()),
             ("template", None), ("cost", None), ("scaled_rooms", None),
             ("style_analysis", None)]:
    if k not in st.session_state:
        st.session_state[k] = v

lang = st.session_state.lang
p    = st.session_state.project
TOTAL_STEPS = 9


def dzd(v):    return f"{v:,.0f} DZD"
def next_step(): st.session_state.step += 1
def prev_step(): st.session_state.step -= 1
def restart():
    for k in ["step", "project", "template", "cost", "scaled_rooms",
              "style_analysis", "last_scan", "style_analysis_result", "scanner_result"]:
        if k in st.session_state:
            del st.session_state[k]
    st.session_state.step = 0
    st.session_state.project = ProjectInput()


# ── Header ────────────────────────────────────────────────────────────────────
h1, h2, h3 = st.columns([5, 1, 1])
with h1:
    st.markdown("""<div class="header-box">
    <h1>BINAA — بناء</h1>
    <p>Votre concept de maison en 10 minutes · Algérie · Outil d'aide à la décision</p>
    </div>""", unsafe_allow_html=True)
with h2:
    nl = st.selectbox("🌐", ["fr", "ar"], index=0 if lang == "fr" else 1,
                      label_visibility="collapsed")
    if nl != lang:
        st.session_state.lang = nl
        st.rerun()
with h3:
    if st.button("🔄 Reset"):
        restart()
        st.rerun()

# ── Main tabs ──────────────────────────────────────────────────────────────────
tab_labels = ["🏠 Plan & Budget",
              "📷 Scanner" if _SCANNER_OK else "📷 Scanner (indisponible)",
              "🎨 Style IA" if _STYLE_OK else "🎨 Style IA (indisponible)",
              "🏗️ Vue 3D & AR" if _AR_OK else "🏗️ Vue 3D (indisponible)"]
tab_plan, tab_scan, tab_style, tab_ar = st.tabs(tab_labels)

# ════════════════════════════════════════════════════════════════════════════
# TAB 1 — MAIN QUESTIONNAIRE
# ════════════════════════════════════════════════════════════════════════════
with tab_plan:
    step = st.session_state.step
    pct  = int(step / TOTAL_STEPS * 100)
    st.markdown(f"""<div class="prog-outer">
    <div class="prog-inner" style="width:{pct}%"></div></div>
    <p style="color:#64748B;font-size:0.8rem;margin-top:-1rem">
    Étape {step + 1}/{TOTAL_STEPS}</p>""", unsafe_allow_html=True)

    # Import scanner result if available
    if "scanner_result" in st.session_state:
        sr = st.session_state.scanner_result
        if sr.get("success") and sr["width_m"] > 0 and p.land_width == 0:
            p.land_width = sr["width_m"]
            p.land_depth = sr["depth_m"]
            st.toast(f"Dimensions importées: {sr['width_m']}m × {sr['depth_m']}m")

    if "style_analysis_result" in st.session_state:
        st.session_state.style_analysis = st.session_state.style_analysis_result

    # ── STEP 0: Welcome ───────────────────────────────────────────────────────
    if step == 0:
        st.markdown("""<div class="step-title">
        <span class="step-badge">0</span>Bienvenue sur BINAA</div>""",
        unsafe_allow_html=True)

        c1, c2, c3 = st.columns(3)
        for col, icon, title, desc in [
            (c1, "📷", "Scanner terrain", "Mesurez avec une photo"),
            (c2, "🎨", "Style IA", "Analysez vos inspirations"),
            (c3, "🏗️", "Vue 3D", "Projetez le bâtiment"),
        ]:
            with col:
                st.markdown(f"""<div class="metric-box">
                <div style="font-size:1.8rem">{icon}</div>
                <div class="val" style="font-size:1rem">{title}</div>
                <div class="lbl">{desc}</div></div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""<div class="info-c">
        ℹ️ <strong>BINAA est un outil d'aide à la décision.</strong>
        Les résultats sont indicatifs. Consultez toujours un architecte agréé
        avant de commencer la construction.
        </div>""", unsafe_allow_html=True)

        if st.button("Commencer →"):
            next_step()
            st.rerun()

    # ── STEP 1: Land ──────────────────────────────────────────────────────────
    elif step == 1:
        st.markdown("""<div class="step-title">
        <span class="step-badge">1</span>Votre terrain</div>""",
        unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            w = st.number_input("Largeur (m)", 4.0, 100.0,
                                float(p.land_width) if p.land_width > 0 else 12.0, 0.5)
            d = st.number_input("Profondeur (m)", 4.0, 100.0,
                                float(p.land_depth) if p.land_depth > 0 else 15.0, 0.5)
            # Wilaya selector — show with region for easier navigation
            wil_opts = {
                f"{v['name']} ({v['region']})": k
                for k, v in sorted(WILAYAS.items(), key=lambda x: x[1]["name"])
            }
            wil_names = sorted(wil_opts.keys())
            cur_name  = WILAYAS.get(p.wilaya_code, WILAYAS[16])["name"]
            cur_entry = next((n for n in wil_names if n.startswith(cur_name)), wil_names[0])
            sel_w     = st.selectbox("Wilaya", wil_names, index=wil_names.index(cur_entry))

        with col2:
            zones = {"Urbain (ville)": "urban", "Péri-urbain (banlieue)": "peri_urban",
                     "Rural (campagne)": "rural"}
            zt_k = st.selectbox("Type de zone", list(zones.keys()))
            zt   = zones[zt_k]
            wil_code = wil_opts[sel_w]
            tmp  = ProjectInput(land_width=w, land_depth=d,
                                wilaya_code=wil_code, zone_type=zt)
            net  = tmp.net_buildable_area
            sb   = tmp.setback

            color_class = "ok-c" if net >= 60 else "warn-c" if net >= 40 else "err-c"
            st.markdown(f"""<div class="{color_class}">
            📏 Brut: {w*d:.0f}m² &nbsp;|&nbsp; Constructible: <strong>{net:.0f}m²</strong><br>
            Reculs: avant {sb['front']}m · côtés {sb['sides']}m · arrière {sb['rear']}m
            </div>""", unsafe_allow_html=True)

            # Seismic warning (NEW)
            wil_data = WILAYAS.get(wil_code, {})
            if wil_data.get("seismic") == "high":
                st.markdown("""<div class="warn-c">
                ⚠️ Zone sismique élevée — surcoût structure ~20% inclus dans l'estimation.
                </div>""", unsafe_allow_html=True)

        cp, cn = st.columns([1, 5])
        with cp:
            if st.button("← Retour"): prev_step(); st.rerun()
        with cn:
            if st.button("Continuer →"):
                p.land_width  = w
                p.land_depth  = d
                p.wilaya_code = wil_code
                p.zone_type   = zt
                next_step()
                st.rerun()

    # ── STEP 2: Budget ────────────────────────────────────────────────────────
    elif step == 2:
        st.markdown("""<div class="step-title">
        <span class="step-badge">2</span>Votre budget</div>""",
        unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            budget_opts = {
                "5M–10M DZD":   7_500_000,
                "10M–20M DZD":  15_000_000,
                "20M–35M DZD":  27_500_000,
                "35M–60M DZD":  47_500_000,
                "60M–100M DZD": 80_000_000,
                "Autre montant": -1,
            }
            brange = st.selectbox("Fourchette de budget", list(budget_opts.keys()))
            if budget_opts[brange] == -1:
                raw_b = st.number_input("Montant exact (DZD)", 0, 500_000_000,
                                         int(p.budget_dzd) if p.budget_dzd > 0 else 20_000_000,
                                         1_000_000)
                budget = raw_b
            else:
                budget = budget_opts[brange]

        with col2:
            st.markdown(f"""<div class="info-c">
            💰 Budget sélectionné: <strong>{budget/1_000_000:.1f}M DZD</strong><br>
            Le niveau de finitions sera ajusté automatiquement selon votre budget.<br>
            <em>Ce budget doit couvrir la totalité de la construction clés en main.</em>
            </div>""", unsafe_allow_html=True)

        cp, cn = st.columns([1, 5])
        with cp:
            if st.button("← Retour"): prev_step(); st.rerun()
        with cn:
            if st.button("Continuer →"):
                p.budget_dzd = budget
                next_step()
                st.rerun()

    # ── STEP 3: Family ────────────────────────────────────────────────────────
    elif step == 3:
        st.markdown("""<div class="step-title">
        <span class="step-badge">3</span>Votre famille</div>""",
        unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            occ  = st.number_input("Nombre de personnes", 1, 20, p.occupants)
            gens = st.radio("Générations dans la maison",
                            [1, 2, 3],
                            format_func=lambda x: {
                                1: "1 génération (couple ou famille nucléaire)",
                                2: "2 générations (parents + grands-parents)",
                                3: "3 générations (famille étendue)",
                            }[x],
                            index=p.generations - 1)

        with col2:
            hc = st.checkbox("Local commercial au RDC", value=p.has_commercial)
            hg = st.checkbox("Garage intégré", value=p.has_garage)
            hy = st.checkbox("Cour intérieure (dar)", value=p.has_courtyard)

            # Preview programme (NEW — Part 5)
            preview = generate_house_programme(occ, gens, p.floor_count, hc, hg, hy)
            st.markdown(f"""<div class="info-c">
            🏠 Programme suggéré:<br>
            · {preview.n_chambres} chambre(s) + {preview.n_sdb} SDB + {preview.n_wc_separe} WC séparé<br>
            · {'Salon hôtes + ' if preview.has_salon_hotes else ''}Salon famille<br>
            {'· Bureau ' if preview.has_bureau else ''}{'· Suite grands-parents' if preview.has_suite_gp else ''}<br>
            <em>Vous pourrez ajuster à l'étape suivante.</em>
            </div>""", unsafe_allow_html=True)

        cp, cn = st.columns([1, 5])
        with cp:
            if st.button("← Retour"): prev_step(); st.rerun()
        with cn:
            if st.button("Continuer →"):
                p.occupants      = occ
                p.generations    = gens
                p.has_commercial = hc
                p.has_garage     = hg
                p.has_courtyard  = hy
                # Regenerate programme
                p.programme = generate_house_programme(occ, gens, p.floor_count, hc, hg, hy)
                next_step()
                st.rerun()

    # ── STEP 4: Programme Editor (NEW — Part 5) ──────────────────────────────
    elif step == 4:
        st.markdown("""<div class="step-title">
        <span class="step-badge">4</span>Ajustez votre programme (optionnel)</div>""",
        unsafe_allow_html=True)

        st.markdown("""<div class="info-c">
        Le programme a été généré automatiquement. Vous pouvez l'ajuster ici
        selon vos préférences.
        </div>""", unsafe_allow_html=True)

        prog = p.programme if p.programme else generate_house_programme(
            p.occupants, p.generations, p.floor_count,
            p.has_commercial, p.has_garage, p.has_courtyard
        )

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Pièces")
            n_ch  = st.number_input("Chambres", 1, 8, prog.n_chambres)
            n_sdb = st.number_input("Salles de bain (SDB)", 1, 5, prog.n_sdb)
            n_wc  = st.number_input("WC séparés (invités)", 0, 3, prog.n_wc_separe)
            h_sg  = st.checkbox("Salon d'hôtes séparé", value=prog.has_salon_hotes)
            h_sf  = st.checkbox("Salon famille", value=prog.has_salon_famille)
            h_bur = st.checkbox("Bureau", value=prog.has_bureau)
            h_gp  = st.checkbox("Suite grands-parents (RDC)", value=prog.has_suite_gp)

        with col2:
            st.subheader("Tailles souhaitées (m²)")
            a_cp  = st.slider("Chambre principale", 12, 30, int(prog.area_chambre_principale))
            a_ce  = st.slider("Chambre enfants",     9, 20, int(prog.area_chambre_enfant))
            a_sh  = st.slider("Salon hôtes",         15, 40, int(prog.area_salon_hotes))
            a_sf  = st.slider("Salon famille",       12, 35, int(prog.area_salon_famille))
            a_cu  = st.slider("Cuisine",              8, 25, int(prog.area_cuisine))

            total_est = (n_ch * a_ce + a_cp + n_sdb * 5.5 +
                         (a_sh if h_sg else 0) + a_sf + a_cu + 15)  # 15 for circulation
            st.markdown(f"""<div class="info-c">
            📐 Surface totale estimée: <strong>~{total_est:.0f} m²</strong><br>
            (hors escaliers et murs)
            </div>""", unsafe_allow_html=True)

        cp, cn = st.columns([1, 5])
        with cp:
            if st.button("← Retour"): prev_step(); st.rerun()
        with cn:
            if st.button("Continuer →"):
                prog.n_chambres              = n_ch
                prog.n_sdb                   = n_sdb
                prog.n_wc_separe             = n_wc
                prog.has_salon_hotes         = h_sg
                prog.has_salon_famille       = h_sf
                prog.has_bureau              = h_bur
                prog.has_suite_gp            = h_gp
                prog.area_chambre_principale = a_cp
                prog.area_chambre_enfant     = a_ce
                prog.area_salon_hotes        = a_sh
                prog.area_salon_famille      = a_sf
                prog.area_cuisine            = a_cu
                prog.has_garage              = p.has_garage
                prog.has_commercial          = p.has_commercial
                prog.has_courtyard           = p.has_courtyard
                prog.has_escalier            = (p.floor_count >= 1)
                p.programme = prog
                next_step()
                st.rerun()

    # ── STEP 5: Style ─────────────────────────────────────────────────────────
    elif step == 5:
        st.markdown("""<div class="step-title">
        <span class="step-badge">5</span>Style et niveaux</div>""",
        unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            floors_opts = {
                "Plain-pied (R+0)":    0,
                "2 niveaux (R+1)":     1,
                "3 niveaux (R+2)":     2,
            }
            fl_k = st.selectbox("Nombre de niveaux", list(floors_opts.keys()),
                                 index=p.floor_count)
            fl   = floors_opts[fl_k]
            rt   = st.radio("Type de toiture",
                            ["Toiture plate (terrasse)", "Toiture en pente (tuiles)"],
                            index=0 if p.roof_type == "flat" else 1)
            roof = "flat" if rt.startswith("Toiture plate") else "pitched"

        with col2:
            style_opts = {
                "Moderne":        "modern",
                "Traditionnel":   "traditional",
                "Rustique/Rural": "rustic",
            }
            st_k = st.selectbox("Style architectural", list(style_opts.keys()),
                                  index=list(style_opts.values()).index(p.style_tag)
                                  if p.style_tag in style_opts.values() else 0)
            style = style_opts[st_k]

            if st.session_state.style_analysis:
                a = st.session_state.style_analysis
                sl = {"modern": "Moderne", "traditional": "Traditionnel", "rustic": "Rustique"}
                st.markdown(f"""<div class="ok-c">
                🎨 Style IA: <strong>{sl.get(a.detected_style, a.detected_style)}</strong>
                (confiance {a.confidence*100:.0f}%) — influence la recommandation.
                </div>""", unsafe_allow_html=True)

        cp, cn = st.columns([1, 5])
        with cp:
            if st.button("← Retour"): prev_step(); st.rerun()
        with cn:
            if st.button("Continuer →"):
                p.floor_count = fl
                p.roof_type   = roof
                p.style_tag   = style
                if p.programme:
                    p.programme.has_escalier = (fl >= 1)
                next_step()
                st.rerun()

    # ── STEP 6: Confirm & Generate ───────────────────────────────────────────
    elif step == 6:
        st.markdown("""<div class="step-title">
        <span class="step-badge">6</span>Récapitulatif — Générer le concept</div>""",
        unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        wil_name = WILAYAS.get(p.wilaya_code, {}).get("name", "?")
        seismic  = WILAYAS.get(p.wilaya_code, {}).get("seismic", "medium")

        with col1:
            st.markdown(f"""<div class="metric-box">
            <div class="val">{p.land_width:.0f}×{p.land_depth:.0f}m</div>
            <div class="lbl">Terrain · {wil_name}</div></div>""",
            unsafe_allow_html=True)
        with col2:
            st.markdown(f"""<div class="metric-box">
            <div class="val">{p.budget_dzd/1_000_000:.1f}M</div>
            <div class="lbl">Budget DZD</div></div>""",
            unsafe_allow_html=True)
        with col3:
            fl_label = {0: "R+0", 1: "R+1", 2: "R+2"}
            st.markdown(f"""<div class="metric-box">
            <div class="val">{p.occupants} pers. · {p.generations} gén.</div>
            <div class="lbl">{fl_label[p.floor_count]} · {p.style_tag}</div></div>""",
            unsafe_allow_html=True)

        if seismic == "high":
            st.markdown("""<div class="warn-c">
            ⚠️ Zone sismique élevée — renforcement structurel obligatoire (+20% coût gros œuvre)
            </div>""", unsafe_allow_html=True)

        prog_list = p.programme.to_programme_list() if p.programme else []
        st.markdown(f"""<div class="info-c">
        🏠 Programme: {', '.join(prog_list[:12])}{'...' if len(prog_list) > 12 else ''}
        </div>""", unsafe_allow_html=True)

        st.markdown("""<div class="disclaimer">
        ℹ️ BINAA génère un concept indicatif. Consultez un architecte agréé et un ingénieur
        de structure avant tout permis ou travaux. Les coûts sont des estimations avec ±30% de marge.
        </div>""", unsafe_allow_html=True)

        cp, cg = st.columns([1, 5])
        with cp:
            if st.button("← Retour"): prev_step(); st.rerun()
        with cg:
            if st.button("🏗️ Générer mon concept BINAA →"):
                with st.spinner("Analyse en cours..."):
                    # Auto-detect budget tier
                    # We need an estimated area — use net_buildable * (floors+1)
                    approx_area = p.net_buildable_area * (p.floor_count + 1)
                    p.budget_tier = classify_budget_tier(p.budget_dzd, approx_area)

                    template, scores = match_template(
                        p, style_analysis=st.session_state.style_analysis)
                    cost          = full_cost_estimate(template, p)
                    scaled_rooms  = scale_template_to_land(
                        template, p.land_width, p.land_depth)

                    st.session_state.template    = template
                    st.session_state.cost        = cost
                    st.session_state.scaled_rooms= scaled_rooms

                next_step()
                st.rerun()

    # ── STEP 7: Floor Plan ────────────────────────────────────────────────────
    elif step == 7:
        template     = st.session_state.template
        cost         = st.session_state.cost
        scaled_rooms = st.session_state.scaled_rooms

        if not template:
            st.error("Erreur: concept non généré. Recommencez depuis l'étape 6.")
            if st.button("← Retour"): prev_step(); st.rerun()
        else:
            st.markdown(f"""<div class="step-title">
            <span class="step-badge">7</span>{template['name']}</div>""",
            unsafe_allow_html=True)

            # Summary metrics
            c1, c2, c3, c4 = st.columns(4)
            status, color, msg = get_budget_status(p.budget_dzd, cost)
            with c1:
                st.markdown(f"""<div class="metric-box">
                <div class="val">{cost['built_area']:.0f} m²</div>
                <div class="lbl">Surface bâtie</div></div>""", unsafe_allow_html=True)
            with c2:
                st.markdown(f"""<div class="metric-box">
                <div class="val" style="color:{color}">{cost['total_low']/1e6:.1f}–{cost['total_high']/1e6:.1f}M</div>
                <div class="lbl">Estimation DZD</div></div>""", unsafe_allow_html=True)
            with c3:
                st.markdown(f"""<div class="metric-box">
                <div class="val">{cost['cost_per_m2_low']:,.0f}–{cost['cost_per_m2_high']:,.0f}</div>
                <div class="lbl">DZD/m²</div></div>""", unsafe_allow_html=True)
            with c4:
                fl_lab = {0:"R+0",1:"R+1",2:"R+2"}
                st.markdown(f"""<div class="metric-box">
                <div class="val">{fl_lab.get(template['floors'],'R+?')}</div>
                <div class="lbl">{template['id']}</div></div>""", unsafe_allow_html=True)

            # Budget status
            st.markdown(f"""<div class="{'ok-c' if status=='ok' else 'warn-c' if status=='tight' else 'err-c'}">
            {msg}
            </div>""", unsafe_allow_html=True)

            # Floor plan render
            with st.spinner("Rendu du plan..."):
                fp_bytes = render_floor_plan(
                    scaled_rooms, template, p.land_width, p.land_depth, lang)
            st.image(fp_bytes, use_container_width=True)

            # Template description
            st.markdown(f"""<div class="info-c">
            📋 <strong>{template['name']}</strong><br>
            {template['description']}<br>
            <em>Occupants: {template['min_occupants']}–{template['max_occupants']} personnes</em>
            </div>""", unsafe_allow_html=True)

            cp, cn = st.columns([1, 5])
            with cp:
                if st.button("← Retour"): prev_step(); st.rerun()
            with cn:
                if st.button("Continuer vers le coût →"):
                    next_step()
                    st.rerun()

    # ── STEP 8: Cost & Materials ──────────────────────────────────────────────
    elif step == 8:
        template = st.session_state.template
        cost     = st.session_state.cost

        if not template:
            st.error("Erreur: revenez à l'étape 6.")
        else:
            st.markdown("""<div class="step-title">
            <span class="step-badge">8</span>Estimation des coûts & matériaux</div>""",
            unsafe_allow_html=True)

            # Cost chart
            with st.spinner("Rendu du graphique..."):
                cost_bytes = render_cost_chart(cost, p.budget_dzd)
            st.image(cost_bytes, use_container_width=True)

            # Cost breakdown table
            with st.expander("📊 Détail des coûts", expanded=False):
                for cat, (lo, hi) in cost["breakdown"].items():
                    st.markdown(
                        f"**{cat}**: {lo/1e6:.2f}M – {hi/1e6:.2f}M DZD"
                    )
                st.markdown(f"---")
                st.markdown(
                    f"**TOTAL**: {cost['total_low']/1e6:.1f}M – {cost['total_high']/1e6:.1f}M DZD"
                )

            # Materials
            st.markdown("### Matériaux recommandés")
            materials = get_materials(p.budget_tier, p.wilaya_tier)
            tier_label = {"eco": "Économique", "std": "Standard", "prem": "Premium"}
            st.markdown(f"*Niveau: {tier_label.get(p.budget_tier, p.budget_tier)}*")

            for category, items in materials.items():
                with st.expander(f"📦 {category}"):
                    for item in items:
                        name = item["name"] if lang == "fr" else item["name_ar"]
                        st.markdown(
                            f"• **{name}** — {item['price_low']:,}–{item['price_high']:,} "
                            f"DZD/{item['unit']} *(Disponibilité: {item['avail']})*"
                        )

            # Export
            st.markdown("### Exporter")
            col_pdf, col_3d = st.columns(2)
            with col_pdf:
                if st.button("📄 Télécharger résumé (PNG)"):
                    with st.spinner("Génération du résumé..."):
                        summary = render_summary_figure(
                            st.session_state.scaled_rooms, template, cost, p, lang)
                    st.download_button(
                        label="⬇️ Télécharger",
                        data=summary,
                        file_name=f"BINAA_{template['id']}_{p.wilaya_name}.png",
                        mime="image/png",
                    )
            with col_3d:
                if st.button("🏗️ Vue 3D"):
                    with st.spinner("Rendu 3D..."):
                        img_3d = render_3d_massing(template, p.land_width, p.land_depth, p.roof_type)
                    st.image(img_3d, use_container_width=True)

            cp, cn = st.columns([1, 5])
            with cp:
                if st.button("← Retour"): prev_step(); st.rerun()
            with cn:
                if st.button("🔄 Nouveau concept"):
                    restart()
                    st.rerun()

    # ── STEP 9+: Complete ────────────────────────────────────────────────────
    else:
        st.success("✅ Concept BINAA généré avec succès !")
        if st.button("🔄 Nouveau concept"):
            restart()
            st.rerun()

# ════════════════════════════════════════════════════════════════════════════
# TAB 2 — SCANNER
# ════════════════════════════════════════════════════════════════════════════
with tab_scan:
    if _SCANNER_OK:
        render_scanner_ui()
    else:
        st.info("Module Scanner non disponible. Installez: `pip install opencv-python`")

# ════════════════════════════════════════════════════════════════════════════
# TAB 3 — STYLE AI
# ════════════════════════════════════════════════════════════════════════════
with tab_style:
    if _STYLE_OK:
        render_style_ai_ui()
    else:
        st.info("Module Style IA non disponible. Installez: `pip install transformers torch`")

# ════════════════════════════════════════════════════════════════════════════
# TAB 4 — 3D / AR
# ════════════════════════════════════════════════════════════════════════════
with tab_ar:
    if _AR_OK:
        render_ar_viewer_ui()
    else:
        template = st.session_state.get("template")
        if template:
            st.markdown("### Vue 3D")
            with st.spinner("Rendu 3D..."):
                img_3d = render_3d_massing(
                    template,
                    st.session_state.project.land_width or 12,
                    st.session_state.project.land_depth or 15,
                    st.session_state.project.roof_type,
                )
            st.image(img_3d, use_container_width=True)
        else:
            st.info("Générez d'abord un concept (Tab Plan & Budget) pour voir la vue 3D.")
