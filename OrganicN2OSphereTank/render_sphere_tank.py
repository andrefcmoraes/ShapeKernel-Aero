#!/usr/bin/env python3
"""
High-Resolution Aerospace Renderer for the Al6061 Spherical N2O Tank (Geodesic Isogrid).
Produces:
  1. N2OSphereTank_Complete_Assembly.png (4-panel: Isometric Full Tank + 3x 1/2" BSP Hardware,
     Longitudinal Cutaway X-Z showing 45° Self-Supporting Ogive + Anti-Vortex Baffle + all 3 Ports,
     Isolated Monolithic Al6061 Tank showing Frequency-4 Geodesic Isogrid & 6x M6 Skirt, and
     Internal N2O Propellant Fluid Core with all 3 unobstructed 1/2" BSP ports).
  2. N2OSphereTank_CrossSections.png (3 horizontal transverse X-Y slices: Equator Isogrid,
     Lower QD Fill Port Z=-46 mm, and 6-Point M6 Mounting Skirt Flange Z=-88 mm).
"""

import os
import sys
import struct
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection


def load_binary_stl(path: str) -> np.ndarray:
    with open(path, "rb") as f:
        f.seek(80)
        n_tris = struct.unpack("<I", f.read(4))[0]
        dt = np.dtype([
            ("normal", "<f4", (3,)),
            ("v0", "<f4", (3,)),
            ("v1", "<f4", (3,)),
            ("v2", "<f4", (3,)),
            ("attr", "<u2"),
        ])
        data = np.fromfile(f, dtype=dt, count=n_tris)
    tris = np.empty((len(data), 3, 3), dtype=np.float32)
    tris[:, 0, :] = data["v0"]
    tris[:, 1, :] = data["v1"]
    tris[:, 2, :] = data["v2"]
    return tris


def clip_tris_plane(tris: np.ndarray, axis: int, val: float, keep_greater: bool = True) -> np.ndarray:
    cent = tris.mean(axis=1)[:, axis]
    mask = cent >= val if keep_greater else cent <= val
    return tris[mask]


def clip_tris_z_range(tris: np.ndarray, z_min: float, z_max: float) -> np.ndarray:
    cz = tris.mean(axis=1)[:, 2]
    return tris[(cz >= z_min) & (cz <= z_max)]


def rotation_matrix(azim_deg: float, elev_deg: float) -> np.ndarray:
    az = np.deg2rad(azim_deg)
    el = np.deg2rad(elev_deg)
    view = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)], dtype=np.float32)
    up_world = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    right = np.cross(up_world, view)
    n_r = np.linalg.norm(right)
    right = np.array([1.0, 0.0, 0.0], dtype=np.float32) if n_r < 1e-6 else right / n_r
    up = np.cross(view, right)
    up /= np.linalg.norm(up)
    return np.vstack([right, up, view])


def render_panel(ax, parts, azim_deg: float, elev_deg: float, title: str, subtitle: str, pad: float = 0.56):
    R = rotation_matrix(azim_deg, elev_deg)
    light1 = np.array([0.45, 0.55, 0.70], dtype=np.float32); light1 /= np.linalg.norm(light1)
    light2 = np.array([-0.60, 0.25, 0.50], dtype=np.float32); light2 /= np.linalg.norm(light2)
    light_rim = np.array([0.0, -0.75, 0.35], dtype=np.float32); light_rim /= np.linalg.norm(light_rim)

    all_polys, all_depths, all_colors = [], [], []
    for tris, base_rgb, shininess, spec_k, allow_cull in parts:
        if len(tris) == 0:
            continue
        pts_cam = tris @ R.T
        e1 = pts_cam[:, 1, :] - pts_cam[:, 0, :]
        e2 = pts_cam[:, 2, :] - pts_cam[:, 0, :]
        normals = np.cross(e1, e2)
        n_len = np.linalg.norm(normals, axis=1, keepdims=True)
        valid = (n_len[:, 0] > 1e-10)
        pts_cam = pts_cam[valid]
        normals = normals[valid] / n_len[valid]

        if allow_cull:
            front = normals[:, 2] > -0.02
            pts_cam = pts_cam[front]
            normals = normals[front]
        else:
            flip = normals[:, 2] < 0
            normals[flip] *= -1.0

        if len(pts_cam) == 0:
            continue

        ndotl1 = np.clip(normals @ light1, 0.0, 1.0)
        ndotl2 = np.clip(normals @ light2, 0.0, 1.0)
        ndotrim = np.clip(normals @ light_rim, 0.0, 1.0)
        h1 = light1 + np.array([0.0, 0.0, 1.0], dtype=np.float32); h1 /= np.linalg.norm(h1)
        spec = np.power(np.clip(normals @ h1, 0.0, 1.0), shininess) * spec_k

        intensity = 0.24 + 0.62 * ndotl1 + 0.22 * ndotl2 + 0.12 * ndotrim
        rgb = np.clip(np.array(base_rgb, dtype=np.float32)[None, :] * intensity[:, None] + spec[:, None], 0.0, 1.0)

        all_polys.append(pts_cam[:, :, :2])
        all_depths.append(pts_cam[:, :, 2].mean(axis=1))
        all_colors.append(rgb)

    if not all_polys:
        return

    polys = np.concatenate(all_polys, axis=0)
    depths = np.concatenate(all_depths, axis=0)
    colors = np.concatenate(all_colors, axis=0)
    order = np.argsort(depths)

    coll = PolyCollection(polys[order], facecolors=colors[order], edgecolors=colors[order], linewidths=0.08, antialiaseds=False)
    ax.add_collection(coll)

    xmin, ymin = polys.min(axis=(0, 1))
    xmax, ymax = polys.max(axis=(0, 1))
    cx, cy = 0.5 * (xmin + xmax), 0.5 * (ymin + ymax)
    span = max(xmax - xmin, ymax - ymin) * pad
    ax.set_xlim(cx - span, cx + span)
    ax.set_ylim(cy - span * 0.94, cy + span * 1.02)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    ax.set_title(f"{title}\n{subtitle}", color="#eef3ff", fontsize=11.0, fontweight="bold", pad=10, linespacing=1.35)


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    out_stl = os.path.join(base_dir, "bin", "Release", "net9.0", "Output_STL")
    if len(sys.argv) > 1:
        out_stl = sys.argv[1]

    tank  = load_binary_stl(os.path.join(out_stl, "N2OSphereTank_Al6061_Isogrid.stl"))
    fluid = load_binary_stl(os.path.join(out_stl, "N2OSphereTank_FluidCore_N2O.stl"))
    fit   = load_binary_stl(os.path.join(out_stl, "N2OSphereTank_Fittings_Ref.stl"))

    print(f"Loaded triangles: Tank={len(tank):,}, Fluid={len(fluid):,}, Fittings={len(fit):,}")

    # Consistent aerospace hardware palette
    COL_AL6061 = (0.76, 0.80, 0.85)  # Machined/L-PBF Aluminum 6061 silver-titanium
    COL_FIT    = (0.22, 0.48, 0.86)  # Anodized aerospace blue solenoid / QD / BSP fittings
    COL_N2O    = (0.08, 0.86, 0.95)  # Cryo-cyan N2O propellant core

    tank_cut  = clip_tris_plane(tank,  axis=1, val=0.0, keep_greater=True)
    fluid_cut = clip_tris_plane(fluid, axis=1, val=0.0, keep_greater=True)

    # 1. 4-Panel Complete Aerospace Showcase
    fig, axes = plt.subplots(2, 2, figsize=(16.5, 13.0), dpi=150, facecolor="#0b132b")
    for ax in axes.flat:
        ax.set_facecolor("#0b132b")

    fig.suptitle(
        "Tanque Esférico de N₂O Alta Pressão (Al6061 L-PBF) · Isogrid Geodésico F4 + 3× 1/2\" BSP + Saia 6× M6",
        color="#ffffff",
        fontsize=14.4,
        fontweight="bold",
        y=0.968,
    )

    print("Rendering Panel 1 (Isometric Full Assembly with Solenoid, Motor Feed & QD)...")
    render_panel(
        axes[0, 0],
        [(tank, COL_AL6061, 28.0, 0.26, True), (fit, COL_FIT, 26.0, 0.24, True)],
        azim_deg=-35.0, elev_deg=20.0,
        title="1. Conjunto Completo Montado (Isométrica)",
        subtitle="Solenóide Alívio (+Z) + Quick Disconnect (+X) + Saída Motor (-Z) + Saia 6× M6",
    )

    print("Rendering Panel 2 (Longitudinal Section X-Z — 45° Ogive + Anti-Vortex + All 3 BSP Ports)...")
    render_panel(
        axes[0, 1],
        [(tank_cut, COL_AL6061, 24.0, 0.20, False), (fit, COL_FIT, 24.0, 0.22, True)],
        azim_deg=-90.0, elev_deg=3.0,
        title="2. Corte Longitudinal X-Z (Interior Autoportante L-PBF)",
        subtitle="Ogiva polar 45° (zero suporte interno) + Defletor anti-vórtice + 3× G 1/2\" BSP",
    )

    print("Rendering Panel 3 (Isolated Monolithic Al6061 Tank — Geodesic Isogrid + Trabecular Skirt)...")
    render_panel(
        axes[1, 0],
        [(tank, COL_AL6061, 28.0, 0.26, True)],
        azim_deg=-125.0, elev_deg=22.0,
        title="3. Tanque Monolítico Al6061 Isolado (Isogrid Geodésico F4)",
        subtitle="320 triângulos equiláteros simétricos + Casca 3,2 mm (MEOP 75 bar) + Pórtico QD",
    )

    print("Rendering Panel 4 (Internal N2O Propellant Fluid Core — 3 Unobstructed 1/2\" BSP Paths)...")
    render_panel(
        axes[1, 1],
        [(fluid, COL_N2O, 28.0, 0.26, True), (fit, COL_FIT, 24.0, 0.22, True)],
        azim_deg=-35.0, elev_deg=18.0,
        title="4. Núcleo Interno de Propelente N₂O (~1,83 L · 3 Portas Livres)",
        subtitle="Alívio superior (+Z), abastecimento QD em gota 45° (+X) e alimentação motor (-Z)",
    )

    plt.subplots_adjust(left=0.02, right=0.98, top=0.875, bottom=0.02, wspace=0.06, hspace=0.16)
    out_png = os.path.join(base_dir, "N2OSphereTank_Complete_Assembly.png")
    fig.savefig(out_png, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved main assembly image: {out_png}")

    # 2. 3-Panel Transverse Cross-Sections (X-Y planes at Equator, QD Fill Port, and Mounting Skirt)
    print("Rendering Transverse X-Y Cross-Sections...")
    sec_eq    = clip_tris_z_range(tank, -12.0,  2.0)
    sec_qd    = clip_tris_z_range(tank, -60.0, -45.5)
    sec_qd_f  = clip_tris_z_range(fit,  -60.0, -45.5)
    sec_skirt = clip_tris_z_range(tank, -90.0, -76.0)

    fig2, axes2 = plt.subplots(1, 3, figsize=(17.0, 6.2), dpi=150, facecolor="#0b132b")
    for ax in axes2.flat:
        ax.set_facecolor("#0b132b")

    fig2.suptitle(
        "Cortes Transversais (X-Y) — Parede Isogrid, Pórtico Quick Disconnect & Saia de Fixação 6× M6",
        color="#ffffff",
        fontsize=13.8,
        fontweight="bold",
        y=0.96,
    )

    render_panel(
        axes2[0], [(sec_eq, COL_AL6061, 24.0, 0.20, False)],
        azim_deg=-90.0, elev_deg=88.5,
        title="A-A · Equador (Z = 0 mm)",
        subtitle="Casca 3,2 mm + Nervuras Isogrid Geodésicas",
        pad=0.58,
    )
    render_panel(
        axes2[1], [(sec_qd, COL_AL6061, 24.0, 0.20, False), (sec_qd_f, COL_FIT, 24.0, 0.22, False)],
        azim_deg=-90.0, elev_deg=88.5,
        title="B-B · Entrada QD (Z = -46 mm)",
        subtitle="Conexão 1/2\" BSP livre entre os braços da saia",
        pad=0.58,
    )
    render_panel(
        axes2[2], [(sec_skirt, COL_AL6061, 24.0, 0.20, False)],
        azim_deg=-90.0, elev_deg=88.5,
        title="C-C · Flange de Fixação (Z = -88 mm)",
        subtitle="BCD Ø 172 mm · 6× M6 + Defletor anti-vórtice",
        pad=0.58,
    )

    plt.subplots_adjust(left=0.02, right=0.98, top=0.82, bottom=0.02, wspace=0.05)
    out_sec = os.path.join(base_dir, "N2OSphereTank_CrossSections.png")
    fig2.savefig(out_sec, dpi=150, facecolor=fig2.get_facecolor())
    plt.close(fig2)
    print(f"Saved cross-sections image: {out_sec}")


if __name__ == "__main__":
    main()
