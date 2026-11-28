#!/usr/bin/env python3
"""
LEAP 71 Crystal-Glass Studio Renderer for ShapeKernel Lattices & Orthogrids (ZERO STL mesh lines!):
  1. ShapeKernel_TPMS_Sheet_vs_Skeletal.png — 2x5 translucent glass matrix
  2. ShapeKernel_Orthogrids.png — 3-panel Aerospace 90° Orthogrids in ultra-clear glass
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
    families = [
        ("Gyroid",   "Gyroid",                (0.04, 0.68, 0.84), (0.92, 0.44, 0.14)),
        ("SchwarzP", "Schwarz-P (Primitive)", (0.10, 0.56, 0.90), (0.88, 0.58, 0.12)),
        ("Diamond",  "Diamond (Schwarz-D)",   (0.05, 0.74, 0.52), (0.82, 0.24, 0.46)),
        ("SplitP",   "Split-P",               (0.24, 0.48, 0.92), (0.92, 0.34, 0.22)),
        ("Lidinoid", "Lidinoid",              (0.54, 0.36, 0.90), (0.78, 0.62, 0.14)),
    ]

    # 1. 2x5 TPMS Sheet-Based vs Skeletal-Based Matrix (LEAP 71 Translucent Glass)
    fig, axes = plt.subplots(2, 5, figsize=(21.0, 9.6), dpi=150)
    plt.subplots_adjust(left=0.015, right=0.985, top=0.87, bottom=0.02, wspace=0.04, hspace=0.18)
    add_leap71_studio_gradient(fig)
    fig.suptitle(
        "ShapeKernel v2.0 · Biblioteca TPMS em Vidro Translúcido (Estilo LEAP 71) — Sheet-Based (Topo) × Skeletal-Based (Base)",
        color="#111d2b", fontsize=14.6, fontweight="bold", y=0.965,
    )

    for col, (tag, label, c_sheet, c_skel) in enumerate(families):
        p_sh = os.path.join(OUT_DIR, f"TPMS_{tag}_Sheet.stl")
        p_sk = os.path.join(OUT_DIR, f"TPMS_{tag}_Skeletal.stl")
        n_sh, mb_sh = stl_stats(p_sh)
        n_sk, mb_sk = stl_stats(p_sk)
        render_glass_panel(
            axes[0, col],
            [make_part(p_sh, c_sheet, alpha_core=0.14, alpha_rim=0.76, tint_strength=1.02, specular_k=0.60, shininess=82)],
            width=640, height=640, azim_deg=-36, elev_deg=26,
            title=f"{label} — Sheet-Based",
            subtitle=f"Parede 1,45 mm · {n_sh:,} tris · {mb_sh:.2f} MB",
        )
        render_glass_panel(
            axes[1, col],
            [make_part(p_sk, c_skel, alpha_core=0.18, alpha_rim=0.80, tint_strength=1.08, specular_k=0.60, shininess=82)],
            width=640, height=640, azim_deg=-36, elev_deg=26,
            title=f"{label} — Skeletal-Based",
            subtitle=f"Rede sólida ~36% · {n_sk:,} tris · {mb_sk:.2f} MB",
        )

    plt.subplots_adjust(left=0.015, right=0.985, top=0.87, bottom=0.02, wspace=0.04, hspace=0.18)
    p_tpms = os.path.join(BASE_DIR, "ShapeKernel_TPMS_Sheet_vs_Skeletal.png")
    fig.savefig(p_tpms, dpi=150)
    plt.close(fig)
    print(f"Saved: {p_tpms}")

    # 2. 3-Panel Aerospace Orthogrids Showcase (LEAP 71 Translucent Glass)
    p_cyl = os.path.join(OUT_DIR, "Ortho_Cylindrical_90deg.stl")
    p_pln = os.path.join(OUT_DIR, "Ortho_Planar_Bulkhead.stl")
    n_cyl, mb_cyl = stl_stats(p_cyl)
    n_pln, mb_pln = stl_stats(p_pln)

    fig2, axes2 = plt.subplots(1, 3, figsize=(18.5, 6.8), dpi=150)
    plt.subplots_adjust(left=0.015, right=0.985, top=0.84, bottom=0.02, wspace=0.04)
    add_leap71_studio_gradient(fig2)
    fig2.suptitle(
        "ShapeKernel v2.0 · Estruturas Aeroespaciais Orthogrid 90° em Vidro Translúcido (Chanfro 45° DfAM)",
        color="#111d2b", fontsize=14.0, fontweight="bold", y=0.96,
    )
    render_glass_panel(
        axes2[0],
        [make_part(p_cyl, (0.04, 0.68, 0.84), alpha_core=0.12, alpha_rim=0.76, tint_strength=0.98, specular_k=0.62, shininess=84)],
        width=820, height=780, azim_deg=-36, elev_deg=22,
        title="1. Orthogrid Cilíndrico 90° (16 Longarinas × 6 Bays)",
        subtitle=f"Casca 1,4 mm + nervuras 2,8 mm · {n_cyl:,} tris ({mb_cyl:.2f} MB)",
    )
    render_glass_panel(
        axes2[1],
        [make_part(p_cyl, (0.10, 0.56, 0.90), alpha_core=0.16, alpha_rim=0.80, tint_strength=1.05, clip_axis=1, clip_val=0.0, clip_keep_greater=True)],
        width=820, height=780, azim_deg=-82, elev_deg=14,
        title="2. Corte Longitudinal X-Z (Chanfro 45° nos Anéis)",
        subtitle="100% autoportante L-PBF (+Z) + filetes internos nos bolsões",
    )
    render_glass_panel(
        axes2[2],
        [make_part(p_pln, (0.92, 0.44, 0.14), alpha_core=0.18, alpha_rim=0.80, tint_strength=1.08, specular_k=0.62, shininess=84)],
        width=820, height=780, azim_deg=-38, elev_deg=34,
        title="3. Orthogrid Planar 90° (Antepara / Deck 5×5 Bays)",
        subtitle=f"Placa 68×68 mm + moldura perimetral · {n_pln:,} tris ({mb_pln:.2f} MB)",
    )

    plt.subplots_adjust(left=0.015, right=0.985, top=0.84, bottom=0.02, wspace=0.04)
    p_ortho = os.path.join(BASE_DIR, "ShapeKernel_Orthogrids.png")
    fig2.savefig(p_ortho, dpi=150)
    plt.close(fig2)
    print(f"Saved: {p_ortho}")


if __name__ == "__main__":
    main()
