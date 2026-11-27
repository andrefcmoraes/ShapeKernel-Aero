#!/usr/bin/env python3
"""
High-Resolution Dark-Aerospace Showcase Renderer for ShapeKernel Lattices & Orthogrids:
  1. ShapeKernel_TPMS_Sheet_vs_Skeletal.png — 2x5 (10-panel) matrix comparing ALL 5 TPMS families
     (Gyroid, Schwarz-P, Diamond, Split-P, Lidinoid) in Sheet-Based (top) vs Skeletal-Based (bottom)!
  2. ShapeKernel_Orthogrids.png — 2-panel showcase of Aerospace 90° Cylindrical Orthogrid (with cutaway)
     and 90° Planar Orthogrid Structural Bulkhead!
"""

import os
import sys
import struct
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR  = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE_DIR, "bin", "Release", "net9.0", "Output_STL")


def load_stl(path: str):
    with open(path, "rb") as f:
        f.seek(80)
        n = struct.unpack("<I", f.read(4))[0]
        dt = np.dtype([("n", "<f4", 3), ("v0", "<f4", 3), ("v1", "<f4", 3), ("v2", "<f4", 3), ("a", "<u2")])
        d = np.fromfile(f, dtype=dt, count=n)
    tris = np.empty((len(d), 3, 3), dtype=np.float32)
    tris[:, 0], tris[:, 1], tris[:, 2] = d["v0"], d["v1"], d["v2"]
    return tris, os.path.getsize(path) / 1048576.0


def clip_tris_plane(tris: np.ndarray, axis: int, val: float, keep_greater: bool = True) -> np.ndarray:
    if len(tris) == 0:
        return tris
    d = (tris[:, :, axis] - val) if keep_greater else (val - tris[:, :, axis])
    inside = d >= 0.0
    n_in = inside.sum(axis=1)
    chunks = []
    m3 = (n_in == 3)
    if np.any(m3):
        chunks.append(tris[m3])
    m1 = (n_in == 1)
    if np.any(m1):
        t1, d1, in1 = tris[m1], d[m1], inside[m1]
        i0 = np.argmax(in1, axis=1); i1 = (i0 + 1) % 3; i2 = (i0 + 2) % 3
        idx = np.arange(len(t1))
        v0, v1, v2 = t1[idx, i0], t1[idx, i1], t1[idx, i2]
        a0, a1, a2 = d1[idx, i0], d1[idx, i1], d1[idx, i2]
        p01 = v0 + (a0 / (a0 - a1))[:, None] * (v1 - v0)
        p02 = v0 + (a0 / (a0 - a2))[:, None] * (v2 - v0)
        chunks.append(np.stack([v0, p01, p02], axis=1))
    m2 = (n_in == 2)
    if np.any(m2):
        t2, d2, in2 = tris[m2], d[m2], inside[m2]
        i2 = np.argmin(in2, axis=1); i0 = (i2 + 1) % 3; i1 = (i2 + 2) % 3
        idx = np.arange(len(t2))
        v0, v1, v2 = t2[idx, i0], t2[idx, i1], t2[idx, i2]
        a0, a1, a2 = d2[idx, i0], d2[idx, i1], d2[idx, i2]
        p02 = v0 + (a0 / (a0 - a2))[:, None] * (v2 - v0)
        p12 = v1 + (a1 / (a1 - a2))[:, None] * (v2 - v1)
        chunks.append(np.stack([v0, v1, p12], axis=1))
        chunks.append(np.stack([v0, p12, p02], axis=1))
    return np.concatenate(chunks, axis=0).astype(np.float32) if chunks else np.empty((0, 3, 3), dtype=np.float32)


def rot_matrix(azim_deg: float, elev_deg: float) -> np.ndarray:
    az, el = np.deg2rad(azim_deg), np.deg2rad(elev_deg)
    view = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)], dtype=np.float32)
    up_w = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    right = np.cross(up_w, view); right /= np.linalg.norm(right)
    up = np.cross(view, right); up /= np.linalg.norm(up)
    return np.vstack([right, up, view])


def render_mesh(ax, tris, rgb, azim=-36.0, elev=26.0, title="", subtitle="", cull=True):
    R = rot_matrix(azim, elev)
    l1 = np.array([0.45, 0.55, 0.70], dtype=np.float32); l1 /= np.linalg.norm(l1)
    l2 = np.array([-0.60, 0.25, 0.50], dtype=np.float32); l2 /= np.linalg.norm(l2)
    lr = np.array([0.0, -0.75, 0.35], dtype=np.float32); lr /= np.linalg.norm(lr)

    pts = tris @ R.T
    n = np.cross(pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0])
    nl = np.linalg.norm(n, axis=1, keepdims=True)
    ok = nl[:, 0] > 1e-10
    pts, n = pts[ok], n[ok] / nl[ok]

    if cull:
        f = n[:, 2] > -0.02
        pts, n = pts[f], n[f]
    else:
        n[n[:, 2] < 0] *= -1.0

    nd1 = np.clip(n @ l1, 0.0, 1.0)
    nd2 = np.clip(n @ l2, 0.0, 1.0)
    ndr = np.clip(n @ lr, 0.0, 1.0)
    h1 = l1 + np.array([0.0, 0.0, 1.0], dtype=np.float32); h1 /= np.linalg.norm(h1)
    spec = np.power(np.clip(n @ h1, 0.0, 1.0), 28.0) * 0.26
    inten = 0.22 + 0.64 * nd1 + 0.22 * nd2 + 0.14 * ndr
    cols = np.clip(np.array(rgb, dtype=np.float32)[None, :] * inten[:, None] + spec[:, None], 0.0, 1.0)

    order = np.argsort(pts[:, :, 2].mean(axis=1))
    ax.add_collection(PolyCollection(pts[order, :, :2], facecolors=cols[order], edgecolors=cols[order], linewidths=0.06, antialiaseds=False))
    mn, mx = pts[:, :, :2].min(axis=(0, 1)), pts[:, :, :2].max(axis=(0, 1))
    cx, cy = 0.5 * (mn[0] + mx[0]), 0.5 * (mn[1] + mx[1])
    span = max(mx[0] - mn[0], mx[1] - mn[1]) * 0.56
    ax.set_xlim(cx - span, cx + span); ax.set_ylim(cy - span, cy + span)
    ax.set_aspect("equal", adjustable="box"); ax.axis("off")
    ax.set_title(f"{title}\n{subtitle}", color="#eef3ff", fontsize=10.4, fontweight="bold", pad=7, linespacing=1.3)


def main():
    families = [
        ("Gyroid",   "Gyroid",               (0.32, 0.84, 0.88), (0.86, 0.62, 0.44)),
        ("SchwarzP", "Schwarz-P (Primitive)", (0.42, 0.78, 0.94), (0.88, 0.72, 0.48)),
        ("Diamond",  "Diamond (Schwarz-D)",  (0.38, 0.86, 0.68), (0.82, 0.58, 0.64)),
        ("SplitP",   "Split-P",              (0.58, 0.76, 0.96), (0.90, 0.66, 0.54)),
        ("Lidinoid", "Lidinoid",             (0.76, 0.68, 0.94), (0.84, 0.76, 0.54)),
    ]

    # 1. 2x5 TPMS Sheet-Based vs Skeletal-Based Matrix
    fig, axes = plt.subplots(2, 5, figsize=(21.0, 9.6), dpi=150, facecolor="#0b132b")
    for ax in axes.flat:
        ax.set_facecolor("#0b132b")
    fig.suptitle(
        "ShapeKernel v2.0 · Biblioteca TPMS Completa (Normalização Exata ||∇f||) — Sheet-Based (Topo) × Skeletal-Based (Base)",
        color="#ffffff", fontsize=14.8, fontweight="bold", y=0.965,
    )

    for col, (tag, label, c_sheet, c_skel) in enumerate(families):
        t_sh, mb_sh = load_stl(os.path.join(OUT_DIR, f"TPMS_{tag}_Sheet.stl"))
        t_sk, mb_sk = load_stl(os.path.join(OUT_DIR, f"TPMS_{tag}_Skeletal.stl"))
        render_mesh(axes[0, col], t_sh, c_sheet, azim=-36, elev=26,
                    title=f"{label} — Sheet-Based",
                    subtitle=f"Parede 1,45 mm · {len(t_sh):,} tris · {mb_sh:.2f} MB")
        render_mesh(axes[1, col], t_sk, c_skel, azim=-36, elev=26,
                    title=f"{label} — Skeletal-Based",
                    subtitle=f"Rede sólida ~36% · {len(t_sk):,} tris · {mb_sk:.2f} MB")

    plt.subplots_adjust(left=0.015, right=0.985, top=0.87, bottom=0.02, wspace=0.04, hspace=0.18)
    p_tpms = os.path.join(BASE_DIR, "ShapeKernel_TPMS_Sheet_vs_Skeletal.png")
    fig.savefig(p_tpms, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved: {p_tpms}")

    # 2. 3-Panel Aerospace Orthogrids Showcase (Cylindrical Iso, Cylindrical Cutaway, Planar Bulkhead)
    t_cyl, mb_cyl = load_stl(os.path.join(OUT_DIR, "Ortho_Cylindrical_90deg.stl"))
    t_pln, mb_pln = load_stl(os.path.join(OUT_DIR, "Ortho_Planar_Bulkhead.stl"))
    t_cyl_cut = clip_tris_plane(t_cyl, axis=1, val=0.0, keep_greater=True)

    fig2, axes2 = plt.subplots(1, 3, figsize=(18.5, 6.8), dpi=150, facecolor="#0b132b")
    for ax in axes2.flat:
        ax.set_facecolor("#0b132b")
    fig2.suptitle(
        "ShapeKernel v2.0 · Estruturas Aeroespaciais Orthogrid 90° (Longarinas 0° + Anéis 90° c/ Chanfro 45° DfAM)",
        color="#ffffff", fontsize=14.2, fontweight="bold", y=0.96,
    )
    render_mesh(axes2[0], t_cyl, (0.32, 0.84, 0.88), azim=-36, elev=22,
                title="1. Orthogrid Cilíndrico 90° (16 Longarinas × 6 Bays)",
                subtitle=f"Casca 1,4 mm + nervuras 2,8 mm · {len(t_cyl):,} tris ({mb_cyl:.2f} MB)")
    render_mesh(axes2[1], t_cyl_cut, (0.42, 0.78, 0.94), azim=-82, elev=14, cull=False,
                title="2. Corte Longitudinal X-Z (Chanfro 45° nos Anéis)",
                subtitle="100% autoportante L-PBF (+Z) + filetes internos nos bolsões")
    render_mesh(axes2[2], t_pln, (0.86, 0.62, 0.44), azim=-38, elev=34,
                title="3. Orthogrid Planar 90° (Antepara / Deck 5×5 Bays)",
                subtitle=f"Placa 68×68 mm + moldura perimetral · {len(t_pln):,} tris ({mb_pln:.2f} MB)")

    plt.subplots_adjust(left=0.015, right=0.985, top=0.84, bottom=0.02, wspace=0.04)
    p_ortho = os.path.join(BASE_DIR, "ShapeKernel_Orthogrids.png")
    fig2.savefig(p_ortho, dpi=150, facecolor=fig2.get_facecolor())
    plt.close(fig2)
    print(f"Saved: {p_ortho}")


if __name__ == "__main__":
    main()
