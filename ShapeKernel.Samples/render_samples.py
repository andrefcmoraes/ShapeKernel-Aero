#!/usr/bin/env python3
"""
4-Panel LEAP 71 Translucent Crystal-Glass Showcase of ShapeKernel.Samples Gyroid Vases (ZERO STL mesh lines!):
  1. Open Gyroid Lattice Vase (Isometric Crystal Aqua Glass)
  2. Open Gyroid Lattice Vase (Longitudinal Cutaway X-Z)
  3. Hybrid Watertight Liner + Exposed Gyroid Structural Jacket Vessel (Cutaway)
  4. Helical Fluted Organic Vase (Amber-Copper Glass)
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
    p1 = os.path.join(OUT_DIR, "Sample_01_Gyroid_Vase.stl")
    p2 = os.path.join(OUT_DIR, "Sample_02_Hybrid_Gyroid_Vessel.stl")
    p3 = os.path.join(OUT_DIR, "Sample_03_Helical_Fluted_Vase.stl")
    n1, mb1 = stl_stats(p1); n2, mb2 = stl_stats(p2); n3, mb3 = stl_stats(p3)

    fig, axes = plt.subplots(2, 2, figsize=(15.8, 14.2), dpi=150)
    plt.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.02, wspace=0.04, hspace=0.16)
    add_leap71_studio_gradient(fig)
    fig.suptitle(
        "ShapeKernel v2.0 · Amostras Sh.Run(...) em Vidro Translúcido (Estilo LEAP 71) — Vasos Giroide TPMS",
        color="#111d2b", fontsize=14.4, fontweight="bold", y=0.968,
    )

    render_glass_panel(
        axes[0, 0], [make_part(p1, (0.04, 0.68, 0.84), alpha_core=0.15, alpha_rim=0.78)],
        width=840, azim_deg=-35, elev_deg=20,
        title="1. Vaso Giroide TPMS Aberto (Isométrica)",
        subtitle=f"BasePipe + BaseTpmsVolume.Sheet(Gyroid) · {n1:,} tris ({mb1:.2f} MB)",
    )
    render_glass_panel(
        axes[0, 1], [make_part(p1, (0.10, 0.56, 0.90), alpha_core=0.18, alpha_rim=0.82, clip_axis=1, clip_val=0.0, clip_keep_greater=True)],
        width=840, azim_deg=-82, elev_deg=14,
        title="2. Vaso Giroide TPMS — Corte Longitudinal X-Z",
        subtitle="Paredes contínuas TPMS soldadas à base e borda superior (Open/NM = 0/0)",
    )
    render_glass_panel(
        axes[1, 0], [make_part(p2, (0.05, 0.72, 0.52), alpha_core=0.16, alpha_rim=0.80, clip_axis=1, clip_val=0.0, clip_keep_greater=True)],
        width=840, azim_deg=-72, elev_deg=16,
        title="3. Vaso Híbrido (Liner Estanque + Camisa Giroide)",
        subtitle=f"Parede dupla estanque com jaqueta estrutural TPMS · {n2:,} tris ({mb2:.2f} MB)",
    )
    render_glass_panel(
        axes[1, 1], [make_part(p3, (0.90, 0.44, 0.14), alpha_core=0.15, alpha_rim=0.78)],
        width=840, azim_deg=-35, elev_deg=20,
        title="4. Vaso Helicoidal Estriado (SurfaceModulation)",
        subtitle=f"18 estrias helicoidais contínuas · {n3:,} tris ({mb3:.2f} MB)",
    )
    out = os.path.join(BASE_DIR, "ShapeKernel_Samples_GyroidVase.png")
    fig.savefig(out, dpi=150); plt.close(fig); print(f"Saved: {out}")


if __name__ == "__main__":
    main()
