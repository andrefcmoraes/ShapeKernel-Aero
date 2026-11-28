#!/usr/bin/env python3
"""
2x6 (12-Vase) LEAP 71 Translucent Crystal-Glass Gallery PNG (ZERO STL mesh lines!):
  Top Row    (Cool Translucent Glass) : Orthogrid Hermetic, Gyroid, Schwarz-P, Diamond, Split-P, Lidinoid
  Bottom Row (Warm Translucent Glass) : Orthogrid OpenCage, Gyroid, Schwarz-P, Diamond, Split-P, Lidinoid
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
    columns = [
        (
            ("Vase_01_Orthogrid_Hermetic.stl", "Orthogrid 90° — Hermético",  "Casca + 16×8 nervuras 45°",  (0.04, 0.68, 0.84)),
            ("Vase_02_Orthogrid_OpenCage.stl", "Orthogrid 90° — Aberto",     "Gaiola 90° autoportante",    (0.92, 0.44, 0.14)),
        ),
        (
            ("Vase_03_Gyroid_Sheet.stl",       "Gyroid — Sheet-Based",       "Parede 1,85 mm · Célula 14", (0.04, 0.68, 0.84)),
            ("Vase_08_Gyroid_Skeletal.stl",    "Gyroid — Skeletal-Based",    "Rede sólida 40% · 14,5 mm",  (0.92, 0.44, 0.14)),
        ),
        (
            ("Vase_04_SchwarzP_Sheet.stl",     "Schwarz-P — Sheet-Based",    "Parede 1,85 mm · Célula 15", (0.10, 0.56, 0.90)),
            ("Vase_09_SchwarzP_Skeletal.stl",  "Schwarz-P — Skeletal-Based", "Rede sólida 42% · 15 mm",    (0.88, 0.58, 0.12)),
        ),
        (
            ("Vase_05_Diamond_Sheet.stl",      "Diamond (D) — Sheet-Based",  "Parede 1,80 mm · 15,5 mm",   (0.05, 0.74, 0.52)),
            ("Vase_10_Diamond_Skeletal.stl",   "Diamond (D) — Skeletal",     "Rede sólida 40% · 15,5 mm",  (0.82, 0.24, 0.46)),
        ),
        (
            ("Vase_06_SplitP_Sheet.stl",       "Split-P — Sheet-Based",      "Parede 1,75 mm · 17,5 mm",   (0.24, 0.48, 0.92)),
            ("Vase_11_SplitP_Skeletal.stl",    "Split-P — Skeletal-Based",   "Rede sólida 40% · 17 mm",    (0.92, 0.34, 0.22)),
        ),
        (
            ("Vase_07_Lidinoid_Sheet.stl",     "Lidinoid — Sheet-Based",     "Parede 1,75 mm · 18,5 mm",   (0.54, 0.36, 0.90)),
            ("Vase_12_Lidinoid_Skeletal.stl",  "Lidinoid — Skeletal-Based",  "Rede sólida 42% · 18 mm",    (0.78, 0.62, 0.14)),
        ),
    ]

    fig, axes = plt.subplots(2, 6, figsize=(24.0, 10.2), dpi=150)
    plt.subplots_adjust(left=0.012, right=0.988, top=0.875, bottom=0.018, wspace=0.03, hspace=0.19)
    add_leap71_studio_gradient(fig)

    fig.suptitle(
        "ShapeKernel v2.0 · Galeria em Vidro Translúcido (12 Vasos — Estilo LEAP 71) · Sheet-Based [Topo] × Skeletal-Based [Base]",
        color="#111d2b", fontsize=15.0, fontweight="bold", y=0.968,
    )

    for col, (top_spec, bot_spec) in enumerate(columns):
        for row, (fname, title, desc, color) in enumerate((top_spec, bot_spec)):
            fpath = os.path.join(OUT_DIR, fname)
            n_t, mb = stl_stats(fpath)
            a_core = 0.12 if (row == 0 and col == 0) else (0.15 if row == 0 else 0.18)
            print(f"Rendering [{row},{col}] {fname}: {n_t:,} tris ({mb:.2f} MB)")
            render_glass_panel(
                axes[row, col],
                [make_part(fpath, color, alpha_core=a_core, alpha_rim=0.78, tint_strength=1.04, specular_k=0.60, shininess=82)],
                width=580, height=640, azim_deg=-36.0, elev_deg=22.0,
                title=title, subtitle=f"{desc}\n{n_t:,} tris · {mb:.2f} MB",
            )

    plt.subplots_adjust(left=0.012, right=0.988, top=0.875, bottom=0.018, wspace=0.03, hspace=0.19)
    out_png = os.path.join(BASE_DIR, "ShapeKernel_Vase_Collection_2x6.png")
    fig.savefig(out_png, dpi=150)
    try:
        fig.savefig(os.path.join(BASE_DIR, "ShapeKernel_Vase_Collection_12x.png"), dpi=150)
    except OSError:
        pass
    plt.close(fig)
    print(f"Saved: {out_png}")


if __name__ == "__main__":
    main()
