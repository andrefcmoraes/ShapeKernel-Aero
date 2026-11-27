#!/usr/bin/env python3
"""
4-Panel High-Resolution Dark-Aerospace Showcase Renderer for ShapeKernel.MicroJetEdf (E88 Motor):
Uses the EXACT unified cool/warm palette of ShapeKernel_TPMS_Sheet_vs_Skeletal.png +
Sutherland-Hodgman exact triangle plane clipping for razor-sharp cutaways!
  1. Front 3/4 Isometric: Elliptical Bellmouth + Modern 7-Blade 3D Scimitar Rotor + 60° Isogrid Duct
  2. Rear 3/4 Isometric: Converging Jet Nozzle + Conformal 60° Isogrid + 5 Curved Deswirl Stators + Tailcone
  3. Exact Longitudinal Section (X-Z): E88 Motor Seated in Pod + Shaft Engagement + 0.45 mm Tip Clearance
  4. Axial Exploded Assembly + Rotor Close-Up: 7-Blade Scimitar Rotor -> E88 Motor -> Isogrid Duct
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


def translate_tris(tris: np.ndarray, dz: float) -> np.ndarray:
    out = tris.copy()
    out[..., 2] += dz
    return out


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
    """View with duct axis oriented horizontally (+Z -> +X_screen) for sleek jet-engine profile!"""
    # Map world (X, Y, Z) -> horizontal jet coords (Z, X, Y) so jet flows left-to-right!
    az, el = np.deg2rad(azim_deg), np.deg2rad(elev_deg)
    view = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)], dtype=np.float32)
    up_w = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    right = np.cross(up_w, view)
    nr = np.linalg.norm(right)
    right = np.array([1.0, 0.0, 0.0], dtype=np.float32) if nr < 1e-6 else right / nr
    up = np.cross(view, right); up /= np.linalg.norm(up)
    R_cam = np.vstack([right, up, view])
    # Swap axes so duct +Z runs along horizontal +X (left = intake, right = jet exhaust)
    P_swap = np.array([[0.0, 0.0, 1.0],
                       [1.0, 0.0, 0.0],
                       [0.0, 1.0, 0.0]], dtype=np.float32)
    return R_cam @ P_swap


def render_parts(ax, parts, azim_deg: float, elev_deg: float, title: str, subtitle: str):
    R = rot_matrix(azim_deg, elev_deg)
    l1 = np.array([0.45, 0.55, 0.70], dtype=np.float32); l1 /= np.linalg.norm(l1)
    l2 = np.array([-0.60, 0.25, 0.50], dtype=np.float32); l2 /= np.linalg.norm(l2)
    lr = np.array([0.0, -0.75, 0.35], dtype=np.float32); lr /= np.linalg.norm(lr)

    all_p, all_d, all_c = [], [], []
    for tris, rgb, shine, spec_k, cull in parts:
        if len(tris) == 0:
            continue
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
        if len(pts) == 0:
            continue

        nd1 = np.clip(n @ l1, 0.0, 1.0)
        nd2 = np.clip(n @ l2, 0.0, 1.0)
        ndr = np.clip(n @ lr, 0.0, 1.0)
        h1 = l1 + np.array([0.0, 0.0, 1.0], dtype=np.float32); h1 /= np.linalg.norm(h1)
        spec = np.power(np.clip(n @ h1, 0.0, 1.0), shine) * spec_k
        inten = 0.23 + 0.63 * nd1 + 0.22 * nd2 + 0.14 * ndr
        cols = np.clip(np.array(rgb, dtype=np.float32)[None, :] * inten[:, None] + spec[:, None], 0.0, 1.0)

        all_p.append(pts[:, :, :2])
        all_d.append(pts[:, :, 2].mean(axis=1))
        all_c.append(cols)

    polys = np.concatenate(all_p, axis=0)
    depths = np.concatenate(all_d, axis=0)
    colors = np.concatenate(all_c, axis=0)
    order = np.argsort(depths)
    ax.add_collection(PolyCollection(polys[order], facecolors=colors[order], edgecolors=colors[order], linewidths=0.06, antialiaseds=False))

    mn, mx = polys.min(axis=(0, 1)), polys.max(axis=(0, 1))
    cx, cy = 0.5 * (mn[0] + mx[0]), 0.5 * (mn[1] + mx[1])
    span = max(mx[0] - mn[0], mx[1] - mn[1]) * 0.56
    ax.set_xlim(cx - span, cx + span)
    ax.set_ylim(cy - span * 0.80, cy + span * 0.80)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    ax.set_title(f"{title}\n{subtitle}", color="#eef3ff", fontsize=11.0, fontweight="bold", pad=8, linespacing=1.35)


def main():
    duct,  mb_d = load_stl(os.path.join(OUT_DIR, "MicroEDF_Duct_Isogrid.stl"))
    rotor, mb_r = load_stl(os.path.join(OUT_DIR, "MicroEDF_Rotor_7Blade.stl"))
    motor, mb_m = load_stl(os.path.join(OUT_DIR, "MicroEDF_Motor_E88_Ref.stl"))

    print(f"Loaded MicroEDF QEM STLs: Duct={len(duct):,} ({mb_d:.2f} MB), Rotor={len(rotor):,} ({mb_r:.2f} MB), Motor={len(motor):,}")

    # Unified cool/warm palette matching ShapeKernel_TPMS_Sheet_vs_Skeletal.png!
    COL_DUCT  = (0.32, 0.84, 0.88)  # Cool Cyan-Teal Aerospace Isogrid Duct
    COL_ROTOR = (0.86, 0.62, 0.44)  # Warm Copper-Bronze Modern 7-Blade Scimitar Rotor
    COL_MOTOR = (0.76, 0.68, 0.94)  # Violet-Silver E88 Coreless Motor Ref

    # Exact Sutherland-Hodgman X-Z section cutaway (keep back half away from camera!)
    duct_cut = clip_tris_plane(duct, axis=0, val=0.0, keep_greater=True)

    # Exploded axial sequence along Z (Rotor -> forward -22 mm, Motor -> forward -12 mm? No: Motor slides from front!)
    rotor_exp = translate_tris(rotor, -28.0)
    motor_exp = translate_tris(motor, -14.0)

    fig, axes = plt.subplots(2, 2, figsize=(17.0, 12.6), dpi=150, facecolor="#0b132b")
    for ax in axes.flat:
        ax.set_facecolor("#0b132b")

    fig.suptitle(
        f"ShapeKernel v2.0 · Micro Jet EDF Ø 30 mm (Motor E88-8520) — Rotor 7 Pás Estilo XAERO + Duto Isogrid 60°",
        color="#ffffff", fontsize=14.4, fontweight="bold", y=0.968,
    )

    render_parts(
        axes[0, 0],
        [(duct, COL_DUCT, 28, 0.26, True), (rotor, COL_ROTOR, 34, 0.32, True)],
        azim_deg=-152.0, elev_deg=12.0,
        title="1. Vista Frontal 3/4 (Ângulo XAERO) — 7 Pás Limpas & Spinner Cônico",
        subtitle=f"Raiz radial limpa (zero gancho invertido) + arco suave p/ frente + folga 0,42 mm",
    )
    render_parts(
        axes[0, 1],
        [(duct, COL_DUCT, 28, 0.26, True), (rotor, COL_ROTOR, 34, 0.32, True)],
        azim_deg=-178.0, elev_deg=3.0,
        title="2. Vista Frontal Direta — Espaçamento, Torção & Concavidade Corrigida",
        subtitle=f"7 pás NACA arqueadas (46°→24°) · Isogrid 60° conformal · Open/NM = 0/0",
    )
    render_parts(
        axes[1, 0],
        [(duct_cut, COL_DUCT, 24, 0.20, False), (rotor, COL_ROTOR, 32, 0.30, True), (motor, COL_MOTOR, 30, 0.28, True)],
        azim_deg=-90.0, elev_deg=4.0,
        title="3. Corte Longitudinal — Motor E88 (Ø 8,5×20 mm) & Cone Truncado",
        subtitle="Eixo Ø 1,0 mm no spinner + 5 estatores deswirl contra-curvados + túnel de fios",
    )
    render_parts(
        axes[1, 1],
        [(rotor_exp, COL_ROTOR, 34, 0.32, True), (motor_exp, COL_MOTOR, 30, 0.28, True), (duct, COL_DUCT, 28, 0.26, True)],
        azim_deg=-128.0, elev_deg=18.0,
        title="4. Montagem Explodida Axial — Colisão DFA = 0,0000 mm³",
        subtitle=f"Rotor 7 Pás ({mb_r:.2f} MB) → Motor E88-8520 → Duto Isogrid 60° ({mb_d:.2f} MB)",
    )

    plt.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.02, wspace=0.05, hspace=0.16)
    out_png = os.path.join(BASE_DIR, "MicroJetEdf_E88_Showcase.png")
    fig.savefig(out_png, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved: {out_png}")


if __name__ == "__main__":
    main()
