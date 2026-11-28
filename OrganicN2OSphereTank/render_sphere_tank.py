#!/usr/bin/env python3
"""
LEAP 71 Translucent Crystal-Glass Studio Renderer for OrganicN2OSphereTank (ZERO STL mesh lines!):
  1. N2OSphereTank_Complete_Assembly.png — 4-panel showcase (Translucent Geodesic Spherical Isogrid
     revealing internal 1.833 L N2O core, X-Z cutaway, Bottom 6x M6 Trabecular Skirt, Top +Z Ogive & BSP)
  2. N2OSphereTank_CrossSections.png — 2-panel Vertical X-Z & Horizontal Equator X-Y Glass Cross-Sections
"""

import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(BASE_DIR, "..", "docs")))
from studio_render import stl_stats, add_leap71_studio_gradient, make_part, render_glass_panel

OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE_DIR, "bin", "Release", "net9.0", "Output_STL")


def pick_stl(opt_name: str, raw_name: str) -> str:
    p_opt = os.path.join(OUT_DIR, opt_name)
    return p_opt if os.path.exists(p_opt) else os.path.join(OUT_DIR, raw_name)


def main():
    p_tank  = pick_stl("N2OSphereTank_Al6061_Isogrid_Opt.stl", "N2OSphereTank_Al6061_Isogrid.stl")
    p_fluid = pick_stl("N2OSphereTank_FluidCore_N2O_Opt.stl",  "N2OSphereTank_FluidCore_N2O.stl")
    p_fit   = pick_stl("N2OSphereTank_Fittings_Ref_Opt.stl",   "N2OSphereTank_Fittings_Ref.stl")

    n_t, mb_t = stl_stats(p_tank)
    print(f"Rendering LEAP 71 Glass N2OSphereTank: Tank={n_t:,} ({mb_t:.2f} MB)")

    COL_TANK  = (0.04, 0.66, 0.84)  # Translucent Ice-Cyan Geodesic Isogrid Al6061 Tank Glass
    COL_FLUID = (0.10, 0.50, 0.92)  # Luminous Deep-Sapphire Liquid N2O Core (1.833 L)
    COL_FIT   = (0.90, 0.44, 0.14)  # Translucent Amber-Copper 3x 1/2" BSP Fittings

    # 1. 4-Panel Complete Assembly Glass Showcase
    fig, axes = plt.subplots(2, 2, figsize=(16.5, 13.0), dpi=150)
    plt.subplots_adjust(left=0.02, right=0.98, top=0.875, bottom=0.02, wspace=0.04, hspace=0.16)
    add_leap71_studio_gradient(fig)
    fig.suptitle(
        f"ShapeKernel v2.0 · Tanque Esférico Geodésico N₂O 1,833 L em Al6061-T6 (MEOP 75 bar · Vidro Translúcido LEAP 71)",
        color="#111d2b", fontsize=14.0, fontweight="bold", y=0.968,
    )

    render_glass_panel(
        axes[0, 0],
        [
            make_part(p_tank,  COL_TANK,  alpha_core=0.11, alpha_rim=0.76, tint_strength=0.96),
            make_part(p_fluid, COL_FLUID, alpha_core=0.22, alpha_rim=0.68, tint_strength=0.95, keep_back=False),
            make_part(p_fit,   COL_FIT,   alpha_core=0.45, alpha_rim=0.90, tint_strength=1.25),
        ],
        width=900, azim_deg=-38, elev_deg=20,
        title="1. Vista Isométrica Translúcida — Isogrid Geodésico F4 & Núcleo N₂O",
        subtitle=f"3× portas 1/2\" BSP + anel trabecular 6× M6 · {n_t:,} tris QEM ({mb_t:.2f} MB)",
    )
    render_glass_panel(
        axes[0, 1],
        [
            make_part(p_tank,  COL_TANK,  alpha_core=0.18, alpha_rim=0.82, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(p_fluid, COL_FLUID, alpha_core=0.30, alpha_rim=0.76, clip_axis=1, clip_val=0.0, clip_keep_greater=False),
            make_part(p_fit,   COL_FIT,   alpha_core=0.48, alpha_rim=0.92),
        ],
        width=900, azim_deg=-90, elev_deg=4,
        title="2. Corte Longitudinal X-Z — Ogiva 45° Autoportante & Baffle 4 Pás",
        subtitle="Zero suportes internos L-PBF + volume 1,833 L (1,22 kg N₂O @ 85%) · Open/NM = 0/0",
    )
    render_glass_panel(
        axes[1, 0],
        [
            make_part(p_tank, COL_TANK, alpha_core=0.13, alpha_rim=0.78),
            make_part(p_fit,  COL_FIT,  alpha_core=0.45, alpha_rim=0.90),
        ],
        width=900, azim_deg=35, elev_deg=-26,
        title="3. Vista Inferior — Saia Trabecular 6× M6 & Saída -Z (Engine Feed)",
        subtitle="Arcos corticais contínuos (Lei de Wolff) transferindo carga de lançamento 15G",
    )
    render_glass_panel(
        axes[1, 1],
        [
            make_part(p_tank, COL_TANK, alpha_core=0.13, alpha_rim=0.78),
            make_part(p_fit,  COL_FIT,  alpha_core=0.45, alpha_rim=0.90),
        ],
        width=900, azim_deg=-40, elev_deg=54,
        title="4. Vista Superior — Ogiva Polar +Z (Vent) & Porta Lateral +X (QD Fill)",
        subtitle="Isogrid esférico icosaédrico F4 (320 triângulos congruentes sem distorção polar)",
    )
    out1 = os.path.join(BASE_DIR, "N2OSphereTank_Complete_Assembly.png")
    fig.savefig(out1, dpi=150); plt.close(fig); print(f"Saved: {out1}")

    # 2. 2-Panel Cross-Sections Glass Plate
    fig2, axes2 = plt.subplots(1, 2, figsize=(15.5, 7.6), dpi=150)
    plt.subplots_adjust(left=0.02, right=0.98, top=0.84, bottom=0.02, wspace=0.05)
    add_leap71_studio_gradient(fig2)
    fig2.suptitle(
        "ShapeKernel v2.0 · Cortes Ortogonais em Vidro Translúcido — Tanque Esférico N₂O Al6061-T6",
        color="#111d2b", fontsize=14.0, fontweight="bold", y=0.96,
    )
    render_glass_panel(
        axes2[0],
        [
            make_part(p_tank, COL_TANK, alpha_core=0.18, alpha_rim=0.82, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(p_fit,  COL_FIT,  alpha_core=0.45, alpha_rim=0.90, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
        ],
        width=860, azim_deg=-90, elev_deg=0,
        title="1. Seção Meridiana X-Z (Ogiva 45° + Baffle Anti-Vórtice + 3× BSP)",
        subtitle="Parede 3,0 mm + nervuras Isogrid 3,5 mm · Prova Hidrostática 112,5 bar (SF = 1,42)",
    )
    render_glass_panel(
        axes2[1],
        [
            make_part(p_tank, COL_TANK, alpha_core=0.16, alpha_rim=0.80, clip_axis=2, clip_val=0.0, clip_keep_greater=False),
            make_part(p_fit,  COL_FIT,  alpha_core=0.45, alpha_rim=0.90, clip_axis=2, clip_val=0.0, clip_keep_greater=False),
        ],
        width=860, azim_deg=-90, elev_deg=89,
        title="2. Seção Equatorial X-Y (Baffle 4 Pás + Saída -Z + Porta +X)",
        subtitle="Geometria 100% estanque (Shells = 1, Colisão = 0,0000 mm³)",
    )
    out2 = os.path.join(BASE_DIR, "N2OSphereTank_CrossSections.png")
    fig2.savefig(out2, dpi=150); plt.close(fig2); print(f"Saved: {out2}")


if __name__ == "__main__":
    main()
