#!/usr/bin/env python3
"""
2x6 (12-Vase) High-Resolution Dark-Aerospace Gallery PNG matching the EXACT palette & 2-row
visual grammar of ShapeKernel_TPMS_Sheet_vs_Skeletal.png:
  Top Row    (Cool Sheet-Based Palette)    : Orthogrid Hermetic, Gyroid, Schwarz-P, Diamond, Split-P, Lidinoid
  Bottom Row (Warm Skeletal-Based Palette) : Orthogrid OpenCage, Gyroid, Schwarz-P, Diamond, Split-P, Lidinoid
"""

import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
from render_lattices import load_stl, render_mesh

OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE_DIR, "bin", "Release", "net9.0", "Output_STL")


def main():
    # Exact 2-row paired palette from ShapeKernel_TPMS_Sheet_vs_Skeletal.png
    columns = [
        (
            ("Vase_01_Orthogrid_Hermetic.stl", "Orthogrid 90° — Hermético",  "Casca + 16×8 nervuras 45°",  (0.32, 0.84, 0.88)),
            ("Vase_02_Orthogrid_OpenCage.stl", "Orthogrid 90° — Aberto",     "Gaiola 90° autoportante",    (0.86, 0.62, 0.44)),
        ),
        (
            ("Vase_03_Gyroid_Sheet.stl",       "Gyroid — Sheet-Based",       "Parede 1,85 mm · Célula 14", (0.32, 0.84, 0.88)),
            ("Vase_08_Gyroid_Skeletal.stl",    "Gyroid — Skeletal-Based",    "Rede sólida 40% · 14,5 mm",  (0.86, 0.62, 0.44)),
        ),
        (
            ("Vase_04_SchwarzP_Sheet.stl",     "Schwarz-P — Sheet-Based",    "Parede 1,85 mm · Célula 15", (0.42, 0.78, 0.94)),
            ("Vase_09_SchwarzP_Skeletal.stl",  "Schwarz-P — Skeletal-Based", "Rede sólida 42% · 15 mm",    (0.88, 0.72, 0.48)),
        ),
        (
            ("Vase_05_Diamond_Sheet.stl",      "Diamond (D) — Sheet-Based",  "Parede 1,80 mm · 15,5 mm",   (0.38, 0.86, 0.68)),
            ("Vase_10_Diamond_Skeletal.stl",   "Diamond (D) — Skeletal",     "Rede sólida 40% · 15,5 mm",  (0.82, 0.58, 0.64)),
        ),
        (
            ("Vase_06_SplitP_Sheet.stl",       "Split-P — Sheet-Based",      "Parede 1,75 mm · 17,5 mm",   (0.58, 0.76, 0.96)),
            ("Vase_11_SplitP_Skeletal.stl",    "Split-P — Skeletal-Based",   "Rede sólida 40% · 17 mm",    (0.90, 0.66, 0.54)),
        ),
        (
            ("Vase_07_Lidinoid_Sheet.stl",     "Lidinoid — Sheet-Based",     "Parede 1,75 mm · 18,5 mm",   (0.76, 0.68, 0.94)),
            ("Vase_12_Lidinoid_Skeletal.stl",  "Lidinoid — Skeletal-Based",  "Rede sólida 42% · 18 mm",    (0.84, 0.76, 0.54)),
        ),
    ]

    fig, axes = plt.subplots(2, 6, figsize=(24.0, 10.2), dpi=150, facecolor="#0b132b")
    for ax in axes.flat:
        ax.set_facecolor("#0b132b")

    fig.suptitle(
        "ShapeKernel v2.0 · Galeria de 12 Vasos — Orthogrids 90° & Biblioteca TPMS (Sheet-Based [Topo] × Skeletal-Based [Base])",
        color="#ffffff", fontsize=15.2, fontweight="bold", y=0.968,
    )

    for col, (top_spec, bot_spec) in enumerate(columns):
        for row, (fname, title, desc, color) in enumerate((top_spec, bot_spec)):
            tris, mb = load_stl(os.path.join(OUT_DIR, fname))
            print(f"Rendering [{row},{col}] {fname}: {len(tris):,} tris ({mb:.2f} MB)")
            render_mesh(axes[row, col], tris, color, azim=-36.0, elev=22.0,
                        title=title, subtitle=f"{desc}\n{len(tris):,} tris · {mb:.2f} MB")

    plt.subplots_adjust(left=0.012, right=0.988, top=0.875, bottom=0.018, wspace=0.03, hspace=0.19)
    out_png = os.path.join(BASE_DIR, "ShapeKernel_Vase_Collection_2x6.png")
    fig.savefig(out_png, dpi=150, facecolor=fig.get_facecolor())
    try:
        fig.savefig(os.path.join(BASE_DIR, "ShapeKernel_Vase_Collection_12x.png"), dpi=150, facecolor=fig.get_facecolor())
    except OSError:
        pass
    plt.close(fig)
    print(f"Saved: {out_png}")


if __name__ == "__main__":
    main()
