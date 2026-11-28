#!/usr/bin/env python3
"""
4-Panel LEAP 71 Translucent Crystal-Glass Showcase for ShapeKernel.MicroJetEdf (E88 Motor).
Rendered via native C# AeroGlassRenderer (2x2 SSAA, Phong Smooth Normals, 14-Layer K-Buffer,
ZERO STL mesh lines, clean LEAP 71 silver-pearl studio cyclorama gradient)!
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


def main():
    p_duct  = os.path.join(OUT_DIR, "MicroEDF_Duct_Isogrid.stl")
    p_rotor = os.path.join(OUT_DIR, "MicroEDF_Rotor_7Blade.stl")
    p_motor = os.path.join(OUT_DIR, "MicroEDF_Motor_E88_Ref.stl")

    n_d, mb_d = stl_stats(p_duct)
    n_r, mb_r = stl_stats(p_rotor)
    print(f"Rendering LEAP 71 Glass MicroEDF: Duct={n_d:,} ({mb_d:.2f} MB), Rotor={n_r:,} ({mb_r:.2f} MB)")

    # Crystal-clear LEAP 71 tinted glass palette
    COL_DUCT  = (0.04, 0.68, 0.84)  # Ultra-clear Ice-Cyan Glass Duct
    COL_ROTOR = (0.92, 0.44, 0.14)  # Luminous Translucent Amber-Copper Rotor
    COL_MOTOR = (0.42, 0.36, 0.86)  # Translucent Sapphire-Indigo E88 Motor

    fig, axes = plt.subplots(2, 2, figsize=(17.0, 12.6), dpi=150)
    plt.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.02, wspace=0.04, hspace=0.16)
    add_leap71_studio_gradient(fig)

    fig.suptitle(
        "ShapeKernel v2.0 · Micro Jet EDF Ø 30 mm (E88-8520) — Pás BEM NACA a=0,8 (Guo & Zhou, MDPI 2022) + Isogrid 60°",
        color="#111d2b", fontsize=14.0, fontweight="bold", y=0.968,
    )

    render_glass_panel(
        axes[0, 0],
        [
            make_part(p_duct,  COL_DUCT,  alpha_core=0.10, alpha_rim=0.72, tint_strength=0.95, specular_k=0.62, shininess=84),
            make_part(p_rotor, COL_ROTOR, alpha_core=0.34, alpha_rim=0.88, tint_strength=1.20, specular_k=0.58, shininess=76),
            make_part(p_motor, COL_MOTOR, alpha_core=0.52, alpha_rim=0.90, tint_strength=1.25, specular_k=0.45, shininess=60, keep_back=False),
        ],
        width=960, height=740, azim_deg=-148.0, elev_deg=16.0, horizontal_z=True,
        title="1. Vista Frontal 3/4 — Vidro Translúcido Estilo LEAP 71 (Zero Linhas de Malha)",
        subtitle="Duto Isogrid 60° cristalino revela rotor BEM, 5 estatores e motor E88 internos · Folga 0,40 mm",
    )
    render_glass_panel(
        axes[0, 1],
        [
            make_part(p_rotor, COL_ROTOR, alpha_core=0.22, alpha_rim=0.84, tint_strength=1.08, specular_k=0.64, shininess=86),
        ],
        width=960, height=740, azim_deg=-148.0, elev_deg=24.0, horizontal_z=True,
        title="2. Detalhe Amplificado do Rotor Translúcido (7 Pás NACA a=0,8)",
        subtitle="Sombreamento Phong liso · Afilamento linear 13,5%→8% + furo interno do eixo Ø 1,0 mm visível",
    )
    render_glass_panel(
        axes[1, 0],
        [
            make_part(p_duct,  COL_DUCT,  alpha_core=0.16, alpha_rim=0.78, tint_strength=1.02, clip_axis=0, clip_val=0.0, clip_keep_greater=True),
            make_part(p_rotor, COL_ROTOR, alpha_core=0.36, alpha_rim=0.88, tint_strength=1.20),
            make_part(p_motor, COL_MOTOR, alpha_core=0.58, alpha_rim=0.92, tint_strength=1.30, keep_back=False),
        ],
        width=960, height=740, azim_deg=-90.0, elev_deg=4.0, horizontal_z=True,
        title="3. Corte Longitudinal — Motor E88 (Ø 8,5×20 mm) & 5 Estatores NACA a=0,8",
        subtitle="Eixo Ø 1,0 mm no spinner + estatores deswirl loftados + túnel traseiro de fiação",
    )
    render_glass_panel(
        axes[1, 1],
        [
            make_part(p_rotor, COL_ROTOR, alpha_core=0.26, alpha_rim=0.86, tint_strength=1.12, translate=(0, 0, -28.0)),
            make_part(p_motor, COL_MOTOR, alpha_core=0.54, alpha_rim=0.90, tint_strength=1.25, translate=(0, 0, -14.0), keep_back=False),
            make_part(p_duct,  COL_DUCT,  alpha_core=0.11, alpha_rim=0.74, tint_strength=0.98),
        ],
        width=960, height=740, azim_deg=-128.0, elev_deg=18.0, horizontal_z=True,
        title="4. Montagem Explodida Axial — Colisão DFA = 0,0000 mm³",
        subtitle=f"Rotor BEM ({mb_r:.2f} MB) → Motor E88-8520 → Duto Isogrid 60° ({mb_d:.2f} MB)",
    )

    plt.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.02, wspace=0.04, hspace=0.16)
    out_png = os.path.join(BASE_DIR, "MicroJetEdf_E88_Showcase.png")
    fig.savefig(out_png, dpi=150)
    plt.close(fig)
    print(f"Saved: {out_png}")


if __name__ == "__main__":
    main()
