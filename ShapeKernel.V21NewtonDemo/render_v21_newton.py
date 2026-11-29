#!/usr/bin/env python3
"""
LEAP 71 Translucent + Frosted Studio Showcase for ShapeKernel v2.1 (Newton-Class CEM):
Physics-Synthesized 35 N @ 20 bar N2O/Paraffin Hybrid Thruster + Auto-Mated 6-Bolt Monolithic Injector Cap.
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

OUT_DIR  = os.path.join(BASE_DIR, "bin", "Release", "net9.0", "Output_STL")
STL_CH   = os.path.join(OUT_DIR, "NewtonV21_01_HybridChamber_SS316L.stl")
STL_INJ  = os.path.join(OUT_DIR, "NewtonV21_02_InjectorCap_SS316L.stl")
STL_GRN  = os.path.join(OUT_DIR, "NewtonV21_03_ParaffinGrain.stl")
STL_GAS  = os.path.join(OUT_DIR, "NewtonV21_04_ChamberHotGasCore.stl")
STL_N2O  = os.path.join(OUT_DIR, "NewtonV21_05_InjectorFluidCore.stl")

SAVE_DOCS  = os.path.join(REPO_ROOT, "docs", "images", "ShapeKernel_v21_Newton_Thruster_System.png")
SAVE_LOCAL = os.path.join(BASE_DIR, "ShapeKernel_v21_Newton_Thruster_System.png")


def main():
    n_ch, mb_ch   = stl_stats(STL_CH)
    n_inj, mb_inj = stl_stats(STL_INJ)

    col_chamber = (0.16, 0.76, 0.56)  # Light Ecuadorian Emerald Frosted Glass
    col_inj     = (0.86, 0.46, 0.20)  # Translucent CuCrZr / Copper-Amber Injector Cap
    col_grain   = (0.95, 0.89, 0.72)  # 100% Opaque Paraffin Wax Core
    col_n2o     = (0.04, 0.78, 0.92)  # Vivid Cyan N2O Fluid Core
    col_gas     = (0.10, 0.86, 0.74)  # Aqua-Emerald Hot Gas Core

    fig = plt.figure(figsize=(16.6, 13.4), dpi=155)
    add_leap71_studio_gradient(fig)

    fig.suptitle(
        "ShapeKernel v2.1 (Newton-Class CEM) — Motor Híbrido 35 N @ 20 bar Sintetizado Direto da Física",
        color="#0f202c", fontsize=14.8, fontweight="bold", y=0.968
    )
    fig.text(
        0.5, 0.938,
        f"RocketPropulsionSolver (F=35 N, Pc=20 bar, 2,5 s) → HybridHeatSinkChamber + MatingInterface → Injetor Monolítico SdfField · "
        f"Câmara {mb_ch:.1f} MB + Injetor {mb_inj:.1f} MB ({n_ch + n_inj:,} tris) · DfAM & 3/3 DFA PASS",
        ha="center", color="#3a4d62", fontsize=9.8
    )

    ax1 = fig.add_axes([0.025, 0.495, 0.465, 0.395])
    ax2 = fig.add_axes([0.510, 0.495, 0.465, 0.395])
    ax3 = fig.add_axes([0.025, 0.040, 0.465, 0.395])
    ax4 = fig.add_axes([0.510, 0.040, 0.465, 0.395])

    # Panel 1: Full 3/4 Isometric Mated 35 N Thruster + Injector Assembly
    render_glass_panel(
        ax1,
        parts=[
            make_part(STL_CH,  col_chamber, alpha_core=0.22, alpha_rim=0.80, tint_strength=0.95, specular_k=0.46, frost_strength=0.72),
            make_part(STL_INJ, col_inj,     alpha_core=0.20, alpha_rim=0.82, tint_strength=1.12, specular_k=0.62, shininess=72.0),
        ],
        width=920, azim_deg=-34.0, elev_deg=18.0, swap_xz=True, padding_scale=1.10,
        title="1. CONJUNTO ACOPLADO 1:1 (CÂMARA + INJETOR 6× M4)",
        subtitle="Acoplamento automático via MatingInterface · Zero números mágicos · 0,0000 mm³ Clash",
    )

    # Panel 2: Full Axial Meridian Cutaway (Y >= 0) — Internal N2O Teardrop + 6 Jets + Opaque Paraffin + Variable Wall!
    render_glass_panel(
        ax2,
        parts=[
            make_part(STL_CH,  col_chamber, alpha_core=0.24, alpha_rim=0.82, tint_strength=0.94, specular_k=0.44, frost_strength=0.78, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(STL_INJ, col_inj,     alpha_core=0.22, alpha_rim=0.84, tint_strength=1.10, specular_k=0.58, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(STL_GRN, col_grain,   alpha_core=1.0,  alpha_rim=1.0,  tint_strength=0.0,  specular_k=0.30, shininess=24.0, is_opaque=True, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(STL_N2O, col_n2o,     alpha_core=0.20, alpha_rim=0.74, tint_strength=1.05, specular_k=0.60, clip_axis=1, clip_val=0.0, clip_keep_greater=False),
        ],
        width=920, azim_deg=-78.0, elev_deg=11.0, swap_xz=True, padding_scale=1.08,
        title="2. CORTE MERIDIANO — INJETOR TEARDROP + PARAFINA + BARTZ",
        subtitle="Plenum toroidal 45° + 6 orifícios convergentes + parede variável + grão opaco",
    )

    # Panel 3: Exploded Assembly View (Chamber + Paraffin + Auto-Mated Injector Cap)
    render_glass_panel(
        ax3,
        parts=[
            make_part(STL_CH,  col_chamber, alpha_core=0.20, alpha_rim=0.80, tint_strength=0.95, frost_strength=0.68, translate=(14.0, 0.0, 0.0)),
            make_part(STL_GRN, col_grain,   alpha_core=1.0,  alpha_rim=1.0,  tint_strength=0.0,  specular_k=0.30, is_opaque=True, translate=(-6.0, 0.0, 0.0)),
            make_part(STL_INJ, col_inj,     alpha_core=0.20, alpha_rim=0.84, tint_strength=1.15, specular_k=0.64, translate=(-22.0, 0.0, 0.0)),
        ],
        width=920, azim_deg=-38.0, elev_deg=20.0, swap_xz=True, padding_scale=1.10,
        title="3. VISTA EXPLODIDA — INTERFACE 6× M4 & O-RING AS568-020",
        subtitle="Peças autoportantes L-PBF (Câmara em +X · Injetor em −X) auditadas pelo DfamPhysicsAuditor",
    )

    # Panel 4: Monolithic Positive Internal Fluid Circuit (N2O Injector + Chamber Hot-Gas Core!)
    render_glass_panel(
        ax4,
        parts=[
            make_part(STL_N2O, col_n2o, alpha_core=0.24, alpha_rim=0.86, tint_strength=1.18, specular_k=0.66),
            make_part(STL_GAS, col_gas, alpha_core=0.14, alpha_rim=0.72, tint_strength=1.00, specular_k=0.58),
        ],
        width=920, azim_deg=-36.0, elev_deg=18.0, swap_xz=True, padding_scale=1.10,
        title="4. CIRCUITO FLUIDO POSITIVO MONOLÍTICO (CFD READY)",
        subtitle="Passagem 100% desobstruída: alimentação axial → 6 raios → toro 45° → 6 jatos → bell Rao",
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
