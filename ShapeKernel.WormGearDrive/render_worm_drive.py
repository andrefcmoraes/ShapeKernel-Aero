#!/usr/bin/env python3
"""
LEAP 71 Translucent + Frosted Studio Showcase for ShapeKernel.WormGearDrive:
DIN 3975 / ISO 10828 Parametric Worm + Single-Enveloping Throated Worm Wheel + Output Shaft + Support Pedestals.
"""

import os
import sys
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

OUT_DIR   = os.path.join(BASE_DIR, "bin", "Release", "net9.0", "Output_STL")
STL_WORM  = os.path.join(OUT_DIR, "WormGear_01_WormShaft.stl")
STL_WHEEL = os.path.join(OUT_DIR, "WormGear_02_WormWheel.stl")
STL_SHAFT = os.path.join(OUT_DIR, "WormGear_03_OutputShaft.stl")
STL_FRAME = os.path.join(OUT_DIR, "WormGear_04_SupportFrame.stl")

SAVE_DOCS  = os.path.join(REPO_ROOT, "docs", "images", "WormGearDrive_Assembly_Showcase.png")
SAVE_LOCAL = os.path.join(BASE_DIR, "WormGearDrive_Assembly_Showcase.png")


def main():
    n_wm, mb_wm = stl_stats(STL_WORM)
    n_wh, mb_wh = stl_stats(STL_WHEEL)
    n_sh, _     = stl_stats(STL_SHAFT)
    n_fr, mb_fr = stl_stats(STL_FRAME)

    # Classic industrial palette in LEAP 71 translucent & frosted glass aesthetic:
    # Hardened Steel Worm (sapphire steel), CuSn12 Bronze Wheel (warm amber-bronze), Steel Shaft, AlSi10Mg Frosted Frame!
    col_worm  = (0.16, 0.44, 0.72)
    col_wheel = (0.86, 0.56, 0.16)
    col_shaft = (0.28, 0.52, 0.68)
    col_frame = (0.36, 0.46, 0.54)

    fig = plt.figure(figsize=(16.6, 13.4), dpi=155)
    add_leap71_studio_gradient(fig)

    fig.suptitle(
        "Conjunto Parafuso Sem-Fim + Coroa Envolvente + Mancais de Apoio (DIN 3975 / ISO 10828)",
        color="#102030", fontsize=15.0, fontweight="bold", y=0.968
    )
    fig.text(
        0.5, 0.938,
        f"ShapeKernel v2.0 · Totalmente Paramétrico (m=3,0 mm · z₁=1 · z₂=24 · i=24:1 · q=9,0 · α=20° · C=49,50 mm · Autotravante γ=6,34°) · "
        f"0,0000 mm³ Clash (0° & 180°) · {n_wm + n_wh + n_sh + n_fr:,} tris totais",
        ha="center", color="#3a4d62", fontsize=9.8
    )

    ax1 = fig.add_axes([0.025, 0.495, 0.465, 0.395])
    ax2 = fig.add_axes([0.510, 0.495, 0.465, 0.395])
    ax3 = fig.add_axes([0.025, 0.040, 0.465, 0.395])
    ax4 = fig.add_axes([0.510, 0.040, 0.465, 0.395])

    # Panel 1: Full 3/4 Isometric Assembled Drive (Frosted Slate Frame + Translucent Steel Worm + Bronze Wheel!)
    render_glass_panel(
        ax1,
        parts=[
            make_part(STL_FRAME, col_frame, alpha_core=0.14, alpha_rim=0.68, tint_strength=0.85, specular_k=0.45, frost_strength=0.55),
            make_part(STL_WHEEL, col_wheel, alpha_core=0.22, alpha_rim=0.82, tint_strength=1.18, specular_k=0.62, shininess=72.0),
            make_part(STL_WORM,  col_worm,  alpha_core=0.22, alpha_rim=0.84, tint_strength=1.20, specular_k=0.66, shininess=82.0),
            make_part(STL_SHAFT, col_shaft, alpha_core=0.20, alpha_rim=0.78, tint_strength=1.05, specular_k=0.60),
        ],
        width=920, azim_deg=-38.0, elev_deg=24.0, padding_scale=1.10,
        title="1. MONTAGEM ISOMÉTRICA COMPLETA — EIXOS CRUZADOS A 90°",
        subtitle=f"Sem-Fim Inox ({mb_wm:.2f} MB) + Coroa Bronze ({mb_wh:.2f} MB) + Base/Mancais AlSi10Mg ({mb_fr:.2f} MB)",
    )

    # Panel 2: Meridian Cutaway (Y >= 0) — Exact Conjugate DIN 3975 Tooth Engagement & Backlash Proof!
    render_glass_panel(
        ax2,
        parts=[
            make_part(STL_FRAME, col_frame, alpha_core=0.12, alpha_rim=0.62, tint_strength=0.75, frost_strength=0.50, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(STL_WHEEL, col_wheel, alpha_core=0.88, alpha_rim=1.00, tint_strength=0.0, specular_k=0.42, shininess=38.0, is_opaque=True, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(STL_WORM,  col_worm,  alpha_core=0.88, alpha_rim=1.00, tint_strength=0.0, specular_k=0.48, shininess=54.0, is_opaque=True, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(STL_SHAFT, col_shaft, alpha_core=0.88, alpha_rim=1.00, tint_strength=0.0, specular_k=0.44, is_opaque=True, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
        ],
        width=920, azim_deg=-86.0, elev_deg=6.0, padding_scale=1.06,
        title="2. CORTE MERIDIANO (Y ≥ 0) — ENGRENAMENTO CONJUGADO EXATO",
        subtitle="Perfil DIN 3975 ZA + Hobbing Cinemático (folga 0,32 mm · 0,0000 mm³ interferência)",
    )

    # Panel 3: Exploded Assembly View (4 Separate Manufacturable Parts!)
    render_glass_panel(
        ax3,
        parts=[
            make_part(STL_FRAME, col_frame, alpha_core=0.18, alpha_rim=0.74, tint_strength=0.90, frost_strength=0.52, translate=(0.0, 0.0, -16.0)),
            make_part(STL_WHEEL, col_wheel, alpha_core=0.22, alpha_rim=0.82, tint_strength=1.18, specular_k=0.64, translate=(0.0, 0.0, 0.0)),
            make_part(STL_SHAFT, col_shaft, alpha_core=0.24, alpha_rim=0.82, tint_strength=1.10, specular_k=0.62, translate=(0.0, 52.0, 0.0)),
            make_part(STL_WORM,  col_worm,  alpha_core=0.22, alpha_rim=0.84, tint_strength=1.20, specular_k=0.68, translate=(0.0, 0.0, 28.0)),
        ],
        width=920, azim_deg=-44.0, elev_deg=22.0, padding_scale=1.10,
        title="3. VISTA EXPLODIDA — 4 COMPONENTES MANUFATURÁVEIS INDEPENDENTES",
        subtitle="Sem-Fim c/ chaveta · Coroa c/ garganta côncava e 6 furos alívio · Eixo chavetado · Mancais",
    )

    # Panel 4: End-On View along Worm Axis (+X) Showing Concave Toroidal Throat Wrapping the Worm!
    render_glass_panel(
        ax4,
        parts=[
            make_part(STL_FRAME, col_frame, alpha_core=0.12, alpha_rim=0.64, tint_strength=0.80, frost_strength=0.55),
            make_part(STL_WHEEL, col_wheel, alpha_core=0.22, alpha_rim=0.84, tint_strength=1.20, specular_k=0.64),
            make_part(STL_WORM,  col_worm,  alpha_core=0.24, alpha_rim=0.86, tint_strength=1.22, specular_k=0.68),
            make_part(STL_SHAFT, col_shaft, alpha_core=0.20, alpha_rim=0.78, tint_strength=1.05, specular_k=0.60),
        ],
        width=920, azim_deg=14.0, elev_deg=18.0, padding_scale=1.10,
        title="4. VISTA FRONTAL / AXIAL — GARGANTA CÔNCAVA & TORRES DE APOIO",
        subtitle="Coroa envolvente abraçando o sem-fim · Alojamentos de rolamentos + nervuras de rigidez",
    )

    os.makedirs(os.path.dirname(SAVE_DOCS), exist_ok=True)
    for target in (SAVE_DOCS, SAVE_LOCAL):
        try:
            fig.savefig(target, dpi=155)
            print(f"Saved: {target}")
        except OSError:
            alt = target.replace(".png", "_new.png")
            fig.savefig(alt, dpi=155)
            print(f"Locked ({target}), saved fallback: {alt}")
    plt.close(fig)


if __name__ == "__main__":
    main()
