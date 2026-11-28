#!/usr/bin/env python3
"""
Standalone High-Resolution Hero Cutaway Studio Render:
Draco-Class Non-Regenerative SS 316L Hybrid Rocket Thrust Chamber
  - Chamber cutaway (Y >= 0): Light Ecuadorian Emerald Frosted Glass (vidro fosco verde-esmeralda claro)
  - Paraffin Fuel Grain: 100% OPAQUE solid-capped half-section wax core showing central Ø 7.0 mm port
  - Native C# AeroGlassRenderer (1500x1720 @ 2x2 SSAA, ZERO STL mesh lines, LEAP 71 pearl-silver studio!)
"""

import os
import sys
import csv
import struct
import tempfile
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
CSV_MERID   = os.path.join(OUT_DIR, "HybridN2OParaffin_Meridian.csv")

SAVE_DOCS  = os.path.join(REPO_ROOT, "docs", "images", "HybridN2OParaffin_EmeraldFrosted_Cutaway.png")
SAVE_LOCAL = os.path.join(BASE_DIR, "HybridN2OParaffin_EmeraldFrosted_Cutaway.png")


def build_solid_capped_half_paraffin_stl(path: str, x0=8.0, x1=44.0, r_in=3.5, r_out=10.0, n_seg=144):
    """
    Generates an exact watertight half-cylinder (Y >= 0) of the Paraffin Fuel Grain with
    flat solid cross-section end caps on Y = 0 so the 100% opaque wax block shows crisp
    sliced walls and the recessed Ø 7.0 mm central combustion port!
    """
    tris = []

    def add_tri(a, b, c):
        va, vb, vc = np.array(a, dtype=np.float32), np.array(b, dtype=np.float32), np.array(c, dtype=np.float32)
        n = np.cross(vb - va, vc - va)
        nl = float(np.linalg.norm(n))
        n = n / nl if nl > 1e-12 else np.array([0.0, 0.0, 1.0], dtype=np.float32)
        tris.append((n, va, vb, vc))

    def add_quad(a, b, c, d):
        add_tri(a, b, c)
        add_tri(a, c, d)

    # Angle phi in [-pi/2, +pi/2] where Y = r*cos(phi) >= 0, Z = r*sin(phi)
    phis = np.linspace(-0.5 * np.pi, 0.5 * np.pi, n_seg + 1)
    for i in range(n_seg):
        p0, p1 = float(phis[i]), float(phis[i + 1])
        c0, s0 = np.cos(p0), np.sin(p0)
        c1, s1 = np.cos(p1), np.sin(p1)

        # Outer wall (normal outward +r)
        add_quad((x0, r_out * c0, r_out * s0), (x1, r_out * c0, r_out * s0),
                 (x1, r_out * c1, r_out * s1), (x0, r_out * c1, r_out * s1))
        # Inner combustion port wall (normal inward -r, facing camera!)
        add_quad((x0, r_in * c1, r_in * s1), (x1, r_in * c1, r_in * s1),
                 (x1, r_in * c0, r_in * s0), (x0, r_in * c0, r_in * s0))
        # Top annular face at X = x1 (normal +X)
        add_quad((x1, r_in * c0, r_in * s0), (x1, r_in * c1, r_in * s1),
                 (x1, r_out * c1, r_out * s1), (x1, r_out * c0, r_out * s0))
        # Bottom annular face at X = x0 (normal -X)
        add_quad((x0, r_out * c0, r_out * s0), (x0, r_out * c1, r_out * s1),
                 (x0, r_in * c1, r_in * s1), (x0, r_in * c0, r_in * s0))

    # Two solid flat cut-plane cross-section wall caps on Y = 0 (outward normal -Y facing viewer!)
    # Right cut wall: Z in [+r_in, +r_out]
    add_quad((x0, 0.0, r_in), (x1, 0.0, r_in), (x1, 0.0, r_out), (x0, 0.0, r_out))
    # Left cut wall: Z in [-r_out, -r_in]
    add_quad((x0, 0.0, -r_out), (x1, 0.0, -r_out), (x1, 0.0, -r_in), (x0, 0.0, -r_in))

    with open(path, "wb") as f:
        f.write(b"Solid Capped Half Paraffin Grain - ShapeKernel".ljust(80, b"\x00"))
        f.write(struct.pack("<I", len(tris)))
        for n, a, b, c in tris:
            f.write(struct.pack("<12fH",
                                n[0], n[1], n[2],
                                a[0], a[1], a[2],
                                b[0], b[1], b[2],
                                c[0], c[1], c[2], 0))


def load_throat_wall():
    r_hot, wall = [], []
    with open(CSV_MERID, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            r_hot.append(float(row["r_hot_mm"]))
            wall.append(float(row["wall_thick_mm"]))
    return float(wall[int(np.argmin(r_hot))])


def main():
    n_ch, mb_ch = stl_stats(STL_CHAMBER)
    t_throat = load_throat_wall()

    # Light Ecuadorian Emerald Frosted Glass (verde claro esmeralda do Equador, vidro fosco acetinado!)
    ecuador_emerald_frosted = (0.16, 0.80, 0.56)
    # 100% Opaque Warm Creamy Paraffin Wax Core (cera de parafina natural creme-marfim 100% opaca!)
    paraffin_opaque_wax     = (0.96, 0.90, 0.74)
    # Subtle rear mint-emerald internal flow accent (strictly behind cutaway, never veiling the opaque paraffin!)
    flow_rear_tint          = (0.28, 0.88, 0.72)

    # Editorial rose-pink studio cyclorama gradient (degradê rosa de estúdio: rosa-pérola claro -> rosa aveludado!)
    pink_bg_top = (0.985, 0.915, 0.940)
    pink_bg_bot = (0.840, 0.540, 0.660)

    fig = plt.figure(figsize=(11.2, 13.0), dpi=175)
    add_leap71_studio_gradient(fig, top_rgb=pink_bg_top, bot_rgb=pink_bg_bot)

    fig.suptitle(
        "Corte Meridiano — Câmara Híbrida Draco (Inox 316L SLM) + Grão de Parafina",
        color="#26131c", fontsize=15.0, fontweight="bold", y=0.962
    )
    fig.text(
        0.5, 0.932,
        f"Parede Térmica Variável (Barril 0,80 mm → Garganta {t_throat:.2f} mm → Saída Rao 0,80 mm) · "
        f"Isogrid 60° SLM (1,10→0,65 mm) · Massa 82,6 g · {n_ch:,} tris",
        ha="center", color="#4c2838", fontsize=10.2
    )

    ax = fig.add_axes([0.03, 0.035, 0.94, 0.865])

    with tempfile.TemporaryDirectory() as tmp:
        capped_grain_stl = os.path.join(tmp, "ParaffinGrain_HalfCapped.stl")
        build_solid_capped_half_paraffin_stl(capped_grain_stl)

        render_glass_panel(
            ax,
            parts=[
                # 1. Light Ecuadorian Emerald Frosted Glass Chamber Cutaway (Y >= 0)
                make_part(
                    STL_CHAMBER,
                    ecuador_emerald_frosted,
                    alpha_core=0.25,
                    alpha_rim=0.82,
                    tint_strength=0.92,
                    specular_k=0.44,
                    shininess=44.0,
                    frost_strength=0.86,
                    is_opaque=False,
                    clip_axis=1,
                    clip_val=0.0,
                    clip_keep_greater=True,
                ),
                # 2. 100% OPAQUE Solid-Capped Paraffin Fuel Grain (zero transparency, crisp sliced walls + Ø7 port!)
                make_part(
                    capped_grain_stl,
                    paraffin_opaque_wax,
                    alpha_core=1.0,
                    alpha_rim=1.0,
                    tint_strength=0.0,
                    specular_k=0.32,
                    shininess=26.0,
                    frost_strength=0.14,
                    is_opaque=True,
                    keep_back=True,
                    crease_deg=35.0,
                ),
                # 3. Very subtle translucent flow contour strictly on the back wall (never fogs over the opaque paraffin!)
                make_part(
                    STL_HOTGAS,
                    flow_rear_tint,
                    alpha_core=0.04,
                    alpha_rim=0.24,
                    tint_strength=0.45,
                    specular_k=0.22,
                    shininess=36.0,
                    frost_strength=0.35,
                    is_opaque=False,
                    clip_axis=1,
                    clip_val=0.0,
                    clip_keep_greater=True,
                ),
            ],
            width=1420,
            azim_deg=-78.0,
            elev_deg=11.5,
            swap_xz=True,
            padding_scale=1.07,
            ssaa=2,
            bg_top_rgb=pink_bg_top,
            bg_bot_rgb=pink_bg_bot,
        )

    os.makedirs(os.path.dirname(SAVE_DOCS), exist_ok=True)
    for target in (SAVE_DOCS, SAVE_LOCAL):
        try:
            fig.savefig(target, dpi=175)
            print(f"Saved: {target}")
        except OSError:
            alt = target.replace(".png", "_new.png")
            fig.savefig(alt, dpi=175)
            print(f"Locked ({target}), saved fallback: {alt}")
    plt.close(fig)


if __name__ == "__main__":
    main()
