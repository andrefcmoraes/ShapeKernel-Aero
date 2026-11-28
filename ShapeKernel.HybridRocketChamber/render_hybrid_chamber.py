#!/usr/bin/env python3
"""
LEAP 71 Translucent Optical-Glass Studio Showcase for ShapeKernel.HybridRocketChamber:
Non-Regenerative SS 316L Heat-Sink Hybrid Rocket Thrust Chamber (8 g/s N2O + Paraffin)
Zero STL mesh lines via native C# AeroGlassRenderer (2x2 SSAA, 42° Crease Split, 14-Layer K-Buffer).
"""

import os
import sys
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(BASE_DIR, ".."))
sys.path.insert(0, os.path.join(REPO_ROOT, "docs"))

from studio_render import (
    add_leap71_studio_gradient,
    make_part,
    render_glass_panel,
    stl_stats,
)

OUT_DIR = os.path.join(BASE_DIR, "bin", "Release", "net9.0", "Output_STL")
STL_CHAMBER = os.path.join(OUT_DIR, "HybridN2OParaffin_Chamber_SS316L.stl")
STL_HOTGAS  = os.path.join(OUT_DIR, "HybridN2OParaffin_HotGasCore.stl")
STL_GRAIN   = os.path.join(OUT_DIR, "HybridN2OParaffin_ParaffinGrain.stl")
CSV_MERID   = os.path.join(OUT_DIR, "HybridN2OParaffin_Meridian.csv")

SAVE_LOCAL = os.path.join(BASE_DIR, "HybridN2OParaffin_Chamber_SS316L.png")
SAVE_DOCS  = os.path.join(REPO_ROOT, "docs", "images", "HybridN2OParaffin_Chamber_SS316L.png")


def load_meridian_csv(path):
    x, r_hot, r_out, wall, q_rel = [], [], [], [], []
    with open(path, "r", encoding="utf-8-sig") as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            x.append(float(row["x_mm"]))
            r_hot.append(float(row["r_hot_mm"]))
            r_out.append(float(row["r_outer_skin_mm"]))
            wall.append(float(row["wall_thick_mm"]))
            q_rel.append(float(row["bartz_rel_q"]))
    return np.array(x), np.array(r_hot), np.array(r_out), np.array(wall), np.array(q_rel)


def plot_thermal_meridian(ax):
    x, r_hot, r_out, wall, q_rel = load_meridian_csv(CSV_MERID)
    i_throat = int(np.argmin(r_hot))
    x_throat = float(x[i_throat])
    x_exit = float(x[-1])
    t_throat = float(wall[i_throat])
    t_exit = float(wall[-1])

    ax.set_facecolor((1.0, 1.0, 1.0, 0.52))
    # Upper & lower chamber wall cross-section (to scale in mm on left axis!)
    ax.fill_between(x, r_hot, r_out, color="#26547c", alpha=0.38, label="Parede SS 316L (Variável)")
    ax.fill_between(x, -r_out, -r_hot, color="#26547c", alpha=0.22)
    ax.plot(x, r_hot, color="#d62828", lw=1.9, label="Contorno Interno (Draco Rao + Conv. C¹)")
    ax.plot(x, -r_hot, color="#d62828", lw=1.2, alpha=0.65)
    ax.plot(x, r_out, color="#1d3557", lw=1.6)
    ax.plot(x, -r_out, color="#1d3557", lw=1.1, alpha=0.65)

    # Paraffin grain schematic inside barrel (x = 8..44 mm, r = 3.5..10.0 mm)
    ax.fill_between([8, 44], [3.5, 3.5], [10.0, 10.0], color="#f4a261", alpha=0.32, edgecolor="#d97706", lw=1.0, label="Grão Parafina (Ø7→20 mm)")
    ax.fill_between([8, 44], [-10.0, -10.0], [-3.5, -3.5], color="#f4a261", alpha=0.20, edgecolor="#d97706", lw=0.8)

    # Full-length low-profile SLM conformal isogrid radial envelope annotation (all the way to nozzle exit lip!)
    mask_iso = (x >= 16.6) & (x <= x_exit)
    r_scale_arr = np.clip(r_out[mask_iso] / max(4.0, r_out[0]), 0.36, 1.05)
    rib_h_arr = np.maximum(0.65, 1.10 * (0.34 + 0.66 * r_scale_arr))
    ax.plot(x[mask_iso], r_out[mask_iso] + rib_h_arr, color="#0ea5e9", lw=1.5, ls="--", label="Isogrid 60° SLM (1,10→0,65 mm)")

    ax.axhline(0.0, color="#64748b", lw=0.8, ls=":")
    ax.axvline(x_throat, color="#dc2626", lw=0.9, ls="--", alpha=0.55)
    ax.text(x_throat - 1.0, 15.6, "Garganta\nØ 3,50 mm", color="#b91c1c", fontsize=7.9, fontweight="bold", ha="right", va="top")

    ax.set_xlim(-2, x_exit + 3.5)
    ax.set_ylim(-16.5, 17.8)
    ax.set_xlabel(f"Posição Axial X [mm]  (0 = Face da Flange → {x_exit:.1f} = Saída Draco Rao)", color="#1e293b", fontsize=8.8, fontweight="bold")
    ax.set_ylabel("Raio Meridiano [mm]", color="#1e293b", fontsize=9.0, fontweight="bold")
    ax.tick_params(colors="#334155", labelsize=8.3)
    ax.grid(True, color="#94a3b8", alpha=0.25, lw=0.6)

    # Secondary axis: Variable Wall Thickness [mm] & Relative Bartz Heat Flux
    ax2 = ax.twinx()
    ax2.plot(x, wall, color="#0f766e", lw=2.2, label="Espessura Parede t(x) [mm]")
    ax2.plot(x, q_rel * 3.0, color="#ea580c", lw=1.6, ls="-.", label="Fluxo Térmico Bartz q''/q''_t (×3)")
    ax2.set_ylim(-4.0, 4.3)
    ax2.set_yticks([0.0, 1.0, 2.0, 3.0, 4.0])
    ax2.set_ylabel("Espessura t(x) [mm]  /  3·(q''/q''_t)", color="#0f766e", fontsize=8.8, fontweight="bold")
    ax2.tick_params(axis="y", colors="#0f766e", labelsize=8.3)

    t_barrel = float(wall[int(len(wall) * 0.25)])
    # Annotate key thicknesses (auto-anchored from CSV, zero overlap!)
    ax2.annotate(f"t = {t_throat:.2f} mm\n(Pico Bartz)", xy=(x_throat - 0.5, t_throat), xytext=(x_throat - 31.0, 3.20),
                 fontsize=7.9, fontweight="bold", color="#0f766e",
                 arrowprops=dict(arrowstyle="->", color="#0f766e", lw=1.1))
    ax2.annotate(f"t = {t_barrel:.2f} mm\n(Barril SLM)", xy=(24.0, t_barrel), xytext=(9.0, 2.05),
                 fontsize=7.8, fontweight="bold", color="#0f766e",
                 arrowprops=dict(arrowstyle="->", color="#0f766e", lw=1.0))
    ax2.annotate(f"t = {t_exit:.2f} mm\n(Saída)", xy=(x_exit - 0.3, t_exit), xytext=(x_exit - 4.5, 2.15),
                 fontsize=7.7, fontweight="bold", color="#0f766e", ha="center",
                 arrowprops=dict(arrowstyle="->", color="#0f766e", lw=1.0))

    # Combined legend
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="lower left", fontsize=7.3, frameon=True,
              facecolor=(1, 1, 1, 0.84), edgecolor="#cbd5e1", ncol=2)

    for spine in ["top", "right", "bottom", "left"]:
        ax.spines[spine].set_color("#94a3b8")
    ax2.spines["top"].set_visible(False)

    ax.set_title(
        "4. PERFIL MERIDIANO DRACO SLM & ESPESSURA TÉRMICA VARIÁVEL\n"
        f"Barril {t_barrel:.2f} mm → Pós-Comb. 1,45 mm → Garganta {t_throat:.2f} mm → Saída Rao {t_exit:.2f} mm",
        color="#152232", fontsize=10.1, fontweight="bold", pad=8, linespacing=1.30
    )


def main():
    n_ch, mb_ch = stl_stats(STL_CHAMBER)
    n_gas, _    = stl_stats(STL_HOTGAS)
    _, r_hot_c, _, wall_c, _ = load_meridian_csv(CSV_MERID)
    t_throat_mm = float(wall_c[int(np.argmin(r_hot_c))])

    # Signature LEAP 71 translucent architectural steel-sapphire glass + vivid cyan flow + amber paraffin
    ss316_glass  = (0.20, 0.44, 0.66)
    ss316_cut    = (0.18, 0.42, 0.64)
    gas_glass    = (0.04, 0.78, 0.90)
    grain_amber  = (0.94, 0.58, 0.14)

    fig = plt.figure(figsize=(16.4, 13.6), dpi=155)
    add_leap71_studio_gradient(fig)

    fig.suptitle(
        "Câmara Híbrida Não-Regenerativa Compacta Estilo Draco (N₂O 8 g/s + Parafina) — Inox 316L",
        color="#0f1e30", fontsize=14.6, fontweight="bold", y=0.968
    )
    fig.text(
        0.5, 0.938,
        f"ShapeKernel v2.0 · Pc = 14,2 bar · F ≈ 19,0 N · Convergente Compacto C¹ (42°, L=15 mm) + Bell Rao Draco (80%, L=8,2 mm, ε=5,79) · "
        f"{n_ch:,} tris ({mb_ch:.2f} MB STL)",
        ha="center", color="#3a4d62", fontsize=9.6
    )

    ax1 = fig.add_axes([0.025, 0.495, 0.460, 0.395])
    ax2 = fig.add_axes([0.515, 0.495, 0.460, 0.395])
    ax3 = fig.add_axes([0.025, 0.040, 0.460, 0.395])
    ax4 = fig.add_axes([0.540, 0.075, 0.405, 0.335])

    # Panel 1: 3/4 Isometric Translucent SS 316L Full Chamber (standing vertically: flange at bottom, Rao nozzle on top!)
    render_glass_panel(
        ax1,
        parts=[
            make_part(STL_CHAMBER, ss316_glass, alpha_core=0.14, alpha_rim=0.78, tint_strength=1.18, specular_k=0.64, shininess=82.0),
        ],
        width=920, azim_deg=-34.0, elev_deg=18.0, swap_xz=True, padding_scale=1.12,
        title="1. VISTA ISOMÉTRICA TRANSLÚCIDA — INOX 316L",
        subtitle="Isogrid 60° Conforme Integral (Flange → Saída Rao) · Draco C¹",
    )

    # Panel 2: Axial Meridian Half-Cutaway showing Variable Wall Thickness + Hot Gas Core + Paraffin Grain!
    render_glass_panel(
        ax2,
        parts=[
            make_part(STL_CHAMBER, ss316_cut,   alpha_core=0.18, alpha_rim=0.80, tint_strength=1.22, specular_k=0.62, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(STL_GRAIN,   grain_amber, alpha_core=0.16, alpha_rim=0.68, tint_strength=1.15, specular_k=0.45, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(STL_HOTGAS,  gas_glass,   alpha_core=0.11, alpha_rim=0.58, tint_strength=1.08, specular_k=0.55, clip_axis=1, clip_val=0.0, clip_keep_greater=False),
        ],
        width=920, azim_deg=-78.0, elev_deg=12.0, swap_xz=True, padding_scale=1.12,
        title="2. CORTE MERIDIANO — PAREDE VARIÁVEL + PARAFINA",
        subtitle=f"Garganta {t_throat_mm:.2f} mm (Heat-Sink) · Núcleo fluido ({n_gas:,} tris)",
    )

    # Panel 3: Underside / Flange Isometric showing 6-Bolt Optimized Scalloped Flange + 3-Gen Fractal Tree + O-Ring!
    render_glass_panel(
        ax3,
        parts=[
            make_part(STL_CHAMBER, (0.16, 0.48, 0.56), alpha_core=0.14, alpha_rim=0.78, tint_strength=1.18, specular_k=0.65, shininess=84.0),
        ],
        width=920, azim_deg=28.0, elev_deg=-42.0, swap_xz=True, padding_scale=1.14,
        title="3. FLANGE OTIMIZADA 6× M4 + FRACTAL + O-RING",
        subtitle="BCD Ø 35,6 mm · Espessura 4,0 mm · Canal AS568-020",
    )

    # Panel 4: Quantitative 2D Meridian & Bartz Thermal Wall Chart
    plot_thermal_meridian(ax4)

    os.makedirs(os.path.dirname(SAVE_DOCS), exist_ok=True)
    for target in (SAVE_DOCS, SAVE_LOCAL):
        try:
            fig.savefig(target, dpi=155)
            print(f"Saved: {target}")
        except OSError:
            alt = target.replace(".png", "_SLM.png")
            fig.savefig(alt, dpi=155)
            print(f"Locked ({target}), saved fallback: {alt}")
    plt.close(fig)


if __name__ == "__main__":
    main()
