#!/usr/bin/env python3
"""
LEAP 71 Translucent Crystal-Glass Studio Renderer for ShapeKernel.N2OOpener (ZERO STL mesh lines!):
  1. N2OOpener_Complete_Assembly.png — 4-panel showcase (Translucent 60° Isogrid revealing 8g cartridge
     & 3x Viton O-rings, Full X-Z Section, Lower Dual Neck Seals #1+#2 & Lance, Upper Hermetic Seal #3)
  2. N2OOpener_DFA_Assembly.png — 2-panel DFA top view & axial exploded assembly sequence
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
    p_body  = os.path.join(OUT_DIR, "N2OOpener_Body_Metal.stl")
    p_cap   = os.path.join(OUT_DIR, "N2OOpener_DriveCap_M22.stl")
    p_seals = os.path.join(OUT_DIR, "N2OOpener_Seals_3xORings.stl")
    p_cart  = os.path.join(OUT_DIR, "N2OOpener_Cartridge8g_Ref.stl")
    p_fluid = os.path.join(OUT_DIR, "N2OOpener_FluidCore_N2O.stl")

    n_b, mb_b = stl_stats(p_body)
    n_c, mb_c = stl_stats(p_cap)
    print(f"Rendering LEAP 71 Glass N2OOpener: Body={n_b:,} ({mb_b:.2f} MB), Cap={n_c:,} ({mb_c:.2f} MB)")

    COL_BODY  = (0.04, 0.68, 0.84)  # Translucent Cyan-Glass 60° Isogrid Pressure Vessel
    COL_CAP   = (0.38, 0.44, 0.78)  # Translucent Indigo-Slate M22x1.5 Drive Cap
    COL_SEAL  = (0.04, 0.76, 0.36)  # Luminous Emerald Viton FKM 3x O-Rings
    COL_CART  = (0.86, 0.56, 0.18)  # Translucent Warm-Amber 8g N2O Cartridge Ref
    COL_FLUID = (0.04, 0.80, 0.92)  # Luminous Aqua N2O Gas Core

    # 1. 4-Panel Complete Assembly Glass Showcase
    fig, axes = plt.subplots(2, 2, figsize=(16.5, 13.0), dpi=150)
    plt.subplots_adjust(left=0.02, right=0.98, top=0.875, bottom=0.02, wspace=0.05, hspace=0.16)
    add_leap71_studio_gradient(fig)

    fig.suptitle(
        f"ShapeKernel v2.0 · Abridor Hermético Isogrid 60° p/ Ampola N₂O 8g (Vidro Translúcido LEAP 71 · Body {mb_b:.2f} MB / Cap {mb_c:.2f} MB)",
        color="#111d2b", fontsize=13.8, fontweight="bold", y=0.968,
    )

    render_glass_panel(
        axes[0, 0],
        [
            make_part(p_body,  COL_BODY,  alpha_core=0.11, alpha_rim=0.74, tint_strength=0.96),
            make_part(p_cap,   COL_CAP,   alpha_core=0.22, alpha_rim=0.82, tint_strength=1.08),
            make_part(p_seals, COL_SEAL,  alpha_core=0.58, alpha_rim=0.94, tint_strength=1.35),
            make_part(p_cart,  COL_CART,  alpha_core=0.28, alpha_rim=0.80, tint_strength=1.05, keep_back=False),
        ],
        width=900, azim_deg=-36.0, elev_deg=20.0,
        title="1. Vaso Hermético Isogrid 60° Translúcido (9×8 Triângulos)",
        subtitle=f"Casca 1,10 mm revela ampola 8g e 3× O-rings internos · {n_b:,} tris QEM (0/0)",
    )
    render_glass_panel(
        axes[0, 1],
        [
            make_part(p_body,  COL_BODY,  alpha_core=0.18, alpha_rim=0.80, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(p_cap,   COL_CAP,   alpha_core=0.26, alpha_rim=0.84, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(p_seals, COL_SEAL,  alpha_core=0.62, alpha_rim=0.95, tint_strength=1.40, clip_axis=1, clip_val=0.0, clip_keep_greater=True),
            make_part(p_cart,  COL_CART,  alpha_core=0.34, alpha_rim=0.84, keep_back=False),
        ],
        width=900, azim_deg=-90.0, elev_deg=2.0,
        title="2. Corte Longitudinal X-Z — Tripla Vedação Hermética (Verde)",
        subtitle="AS568-010 (Face) + AS568-011 (Radial Pescoço) + AS568-017 (Tampa abaixo da rosca M22)",
    )
    render_glass_panel(
        axes[1, 0],
        [
            make_part(p_body,  COL_BODY,  alpha_core=0.18, alpha_rim=0.80, clip_axis=1, clip_val=0.0, clip_keep_greater=True, clip_z_min=-1.0, clip_z_max=34.0),
            make_part(p_cart,  COL_CART,  alpha_core=0.30, alpha_rim=0.82, clip_axis=1, clip_val=0.0, clip_keep_greater=True, clip_z_min=19.0, clip_z_max=34.0),
            make_part(p_seals, COL_SEAL,  alpha_core=0.64, alpha_rim=0.95, tint_strength=1.40, clip_axis=1, clip_val=0.0, clip_keep_greater=True, clip_z_min=18.0, clip_z_max=30.0),
            make_part(p_fluid, COL_FLUID, alpha_core=0.45, alpha_rim=0.90, tint_strength=1.25),
        ],
        width=900, azim_deg=-90.0, elev_deg=5.0,
        title="3. Detalhe Inferior: Dupla Vedação de Pescoço & Lança Oca Biselada",
        subtitle="Vedação dupla antes da perfuração + canal transversal → Stub 1/4\" (6,35 mm)",
    )
    render_glass_panel(
        axes[1, 1],
        [
            make_part(p_body,  COL_BODY,  alpha_core=0.18, alpha_rim=0.80, clip_axis=1, clip_val=0.0, clip_keep_greater=True, clip_z_min=72.0, clip_z_max=97.0),
            make_part(p_cap,   COL_CAP,   alpha_core=0.26, alpha_rim=0.84, clip_axis=1, clip_val=0.0, clip_keep_greater=True, clip_z_min=78.0, clip_z_max=103.5),
            make_part(p_seals, COL_SEAL,  alpha_core=0.64, alpha_rim=0.95, tint_strength=1.40, clip_axis=1, clip_val=0.0, clip_keep_greater=True, clip_z_min=78.0, clip_z_max=88.0),
            make_part(p_cart,  COL_CART,  alpha_core=0.36, alpha_rim=0.84, clip_z_min=72.0, clip_z_max=88.0, keep_back=False),
        ],
        width=900, azim_deg=-90.0, elev_deg=5.0,
        title="4. Detalhe Superior: Vedação Hermética #3 (AS568-017) & Rosca M22×1,5",
        subtitle="Piloto liso Ø 19,44 mm veda em Ø 19,80 mm antes da rosca + berço hemisférico + Allen 8 mm",
    )

    out_png = os.path.join(BASE_DIR, "N2OOpener_Complete_Assembly.png")
    fig.savefig(out_png, dpi=150)
    plt.close(fig)
    print(f"Saved: {out_png}")

    # 2. 2-Panel DFA Exploded View
    fig2, axes2 = plt.subplots(1, 2, figsize=(15.5, 7.8), dpi=150)
    plt.subplots_adjust(left=0.02, right=0.98, top=0.84, bottom=0.02, wspace=0.05)
    add_leap71_studio_gradient(fig2)
    fig2.suptitle(
        "ShapeKernel v2.0 · Verificação DFA (Colisão = 0,0000 mm³) & Montagem Explodida em Vidro Translúcido",
        color="#111d2b", fontsize=13.8, fontweight="bold", y=0.96,
    )
    render_glass_panel(
        axes2[0],
        [
            make_part(p_body,  COL_BODY, alpha_core=0.14, alpha_rim=0.76),
            make_part(p_seals, COL_SEAL, alpha_core=0.60, alpha_rim=0.95, tint_strength=1.35, clip_z_min=18.0, clip_z_max=30.0),
        ],
        width=860, azim_deg=-90.0, elev_deg=89.0,
        title="1. Vista Superior (+Z) — Cilindro Liso Ø 19,8 mm & O-Rings #1/#2",
        subtitle="Drop-in livre p/ ampola Ø 18,0 mm; O-ring #3 veda a tampa abaixo da rosca M22",
    )
    render_glass_panel(
        axes2[1],
        [
            make_part(p_body,  COL_BODY, alpha_core=0.12, alpha_rim=0.74),
            make_part(p_cart,  COL_CART, alpha_core=0.32, alpha_rim=0.84, translate=(0, 0, 34.0)),
            make_part(p_seals, COL_SEAL, alpha_core=0.64, alpha_rim=0.95, tint_strength=1.40, clip_z_min=78.0, clip_z_max=88.0, translate=(0, 0, 48.0)),
            make_part(p_cap,   COL_CAP,  alpha_core=0.22, alpha_rim=0.82, translate=(0, 0, 56.0)),
        ],
        width=860, azim_deg=-35.0, elev_deg=18.0,
        title="2. Sequência Explodida de Montagem Hermética (-Z)",
        subtitle="Corpo Isogrid (+ O-Rings #1/#2) → Ampola N₂O 8g → O-Ring #3 → Tampa M22",
    )
    out_dfa = os.path.join(BASE_DIR, "N2OOpener_DFA_Assembly.png")
    fig2.savefig(out_dfa, dpi=150)
    plt.close(fig2)
    print(f"Saved: {out_dfa}")


if __name__ == "__main__":
    main()
