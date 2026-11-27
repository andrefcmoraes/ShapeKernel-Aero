#!/usr/bin/env python3
"""
High-Resolution Dark-Aerospace Renderer for ShapeKernel.N2OOpener:
  1. N2OOpener_Complete_Assembly.png — 4-panel showcase (Isometric Isogrid 60°, Full X-Z Section,
     Lower Dual Neck Seals #1+#2 & Hollow Lance, Upper Hermetic Cap Seal #3 Below M22 Threads)
  2. N2OOpener_DFA_Assembly.png — 2-panel DFA top view & axial exploded assembly sequence
"""

import os
import sys
import struct
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection


def load_binary_stl(path: str):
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
    return tris, os.path.getsize(path) / 1048576.0


def transform_tris(tris: np.ndarray, translate=(0.0, 0.0, 0.0)) -> np.ndarray:
    out = tris.copy()
    out[..., 0] += translate[0]
    out[..., 1] += translate[1]
    out[..., 2] += translate[2]
    return out


def clip_tris_plane(tris: np.ndarray, axis: int, val: float, keep_greater: bool = True) -> np.ndarray:
    """Exact Sutherland-Hodgman triangle clipping against an axis-aligned plane (razor-sharp on QEM meshes!)."""
    if len(tris) == 0:
        return tris
    d = (tris[:, :, axis] - val) if keep_greater else (val - tris[:, :, axis])
    inside = d >= 0.0
    n_in = inside.sum(axis=1)

    out_chunks = []
    # Case 3: all 3 vertices inside -> keep intact
    m3 = (n_in == 3)
    if np.any(m3):
        out_chunks.append(tris[m3])

    # Case 1: 1 vertex inside, 2 outside -> 1 clipped triangle
    m1 = (n_in == 1)
    if np.any(m1):
        t1, d1, in1 = tris[m1], d[m1], inside[m1]
        i0 = np.argmax(in1, axis=1)
        i1 = (i0 + 1) % 3
        i2 = (i0 + 2) % 3
        idx = np.arange(len(t1))
        v0, v1, v2 = t1[idx, i0], t1[idx, i1], t1[idx, i2]
        a0, a1, a2 = d1[idx, i0], d1[idx, i1], d1[idx, i2]
        t01 = (a0 / (a0 - a1))[:, None]
        t02 = (a0 / (a0 - a2))[:, None]
        p01 = v0 + t01 * (v1 - v0)
        p02 = v0 + t02 * (v2 - v0)
        out_chunks.append(np.stack([v0, p01, p02], axis=1))

    # Case 2: 2 vertices inside, 1 outside -> 2 clipped triangles
    m2 = (n_in == 2)
    if np.any(m2):
        t2, d2, in2 = tris[m2], d[m2], inside[m2]
        i2 = np.argmin(in2, axis=1)  # single outside vertex
        i0 = (i2 + 1) % 3
        i1 = (i2 + 2) % 3
        idx = np.arange(len(t2))
        v0, v1, v2 = t2[idx, i0], t2[idx, i1], t2[idx, i2]
        a0, a1, a2 = d2[idx, i0], d2[idx, i1], d2[idx, i2]
        t02 = (a0 / (a0 - a2))[:, None]
        t12 = (a1 / (a1 - a2))[:, None]
        p02 = v0 + t02 * (v2 - v0)
        p12 = v1 + t12 * (v2 - v1)
        out_chunks.append(np.stack([v0, v1, p12], axis=1))
        out_chunks.append(np.stack([v0, p12, p02], axis=1))

    return np.concatenate(out_chunks, axis=0).astype(np.float32) if out_chunks else np.empty((0, 3, 3), dtype=np.float32)


def clip_tris_z_range(tris: np.ndarray, z_min: float, z_max: float) -> np.ndarray:
    return clip_tris_plane(clip_tris_plane(tris, axis=2, val=z_min, keep_greater=True), axis=2, val=z_max, keep_greater=False)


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


def render_panel(ax, parts, azim_deg: float, elev_deg: float, title: str, subtitle: str):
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
    span = max(xmax - xmin, ymax - ymin) * 0.56
    ax.set_xlim(cx - span, cx + span)
    ax.set_ylim(cy - span * 0.92, cy + span * 1.02)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    ax.set_title(f"{title}\n{subtitle}", color="#eef3ff", fontsize=11.0, fontweight="bold", pad=10, linespacing=1.35)


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    out_stl = sys.argv[1] if len(sys.argv) > 1 else os.path.join(base_dir, "bin", "Release", "net9.0", "Output_STL")

    body, mb_body   = load_binary_stl(os.path.join(out_stl, "N2OOpener_Body_Metal.stl"))
    cap, mb_cap     = load_binary_stl(os.path.join(out_stl, "N2OOpener_DriveCap_M22.stl"))
    seals, _        = load_binary_stl(os.path.join(out_stl, "N2OOpener_Seals_3xORings.stl"))
    cart, _         = load_binary_stl(os.path.join(out_stl, "N2OOpener_Cartridge8g_Ref.stl"))
    fluid, _        = load_binary_stl(os.path.join(out_stl, "N2OOpener_FluidCore_N2O.stl"))

    print(f"Loaded QEM STLs: Body={len(body):,} ({mb_body:.2f} MB), Cap={len(cap):,} ({mb_cap:.2f} MB), Seals={len(seals):,}, Cart={len(cart):,}, Fluid={len(fluid):,}")

    COL_METAL = (0.78, 0.72, 0.64)  # LEAP 71 aerospace metallic bronze-titanium
    COL_CAP   = (0.42, 0.48, 0.58)  # Anodized gunmetal M22 drive cap
    COL_SEAL  = (0.10, 0.88, 0.44)  # Vivid Viton FKM emerald-green 3x O-rings
    COL_CART  = (0.68, 0.80, 0.86)  # Brushed steel-blue 8g N2O cartridge
    COL_N2O   = (0.08, 0.86, 0.95)  # Cryo-cyan N2O gas core

    body_cut  = clip_tris_plane(body,  axis=1, val=0.0, keep_greater=True)
    cap_cut   = clip_tris_plane(cap,   axis=1, val=0.0, keep_greater=True)
    seals_cut = clip_tris_plane(seals, axis=1, val=0.0, keep_greater=True)

    body_low  = clip_tris_z_range(body_cut,  -1.0, 34.0)
    seals_low = clip_tris_z_range(seals_cut, 18.0, 30.0)
    cart_low  = clip_tris_z_range(clip_tris_plane(cart, axis=1, val=0.0, keep_greater=True), 19.0, 34.0)

    body_up   = clip_tris_z_range(body_cut,  72.0, 97.0)
    cap_up    = clip_tris_z_range(cap_cut,   78.0, 103.5)
    seals_up  = clip_tris_z_range(seals_cut, 78.0, 88.0)
    cart_up   = clip_tris_z_range(cart,      72.0, 88.0)

    # 1. 4-Panel Aerospace Showcase
    fig, axes = plt.subplots(2, 2, figsize=(16.5, 13.0), dpi=150, facecolor="#0b132b")
    for ax in axes.flat:
        ax.set_facecolor("#0b132b")

    fig.suptitle(
        f"ShapeKernel v2.0 · Abridor Hermético Isogrid 60° p/ Ampola N₂O 8g (QEM ≤ 10 µm · Body {mb_body:.2f} MB / Cap {mb_cap:.2f} MB)",
        color="#ffffff", fontsize=14.0, fontweight="bold", y=0.968,
    )

    render_panel(
        axes[0, 0],
        [(body, COL_METAL, 28.0, 0.26, True), (cap, COL_CAP, 26.0, 0.24, True)],
        azim_deg=-36.0, elev_deg=20.0,
        title="1. Vaso Hermético Isogrid 60° Simétrico (ShapeKernel v2.0)",
        subtitle=f"Casca 1,10 mm + 9×8 triângulos equiláteros ({len(body):,} tris QEM · 0/0 Open/NM)",
    )
    render_panel(
        axes[0, 1],
        [(body_cut, COL_METAL, 24.0, 0.20, False), (cap_cut, COL_CAP, 24.0, 0.20, False),
         (seals_cut, COL_SEAL, 28.0, 0.25, False), (cart, COL_CART, 30.0, 0.28, True)],
        azim_deg=-90.0, elev_deg=2.0,
        title="2. Corte Longitudinal X-Z — Tripla Vedação Hermética (Verde)",
        subtitle="AS568-010 (Face) + AS568-011 (Radial Pescoço) + AS568-017 (Tampa abaixo da rosca M22)",
    )
    render_panel(
        axes[1, 0],
        [(body_low, COL_METAL, 24.0, 0.20, False), (cart_low, COL_CART, 28.0, 0.24, False),
         (seals_low, COL_SEAL, 28.0, 0.25, False), (fluid, COL_N2O, 28.0, 0.25, True)],
        azim_deg=-90.0, elev_deg=5.0,
        title="3. Detalhe Inferior: Dupla Vedação de Pescoço & Lança Oca Biselada",
        subtitle="Vedação dupla antes da perfuração + canal transversal → Stub 1/4\" (6,35 mm)",
    )
    render_panel(
        axes[1, 1],
        [(body_up, COL_METAL, 24.0, 0.20, False), (cap_up, COL_CAP, 24.0, 0.20, False),
         (seals_up, COL_SEAL, 28.0, 0.25, False), (cart_up, COL_CART, 30.0, 0.28, True)],
        azim_deg=-90.0, elev_deg=5.0,
        title="4. Detalhe Superior: Vedação Hermética #3 (AS568-017) & Rosca M22×1,5",
        subtitle="Piloto liso Ø 19,44 mm veda em Ø 19,80 mm antes da rosca + berço hemisférico + Allen 8 mm",
    )

    plt.subplots_adjust(left=0.02, right=0.98, top=0.875, bottom=0.02, wspace=0.06, hspace=0.16)
    out_png = os.path.join(base_dir, "N2OOpener_Complete_Assembly.png")
    fig.savefig(out_png, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved: {out_png}")

    # 2. 2-Panel DFA Exploded View
    seal12 = clip_tris_z_range(seals, 18.0, 30.0)
    seal3  = clip_tris_z_range(seals, 78.0, 88.0)
    cart_exp  = transform_tris(cart,  translate=(0.0, 0.0, 34.0))
    seal3_exp = transform_tris(seal3, translate=(0.0, 0.0, 48.0))
    cap_exp   = transform_tris(cap,   translate=(0.0, 0.0, 56.0))

    fig2, axes2 = plt.subplots(1, 2, figsize=(15.5, 7.8), dpi=150, facecolor="#0b132b")
    for ax in axes2.flat:
        ax.set_facecolor("#0b132b")
    fig2.suptitle(
        "ShapeKernel v2.0 · Verificação DFA (Colisão = 0,0000 mm³) & Montagem Explodida (+Z)",
        color="#ffffff", fontsize=14.0, fontweight="bold", y=0.96,
    )
    render_panel(
        axes2[0],
        [(body, COL_METAL, 28.0, 0.26, True), (seal12, COL_SEAL, 28.0, 0.25, True)],
        azim_deg=-90.0, elev_deg=89.0,
        title="1. Vista Superior (+Z) — Cilindro Liso Ø 19,8 mm & O-Rings #1/#2",
        subtitle="Drop-in livre p/ ampola Ø 18,0 mm; O-ring #3 veda a tampa abaixo da rosca M22",
    )
    render_panel(
        axes2[1],
        [(body, COL_METAL, 28.0, 0.26, True), (cart_exp, COL_CART, 32.0, 0.30, True),
         (seal3_exp, COL_SEAL, 28.0, 0.25, True), (cap_exp, COL_CAP, 26.0, 0.24, True)],
        azim_deg=-35.0, elev_deg=18.0,
        title="2. Sequência Explodida de Montagem Hermética (-Z)",
        subtitle="Corpo Isogrid (+ O-Rings #1/#2) → Ampola N₂O 8g → O-Ring #3 → Tampa M22",
    )
    plt.subplots_adjust(left=0.02, right=0.98, top=0.84, bottom=0.02, wspace=0.05)
    out_dfa = os.path.join(base_dir, "N2OOpener_DFA_Assembly.png")
    fig2.savefig(out_dfa, dpi=150, facecolor=fig2.get_facecolor())
    plt.close(fig2)
    print(f"Saved: {out_dfa}")


if __name__ == "__main__":
    main()
