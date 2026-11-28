#!/usr/bin/env python3
"""
LEAP 71 Translucent Crystal-Glass Studio Renderer for ShapeKernel.V2Showcase (ZERO STL mesh lines!):
  Plate 1 (ShapeKernel_v2_Propulsion_Core.png):
    1. Dendritic Spiral Thrust Chamber (Translucent Copper-Gold Glass revealing internal 7->30->15 Coolant Core!)
    2. Thrust Chamber Cutaway + Positive Dendritic Fluid Core
    3. Monolithic Bipropellant Injector Head (Translucent Glass revealing Conformal-to-Teardrop Plenum!)
    4. Injector Head Cutaway + Positive Fluid Core
  Plate 2 (ShapeKernel_v2_Turbo_Aero_Isogrid.png):
    1. Rutherford-Class 360° C-Scroll Spiral Volute (Translucent Sapphire Glass revealing Spiral Fluid Core!)
    2. Spiral Volute Cutaway + Positive Expanding Fluid Core
    3. NACA 2412 Swept Wing (Translucent Glass revealing Internal 60° Isogrid + Tubular Spar!)
    4. Symmetric 60° Cylindrical Isogrid Pressure Sleeve (Translucent Glass + Dual ISO 3601 O-Ring Glands!)
  Plate 3 (ShapeKernel_v2_ThrustChamber_1to1_Compare.png):
    Mated Thrust Chamber + Injector Head 4-View Glass Studio Showcase!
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
    p_tc_s  = os.path.join(OUT_DIR, "SK2_ThrustChamber_Solid.stl")
    p_tc_f  = os.path.join(OUT_DIR, "SK2_ThrustChamber_FluidCore.stl")
    p_in_s  = os.path.join(OUT_DIR, "SK2_InjectorHead_Solid.stl")
    p_in_f  = os.path.join(OUT_DIR, "SK2_InjectorHead_FluidCore.stl")
    p_vo_s  = os.path.join(OUT_DIR, "SK2_SpiralVolute_Solid.stl")
    p_vo_f  = os.path.join(OUT_DIR, "SK2_SpiralVolute_FluidCore.stl")
    p_wing  = os.path.join(OUT_DIR, "SK2_Naca2412_IsogridWing.stl")
    p_iso   = os.path.join(OUT_DIR, "SK2_CylindricalIsogrid_ORing.stl")

    COL_COPPER = (0.88, 0.46, 0.16)  # LEAP 71 CuCrZr Translucent Copper-Amber Glass
    COL_BRONZE = (0.84, 0.34, 0.22)  # Translucent Terracotta-Copper Injector Glass
    COL_FLUID  = (0.04, 0.72, 0.88)  # Luminous Cyan Coolant / Propellant Fluid Core
    COL_SAPPH  = (0.10, 0.56, 0.90)  # Translucent Sapphire Volute Glass
    COL_EMER   = (0.05, 0.72, 0.52)  # Translucent Emerald Wing Glass
    COL_CYAN   = (0.04, 0.68, 0.84)  # Translucent Ice-Cyan Cylindrical Isogrid Glass

    # -------------------------------------------------------------------------
    # PLATE 1: PROPULSION CORE (Thrust Chamber + Injector Head)
    # -------------------------------------------------------------------------
    n_tc, mb_tc = stl_stats(p_tc_s)
    n_in, mb_in = stl_stats(p_in_s)
    fig, axes = plt.subplots(2, 2, figsize=(16.5, 13.0), dpi=150)
    plt.subplots_adjust(left=0.02, right=0.98, top=0.875, bottom=0.02, wspace=0.04, hspace=0.16)
    add_leap71_studio_gradient(fig)
    fig.suptitle(
        "ShapeKernel v2.0 · Câmara de Empuxo Dendrítica 7→30→15 & Injetor Monolítico (Vidro Translúcido LEAP 71)",
        color="#111d2b", fontsize=14.2, fontweight="bold", y=0.968,
    )
    render_glass_panel(
        axes[0, 0],
        [
            make_part(p_tc_s, COL_COPPER, alpha_core=0.13, alpha_rim=0.76, tint_strength=1.02),
            make_part(p_tc_f, COL_FLUID,  alpha_core=0.38, alpha_rim=0.88, tint_strength=1.22, keep_back=False),
        ],
        width=900, azim_deg=38, elev_deg=18, swap_xz=True,
        title="1. Câmara de Empuxo Translúcida — Canais Dendríticos Visíveis",
        subtitle=f"Bifurcação 7→30→15 + flange fractal 3 gerações · {n_tc:,} tris ({mb_tc:.2f} MB)",
    )
    render_glass_panel(
        axes[0, 1],
        [
            make_part(p_tc_s, COL_COPPER, alpha_core=0.20, alpha_rim=0.82, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(p_tc_f, COL_FLUID,  alpha_core=0.45, alpha_rim=0.90, tint_strength=1.25),
        ],
        width=900, azim_deg=-82, elev_deg=10, swap_xz=True,
        title="2. Corte X-Z + Núcleo Fluido Positivo (Refrigeração + Gás Quente)",
        subtitle="Coletor traseiro aerodinâmico em gota (zero toroide) + canais helicoidais",
    )
    render_glass_panel(
        axes[1, 0],
        [
            make_part(p_in_s, COL_BRONZE, alpha_core=0.14, alpha_rim=0.76, tint_strength=1.02),
            make_part(p_in_f, COL_FLUID,  alpha_core=0.44, alpha_rim=0.90, tint_strength=1.25, keep_back=False),
        ],
        width=900, azim_deg=38, elev_deg=22, swap_xz=True,
        title="3. Cabeça Injetora Monolítica Translúcida (Flange 5 Orelhas)",
        subtitle=f"Plenum interno 45° + injetores impingentes visíveis · {n_in:,} tris ({mb_in:.2f} MB)",
    )
    render_glass_panel(
        axes[1, 1],
        [
            make_part(p_in_s, COL_BRONZE, alpha_core=0.20, alpha_rim=0.82, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(p_in_f, COL_FLUID,  alpha_core=0.48, alpha_rim=0.92, tint_strength=1.28),
        ],
        width=900, azim_deg=-82, elev_deg=12, swap_xz=True,
        title="4. Corte X-Z do Injetor + Núcleo Fluido Conformal-para-Gota",
        subtitle="Transição suave p/ bocal hiperbólico + alojamento O-Ring facial ISO 3601",
    )
    p1 = os.path.join(BASE_DIR, "ShapeKernel_v2_Propulsion_Core.png")
    fig.savefig(p1, dpi=150); plt.close(fig); print(f"Saved: {p1}")

    # -------------------------------------------------------------------------
    # PLATE 2: TURBOMACHINERY, NACA 2412 ISOGRID WING & CYLINDRICAL ISOGRID
    # -------------------------------------------------------------------------
    n_vo, mb_vo = stl_stats(p_vo_s)
    n_wg, mb_wg = stl_stats(p_wing)
    n_is, mb_is = stl_stats(p_iso)
    fig2, axes2 = plt.subplots(2, 2, figsize=(16.5, 13.0), dpi=150)
    plt.subplots_adjust(left=0.02, right=0.98, top=0.875, bottom=0.02, wspace=0.04, hspace=0.16)
    add_leap71_studio_gradient(fig2)
    fig2.suptitle(
        "ShapeKernel v2.0 · Voluta Centrífuga 360°, Asa NACA 2412 Isogrid & Luva O-Ring (Vidro Translúcido LEAP 71)",
        color="#111d2b", fontsize=14.0, fontweight="bold", y=0.968,
    )
    render_glass_panel(
        axes2[0, 0],
        [
            make_part(p_vo_s, COL_SAPPH, alpha_core=0.12, alpha_rim=0.76, tint_strength=0.98),
            make_part(p_vo_f, COL_COPPER, alpha_core=0.38, alpha_rim=0.88, tint_strength=1.22, keep_back=False),
        ],
        width=900, azim_deg=35, elev_deg=26,
        title="1. Voluta Centrífuga C-Scroll 360° Translúcida (Classe Rutherford)",
        subtitle=f"Carcaça revela voluta fluida crescente + difusor tangencial · {n_vo:,} tris ({mb_vo:.2f} MB)",
    )
    render_glass_panel(
        axes2[0, 1],
        [
            make_part(p_vo_s, COL_SAPPH,  alpha_core=0.18, alpha_rim=0.82, clip_axis=2, clip_val=0.0, clip_keep_greater=False),
            make_part(p_vo_f, COL_COPPER, alpha_core=0.45, alpha_rim=0.90, tint_strength=1.25),
        ],
        width=900, azim_deg=30, elev_deg=55,
        title="2. Corte Horizontal da Voluta + Núcleo Fluido em Expansão",
        subtitle="Área A(θ) linear 0→360° + olho de sucção central + difusor aberto",
    )
    render_glass_panel(
        axes2[1, 0],
        [
            make_part(p_wing, COL_EMER, alpha_core=0.14, alpha_rim=0.78, tint_strength=1.04),
        ],
        width=900, azim_deg=-52, elev_deg=36,
        title="3. Asa Enflechada NACA 2412 — Isogrid Interno 60° & Longarina",
        subtitle=f"Casca translúcida revela treliça interna triangular + tubo estrutural · {n_wg:,} tris ({mb_wg:.2f} MB)",
    )
    render_glass_panel(
        axes2[1, 1],
        [
            make_part(p_iso, COL_CYAN, alpha_core=0.13, alpha_rim=0.78, tint_strength=1.00),
        ],
        width=900, azim_deg=-36, elev_deg=22,
        title="4. Vaso Isogrid Cilíndrico 60° Simétrico + Duplo O-Ring ISO 3601",
        subtitle=f"Nervuras equiláteras 60° + canais internos de vedação visíveis · {n_is:,} tris ({mb_is:.2f} MB)",
    )
    p2 = os.path.join(BASE_DIR, "ShapeKernel_v2_Turbo_Aero_Isogrid.png")
    fig2.savefig(p2, dpi=150); plt.close(fig2); print(f"Saved: {p2}")

    # -------------------------------------------------------------------------
    # PLATE 3: THRUST CHAMBER + MATED INJECTOR 4-VIEW GLASS SHOWCASE
    # -------------------------------------------------------------------------
    fig3, axes3 = plt.subplots(2, 2, figsize=(16.5, 13.0), dpi=150)
    plt.subplots_adjust(left=0.02, right=0.98, top=0.875, bottom=0.02, wspace=0.04, hspace=0.16)
    add_leap71_studio_gradient(fig3)
    fig3.suptitle(
        "ShapeKernel v2.0 · Motor Foguete Regenerativo + Injetor Acoplado (Vidro Translúcido LEAP 71)",
        color="#111d2b", fontsize=14.4, fontweight="bold", y=0.968,
    )
    render_glass_panel(
        axes3[0, 0],
        [
            make_part(p_tc_s, COL_COPPER, alpha_core=0.13, alpha_rim=0.76),
            make_part(p_in_s, COL_BRONZE, alpha_core=0.15, alpha_rim=0.78),
        ],
        width=900, azim_deg=38, elev_deg=18, swap_xz=True,
        title="1. Conjunto Completo Acoplado (Câmara + Injetor 5 Orelhas)",
        subtitle=f"Silhueta De Laval + coroa fractal 360° 3 gerações · Voxel 0,16 mm (QEM ≤ 25 µm)",
    )
    render_glass_panel(
        axes3[0, 1],
        [
            make_part(p_tc_s, COL_COPPER, alpha_core=0.10, alpha_rim=0.72),
            make_part(p_in_s, COL_BRONZE, alpha_core=0.10, alpha_rim=0.72),
            make_part(p_tc_f, COL_FLUID,  alpha_core=0.42, alpha_rim=0.90, tint_strength=1.25, keep_back=False),
            make_part(p_in_f, COL_EMER,   alpha_core=0.45, alpha_rim=0.90, tint_strength=1.25, keep_back=False),
        ],
        width=900, azim_deg=38, elev_deg=18, swap_xz=True,
        title="2. Raio-X Óptico Translúcido — Circuito Fluido Completo Interno",
        subtitle="Canais dendríticos 7→30→15 + coletor em gota + plenum 45° do injetor",
    )
    render_glass_panel(
        axes3[1, 0],
        [
            make_part(p_tc_s, COL_COPPER, alpha_core=0.20, alpha_rim=0.82, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(p_in_s, COL_BRONZE, alpha_core=0.22, alpha_rim=0.84, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(p_tc_f, COL_FLUID,  alpha_core=0.46, alpha_rim=0.92, tint_strength=1.28),
            make_part(p_in_f, COL_EMER,   alpha_core=0.48, alpha_rim=0.92, tint_strength=1.28),
        ],
        width=900, azim_deg=-82, elev_deg=10, swap_xz=True,
        title="3. Corte Longitudinal X-Z + Núcleos Fluidos Acoplados",
        subtitle="Continuidade hidráulica 100% desobstruída (Open/NM = 0/0 · Shells = 1)",
    )
    render_glass_panel(
        axes3[1, 1],
        [
            make_part(p_tc_s, COL_COPPER, alpha_core=0.14, alpha_rim=0.78),
        ],
        width=900, azim_deg=38, elev_deg=-20, swap_xz=True,
        title="4. Detalhe Inferior — Flange Pentagonal & Coroa Fractal 360°",
        subtitle="Apoio contínuo autoportante ≤ 45° em árvore binária 3 gerações",
    )
    p3 = os.path.join(BASE_DIR, "ShapeKernel_v2_ThrustChamber_1to1_Compare.png")
    fig3.savefig(p3, dpi=150); plt.close(fig3); print(f"Saved: {p3}")


if __name__ == "__main__":
    main()
