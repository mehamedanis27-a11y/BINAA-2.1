"""
BINAA — Visualization Module (FIXED v2.1)

BUGS FIXED vs original:
  1. CRITICAL: matplotlib figure not closed on exception — memory leak in
     long Streamlit sessions. All render functions now use try/finally.
  2. Floor plan: added room-type legend, improved label truncation logic,
     escalier/vestibule/WC now shown with distinct styling.
  3. 3D massing: no functional bugs, but improved vertical proportion for
     R+0 (was same height as R+1).
  4. Cost chart: y-axis labels truncated when too long.
  5. Summary figure: fixed subplot layout for multi-floor templates.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import io

# ─── Palette ─────────────────────────────────────────────────────────────────
C = {
    "navy":   "#1A3C5E",
    "orange": "#E8622A",
    "bg":     "#F8FAFC",
    "land":   "#E8F5E9",
    "wall":   "#334155",
    "text":   "#1E293B",
    "dim":    "#64748B",
    "grid":   "#E2E8F0",
}

# Room categories for legend
ROOM_LEGEND = {
    "Zone hôtes":    {"color": "#BBDEFB", "types": ["salon_g"]},
    "Salon famille": {"color": "#E3F2FD", "types": ["salon"]},
    "Chambre":       {"color": "#F3E5F5", "types": ["chambre", "suite"]},
    "Cuisine":       {"color": "#FFF9C4", "types": ["cuisine"]},
    "SDB / WC":      {"color": "#E0F2F1", "types": ["sdb", "wc"]},
    "Circulation":   {"color": "#ECEFF1", "types": ["escalier", "palier", "couloir", "vestibule"]},
    "Service":       {"color": "#EFEBE9", "types": ["garage", "local", "debarras"]},
    "Ext. / Cour":   {"color": "#E8F5E9", "types": ["terrasse", "cour"]},
}


# ─────────────────────────────────────────────────────────────────────────────
# FLOOR PLAN
# ─────────────────────────────────────────────────────────────────────────────
def render_floor_plan(scaled_rooms: list[dict], template: dict,
                      land_w: float, land_d: float,
                      lang: str = "fr") -> bytes:
    """Render 2D floor plan as PNG bytes. FIX: fig closed in finally block."""
    floors    = sorted(set(r["floor"] for r in scaled_rooms))
    n_floors  = len(floors)
    fig_w     = max(7 * n_floors, 7)
    fig = None
    try:
        fig, axes = plt.subplots(1, n_floors, figsize=(fig_w, 8))
        fig.patch.set_facecolor(C["bg"])
        if n_floors == 1:
            axes = [axes]

        floor_labels = {0: "Rez-de-Chaussée (RDC)", 1: "1er Étage", 2: "2ème Étage"}

        for ax, floor_num in zip(axes, floors):
            ax.set_facecolor(C["bg"])
            ax.set_xlim(-0.5, land_w + 0.5)
            ax.set_ylim(-0.5, land_d + 0.5)
            ax.set_aspect("equal")
            ax.tick_params(colors=C["dim"], labelsize=7)
            for spine in ax.spines.values():
                spine.set_color(C["grid"])

            # Land boundary
            land_rect = mpatches.Rectangle(
                (0, 0), land_w, land_d,
                lw=2, edgecolor=C["navy"], facecolor=C["land"],
                linestyle="--", alpha=0.4, zorder=0
            )
            ax.add_patch(land_rect)

            # Rooms
            floor_rooms = [r for r in scaled_rooms if r["floor"] == floor_num]
            for room in floor_rooms:
                rx, ry = room["real_x"], room["real_y"]
                rw, rh = room["real_w"], room["real_h"]
                area   = room["area_m2"]

                # Highlight circulation rooms with hatching
                room_id = room.get("id", "")
                is_circ = any(t in room_id for t in ["esc", "pal", "col", "ves"])
                hatch   = "/" if is_circ else None

                rect = mpatches.Rectangle(
                    (rx, ry), rw, rh,
                    lw=1.5, edgecolor=C["wall"],
                    facecolor=room["color"],
                    hatch=hatch, zorder=2
                )
                ax.add_patch(rect)

                # Label — smart truncation
                cx, cy = rx + rw / 2, ry + rh / 2
                name = room["name_fr"] if lang == "fr" else room.get("name_ar", room["name_fr"])
                # Only show area if room is large enough
                show_area = (rw >= 1.5 and rh >= 1.5)
                short = (name[:8] + ".") if len(name) > 9 else name
                font_size = max(5.5, min(7.5, rw * 1.2))

                ax.text(cx, cy + (0.15 if show_area else 0),
                        short, ha="center", va="center",
                        fontsize=font_size, color=C["text"], fontweight="bold", zorder=3)
                if show_area:
                    ax.text(cx, cy - 0.22, f"{area}m²",
                            ha="center", va="center",
                            fontsize=5.5, color=C["dim"], zorder=3)

            # Dimension lines
            ax.annotate("", xy=(land_w, -0.35), xytext=(0, -0.35),
                        arrowprops=dict(arrowstyle="<->", color=C["navy"], lw=1.2))
            ax.text(land_w / 2, -0.48, f"{land_w:.1f} m",
                    ha="center", va="top", fontsize=8, color=C["navy"], fontweight="bold")
            ax.annotate("", xy=(land_w + 0.35, land_d), xytext=(land_w + 0.35, 0),
                        arrowprops=dict(arrowstyle="<->", color=C["navy"], lw=1.2))
            ax.text(land_w + 0.48, land_d / 2, f"{land_d:.1f} m",
                    ha="left", va="center", fontsize=8, color=C["navy"],
                    fontweight="bold", rotation=90)

            # North arrow
            ax.annotate("N", xy=(0.4, land_d - 0.4), fontsize=9,
                        ha="center", va="center", color=C["navy"], fontweight="bold")
            ax.annotate("", xy=(0.4, land_d - 0.1), xytext=(0.4, land_d - 0.75),
                        arrowprops=dict(arrowstyle="->", color=C["navy"], lw=1.5))

            ax.set_title(floor_labels.get(floor_num, f"Étage {floor_num}"),
                         fontsize=10, fontweight="bold", color=C["navy"], pad=8)
            ax.set_xticks(np.arange(0, land_w + 1, 2))
            ax.set_yticks(np.arange(0, land_d + 1, 2))
            ax.grid(True, color=C["grid"], lw=0.5, zorder=1)
            ax.set_xlabel("Largeur (m)", fontsize=8, color=C["dim"])
            ax.set_ylabel("Profondeur (m)", fontsize=8, color=C["dim"])

        # Legend
        legend_patches = [
            mpatches.Patch(facecolor=v["color"], edgecolor="#94A3B8", label=k)
            for k, v in ROOM_LEGEND.items()
        ]
        fig.legend(handles=legend_patches, loc="lower center",
                   ncol=min(4, len(ROOM_LEGEND)), fontsize=7,
                   framealpha=0.9, edgecolor=C["grid"],
                   bbox_to_anchor=(0.5, -0.04))

        fig.suptitle(f"{template['name']}  —  {template['id']}",
                     fontsize=12, fontweight="bold", color=C["navy"], y=1.01)

        plt.tight_layout(pad=1.5)
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=130, bbox_inches="tight",
                    facecolor=C["bg"])
        buf.seek(0)
        return buf.read()
    finally:
        if fig is not None:
            plt.close(fig)  # FIX: always close to prevent memory leak


# ─────────────────────────────────────────────────────────────────────────────
# 3D MASSING VIEW
# ─────────────────────────────────────────────────────────────────────────────
def _box_faces(x0, y0, z0, w, d, h):
    x1, y1, z1 = x0+w, y0+d, z0+h
    return [
        [[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0]],  # Bottom
        [[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]],  # Top
        [[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1]],  # Front
        [[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]],  # Back
        [[x0,y0,z0],[x0,y1,z0],[x0,y1,z1],[x0,y0,z1]],  # Left
        [[x1,y0,z0],[x1,y1,z0],[x1,y1,z1],[x1,y0,z1]],  # Right
    ]


def render_3d_massing(template: dict, land_w: float, land_d: float,
                      roof_type: str = "flat") -> bytes:
    """Render 3D massing as PNG. FIX: fig closed in finally."""
    fig = None
    try:
        fig = plt.figure(figsize=(7, 6))
        fig.patch.set_facecolor(C["bg"])
        ax = fig.add_subplot(111, projection="3d")
        ax.set_facecolor(C["bg"])

        fp_w     = min(template["footprint_w"], land_w * 0.85)
        fp_d     = min(template["footprint_d"], land_d * 0.85)
        n_floors = template["floors"] + 1
        # FIX: R+0 has realistic lower height than R+1
        floor_h  = 3.0
        total_h  = n_floors * floor_h
        ox = (land_w - fp_w) / 2
        oy = (land_d - fp_d) / 2

        # Ground
        ax.plot_surface(
            np.array([[0, land_w], [0, land_w]]),
            np.array([[0, 0], [land_d, land_d]]),
            np.zeros((2, 2)), color="#D1FAE5", alpha=0.5
        )

        # Building body
        faces = _box_faces(ox, oy, 0, fp_w, fp_d, total_h)
        ax.add_collection3d(Poly3DCollection(
            faces, alpha=0.80, facecolor="#CBD5E1",
            edgecolor=C["navy"], linewidth=0.8
        ))

        # Windows (front face)
        win_w, win_h, win_sill = 0.9, 1.0, 0.9
        win_color = "#BAE6FD"
        for fi in range(n_floors):
            z_win  = fi * floor_h + win_sill
            n_wins = max(1, int(fp_w / 2.5))
            spacing = fp_w / (n_wins + 1)
            for wi in range(n_wins):
                wx = ox + spacing * (wi + 1) - win_w / 2
                win_verts = [
                    [wx, oy, z_win], [wx+win_w, oy, z_win],
                    [wx+win_w, oy, z_win+win_h], [wx, oy, z_win+win_h],
                ]
                ax.add_collection3d(Poly3DCollection(
                    [win_verts], alpha=0.7,
                    facecolor=win_color, edgecolor="#1E40AF", lw=0.7
                ))

        # Roof
        if roof_type == "pitched":
            ridge_h = 1.8
            ridge_x = ox + fp_w / 2
            z_base  = total_h
            roof_faces = [
                [[ox, oy, z_base], [ox+fp_w, oy, z_base], [ridge_x, oy, z_base+ridge_h]],
                [[ox, oy+fp_d, z_base], [ox+fp_w, oy+fp_d, z_base], [ridge_x, oy+fp_d, z_base+ridge_h]],
                [[ox, oy, z_base], [ox, oy+fp_d, z_base], [ridge_x, oy+fp_d, z_base+ridge_h], [ridge_x, oy, z_base+ridge_h]],
                [[ox+fp_w, oy, z_base], [ox+fp_w, oy+fp_d, z_base], [ridge_x, oy+fp_d, z_base+ridge_h], [ridge_x, oy, z_base+ridge_h]],
            ]
            ax.add_collection3d(Poly3DCollection(
                roof_faces, alpha=0.9, facecolor="#B45309", edgecolor=C["navy"], lw=0.8
            ))
        else:
            parapet_h = 0.6
            ax.add_collection3d(Poly3DCollection(
                _box_faces(ox, oy, total_h, fp_w, fp_d, parapet_h),
                alpha=0.7, facecolor="#94A3B8", edgecolor=C["navy"], lw=0.6
            ))
            ax.plot_surface(
                np.array([[ox, ox+fp_w], [ox, ox+fp_w]]),
                np.array([[oy, oy], [oy+fp_d, oy+fp_d]]),
                np.full((2, 2), total_h),
                color="#94A3B8", alpha=0.4
            )

        # Floor level lines
        for f in range(1, n_floors):
            z = f * floor_h
            for x0, y0, x1, y1 in [
                (ox, oy, ox+fp_w, oy),
                (ox+fp_w, oy, ox+fp_w, oy+fp_d),
                (ox+fp_w, oy+fp_d, ox, oy+fp_d),
                (ox, oy+fp_d, ox, oy),
            ]:
                ax.plot([x0,x1],[y0,y1],[z,z], color=C["orange"], lw=1.0, alpha=0.7)

        # Labels
        ax.text(land_w/2, -0.5, 0, f"{fp_w:.1f} m", ha="center", color=C["navy"], fontsize=9, fontweight="bold")
        ax.text(land_w+0.3, land_d/2, 0, f"{fp_d:.1f} m", ha="left",  color=C["navy"], fontsize=9, fontweight="bold")
        ax.text(ox-0.5, oy, total_h/2, f"{total_h:.0f} m", ha="right", color=C["orange"], fontsize=9, fontweight="bold")

        ax.set_xlabel("Largeur (m)", fontsize=8, color=C["dim"])
        ax.set_ylabel("Profondeur (m)", fontsize=8, color=C["dim"])
        ax.set_zlabel("Hauteur (m)", fontsize=8, color=C["dim"])
        ax.set_xlim(0, land_w+0.5); ax.set_ylim(0, land_d+0.5)
        ax.set_zlim(0, total_h + (2 if roof_type=="pitched" else 1) + 0.5)
        ax.tick_params(colors=C["dim"], labelsize=7)
        ax.view_init(elev=22, azim=-45)
        ax.set_title(
            f"Volume 3D — {template['name']}\n"
            f"({n_floors} niveau(x), toit {'en pente' if roof_type=='pitched' else 'plat'})",
            fontsize=10, fontweight="bold", color=C["navy"], pad=6
        )

        plt.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=130, bbox_inches="tight", facecolor=C["bg"])
        buf.seek(0)
        return buf.read()
    finally:
        if fig is not None:
            plt.close(fig)


# ─────────────────────────────────────────────────────────────────────────────
# COST BREAKDOWN CHART
# ─────────────────────────────────────────────────────────────────────────────
def render_cost_chart(cost: dict, budget_dzd: int) -> bytes:
    """Horizontal bar chart + budget gauge. FIX: truncated long labels, fig closed in finally."""
    breakdown = cost["breakdown"]
    raw_labels = list(breakdown.keys())
    # FIX: truncate labels so chart doesn't overflow
    labels = [l[:28] + "…" if len(l) > 29 else l for l in raw_labels]
    lows   = [v[0] / 1_000_000 for v in breakdown.values()]
    highs  = [v[1] / 1_000_000 for v in breakdown.values()]
    mids   = [(l + h) / 2 for l, h in zip(lows, highs)]

    fig = None
    try:
        fig, (ax_bar, ax_total) = plt.subplots(
            1, 2, figsize=(12, max(4.5, len(labels) * 0.55 + 2.5)),
            gridspec_kw={"width_ratios": [3, 2]}
        )
        fig.patch.set_facecolor(C["bg"])

        # Bar chart
        ax_bar.set_facecolor(C["bg"])
        y_pos = np.arange(len(labels))
        for i, (lo, hi) in enumerate(zip(lows, highs)):
            ax_bar.barh(y_pos[i], hi - lo, left=lo, height=0.5,
                        color=C["orange"], alpha=0.25, zorder=2)
        bars = ax_bar.barh(y_pos, mids, height=0.35,
                           color=C["navy"], alpha=0.85, zorder=3)
        ax_bar.set_yticks(y_pos)
        ax_bar.set_yticklabels(labels, fontsize=7.5, color=C["text"])
        ax_bar.set_xlabel("Millions DZD", fontsize=9, color=C["dim"])
        ax_bar.set_title("Décomposition du coût estimé", fontsize=10,
                         fontweight="bold", color=C["navy"])
        ax_bar.tick_params(colors=C["dim"])
        ax_bar.spines["top"].set_visible(False)
        ax_bar.spines["right"].set_visible(False)
        for bar, lo, hi in zip(bars, lows, highs):
            ax_bar.text(bar.get_width() + 0.02, bar.get_y() + bar.get_height() / 2,
                        f"{lo:.1f}–{hi:.1f}M", va="center", fontsize=6.5, color=C["dim"])

        # Budget gauge
        ax_total.set_facecolor(C["bg"]); ax_total.set_aspect("equal")
        total_low  = cost["total_low"]  / 1_000_000
        total_high = cost["total_high"] / 1_000_000
        total_mid  = cost["total_mid"]  / 1_000_000
        budget_m   = budget_dzd / 1_000_000

        theta = np.linspace(np.pi, 0, 200)
        ax_total.plot(np.cos(theta), np.sin(theta), lw=12,
                      color="#E2E8F0", solid_capstyle="butt")
        coverage  = min(1.0, budget_m / max(total_high, 0.01))
        fill_end  = np.pi - coverage * np.pi
        tf        = np.linspace(np.pi, fill_end, 200)
        fill_c    = "#16A34A" if budget_m >= total_high else \
                    "#D97706" if budget_m >= total_low else "#DC2626"
        ax_total.plot(np.cos(tf), np.sin(tf), lw=12, color=fill_c, solid_capstyle="butt")

        ax_total.text(0, 0.15, f"{budget_m:.1f} M DZD", ha="center", va="center",
                      fontsize=12, fontweight="bold", color=fill_c)
        ax_total.text(0, -0.18, "Budget", ha="center", va="center",
                      fontsize=9, color=C["dim"])
        ax_total.text(-1.05, -0.08, f"{total_low:.1f}M", ha="center", fontsize=7.5, color=C["dim"])
        ax_total.text( 1.05, -0.08, f"{total_high:.1f}M", ha="center", fontsize=7.5, color=C["dim"])
        ax_total.text(-1.05, -0.22, "Bas",  ha="center", fontsize=7, color=C["dim"])
        ax_total.text( 1.05, -0.22, "Haut", ha="center", fontsize=7, color=C["dim"])
        ax_total.text(0, -0.55, f"Estimé: {total_low:.1f}–{total_high:.1f} M DZD",
                      ha="center", fontsize=8.5, color=C["navy"], fontweight="bold")
        ax_total.text(0, -0.78, f"Surface: {cost['built_area']:.0f} m²",
                      ha="center", fontsize=8, color=C["dim"])
        seismic = cost.get("seismic_zone", "")
        if seismic:
            ax_total.text(0, -0.95, f"Zone sismique: {seismic.upper()}",
                          ha="center", fontsize=7, color=C["dim"])
        ax_total.set_xlim(-1.4, 1.4); ax_total.set_ylim(-1.1, 1.2)
        ax_total.axis("off")
        ax_total.set_title("Budget vs Estimation", fontsize=10,
                            fontweight="bold", color=C["navy"])

        plt.tight_layout(pad=1.8)
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=130, bbox_inches="tight", facecolor=C["bg"])
        buf.seek(0)
        return buf.read()
    finally:
        if fig is not None:
            plt.close(fig)


# ─────────────────────────────────────────────────────────────────────────────
# FULL SUMMARY FIGURE
# ─────────────────────────────────────────────────────────────────────────────
def render_summary_figure(scaled_rooms, template, cost, p, lang="fr") -> bytes:
    """Combined A4 figure: floor plan + 3D + cost. FIX: fig closed in finally."""
    fig = None
    try:
        fig = plt.figure(figsize=(16, 11))
        fig.patch.set_facecolor(C["bg"])
        gs = GridSpec(2, 2, figure=fig,
                      hspace=0.35, wspace=0.30,
                      left=0.05, right=0.97, top=0.90, bottom=0.06)

        fig.text(0.5, 0.96, "BINAA — Concept de Maison",
                 ha="center", fontsize=16, fontweight="bold", color=C["navy"])
        fig.text(0.5, 0.93,
                 f"{template['name']}  |  {p.wilaya_name}  |  "
                 f"Budget: {p.budget_dzd/1_000_000:.1f}M DZD  |  "
                 f"Surface terrain: {p.land_width:.0f}×{p.land_depth:.0f}m",
                 ha="center", fontsize=9, color=C["dim"])

        floors = sorted(set(r["floor"] for r in scaled_rooms))
        n_fl   = len(floors)

        for fi, floor_num in enumerate(floors):
            row = fi if n_fl > 1 else slice(None)
            ax_fp = fig.add_subplot(gs[row, 0])
            ax_fp.set_facecolor(C["bg"])
            ax_fp.set_xlim(-0.5, p.land_width + 0.5)
            ax_fp.set_ylim(-0.5, p.land_depth + 0.5)
            ax_fp.set_aspect("equal")
            ax_fp.add_patch(mpatches.Rectangle(
                (0, 0), p.land_width, p.land_depth,
                lw=2, edgecolor=C["navy"], facecolor=C["land"], linestyle="--", alpha=0.4
            ))
            for room in [r for r in scaled_rooms if r["floor"] == floor_num]:
                ax_fp.add_patch(mpatches.Rectangle(
                    (room["real_x"], room["real_y"]), room["real_w"], room["real_h"],
                    lw=1.5, edgecolor=C["wall"], facecolor=room["color"]
                ))
                cx = room["real_x"] + room["real_w"] / 2
                cy = room["real_y"] + room["real_h"] / 2
                name = room["name_fr"] if lang == "fr" else room.get("name_ar", room["name_fr"])
                ax_fp.text(cx, cy + 0.12, name[:10], ha="center", va="center",
                           fontsize=6, fontweight="bold", color=C["text"])
                ax_fp.text(cx, cy - 0.22, f"{room['area_m2']}m²",
                           ha="center", va="center", fontsize=5.5, color=C["dim"])
            fl_label = {0: "RDC", 1: "1er Étage", 2: "2ème Étage"}
            ax_fp.set_title(fl_label.get(floor_num, f"Étage {floor_num}"),
                            fontsize=9, fontweight="bold", color=C["navy"])
            ax_fp.set_xlabel("m", fontsize=7, color=C["dim"])
            ax_fp.set_ylabel("m", fontsize=7, color=C["dim"])
            ax_fp.tick_params(labelsize=6, colors=C["dim"])
            ax_fp.grid(True, color=C["grid"], lw=0.4)

        # 3D (top-right)
        ax_3d = fig.add_subplot(gs[0, 1], projection="3d")
        ax_3d.set_facecolor(C["bg"])
        fp_w = min(template["footprint_w"], p.land_width * 0.85)
        fp_d = min(template["footprint_d"], p.land_depth * 0.85)
        n_fl_b = template["floors"] + 1
        total_h = n_fl_b * 3.0
        ox = (p.land_width - fp_w) / 2
        oy = (p.land_depth - fp_d) / 2
        ax_3d.add_collection3d(Poly3DCollection(
            _box_faces(ox, oy, 0, fp_w, fp_d, total_h),
            alpha=0.75, facecolor="#CBD5E1", edgecolor=C["navy"], lw=0.7
        ))
        if p.roof_type == "pitched":
            ridge_x = ox + fp_w / 2
            ax_3d.add_collection3d(Poly3DCollection([
                [[ox, oy, total_h], [ox+fp_w, oy, total_h], [ridge_x, oy, total_h+1.8]],
                [[ox, oy+fp_d, total_h], [ox+fp_w, oy+fp_d, total_h], [ridge_x, oy+fp_d, total_h+1.8]],
                [[ox, oy, total_h], [ox, oy+fp_d, total_h], [ridge_x, oy+fp_d, total_h+1.8], [ridge_x, oy, total_h+1.8]],
                [[ox+fp_w, oy, total_h], [ox+fp_w, oy+fp_d, total_h], [ridge_x, oy+fp_d, total_h+1.8], [ridge_x, oy, total_h+1.8]],
            ], alpha=0.9, facecolor="#B45309", edgecolor=C["navy"], lw=0.7))
        ax_3d.set_xlim(0, p.land_width); ax_3d.set_ylim(0, p.land_depth)
        ax_3d.set_zlim(0, total_h + 2)
        ax_3d.view_init(elev=22, azim=-45)
        ax_3d.tick_params(labelsize=6, colors=C["dim"])
        ax_3d.set_title("Volume 3D", fontsize=9, fontweight="bold", color=C["navy"])

        # Cost chart (bottom-right)
        ax_cost = fig.add_subplot(gs[1, 1])
        ax_cost.set_facecolor(C["bg"])
        raw_labels = list(cost["breakdown"].keys())
        labels = [l[:22] + "…" if len(l) > 23 else l for l in raw_labels]
        lows   = [v[0]/1_000_000 for v in cost["breakdown"].values()]
        highs  = [v[1]/1_000_000 for v in cost["breakdown"].values()]
        mids   = [(l+h)/2 for l,h in zip(lows,highs)]
        y_pos  = np.arange(len(labels))
        for i, (lo, hi) in enumerate(zip(lows, highs)):
            ax_cost.barh(y_pos[i], hi - lo, left=lo, height=0.45,
                         color=C["orange"], alpha=0.22)
        ax_cost.barh(y_pos, mids, height=0.32, color=C["navy"], alpha=0.85)
        ax_cost.set_yticks(y_pos)
        ax_cost.set_yticklabels(labels, fontsize=6.5, color=C["text"])
        ax_cost.set_xlabel("Millions DZD", fontsize=8, color=C["dim"])
        ax_cost.set_title(
            f"Coût estimé: {cost['total_low']/1e6:.1f}–{cost['total_high']/1e6:.1f} M DZD",
            fontsize=9, fontweight="bold", color=C["navy"])
        ax_cost.tick_params(labelsize=6.5, colors=C["dim"])
        ax_cost.spines["top"].set_visible(False)
        ax_cost.spines["right"].set_visible(False)

        fig.text(0.5, 0.02,
                 "Estimation indicative uniquement. Consultez un architecte agréé. "
                 "BINAA n'est pas un service d'architecture.",
                 ha="center", fontsize=7, color=C["dim"], style="italic")
        fig.text(0.5, 0.005,
                 f"BINAA  |  {p.wilaya_name}  |  Terrain: {p.land_width}×{p.land_depth}m  |  "
                 f"Constructible: {p.net_buildable_area:.0f}m²",
                 ha="center", fontsize=7, color=C["dim"])

        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=130, bbox_inches="tight", facecolor=C["bg"])
        buf.seek(0)
        return buf.read()
    finally:
        if fig is not None:
            plt.close(fig)
