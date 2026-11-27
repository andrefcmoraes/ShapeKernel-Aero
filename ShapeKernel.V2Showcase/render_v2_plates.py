"""
Renders two crisp 4-panel dark-aerospace PNG engineering plates during ShapeKernel v2.0 development:
  Plate 1 (ShapeKernel_v2_Propulsion_Core.png):
    1. Dendritic Spiral Thrust Chamber (External Isometric — Spiral Flutes + SuperDraco 3-Gen Fractal Flange)
    2. Thrust Chamber Cutaway (X-Z) + Positive Dendritic Fluid Core (6->36->18 Spiral Coolant + Hot-Gas)
    3. Monolithic Bipropellant Injector Head (External — 8-Ear Flange + Face O-Ring Groove + Stem)
    4. Injector Head Cutaway + Positive Conformal-to-Teardrop Fluid Core (45° Plenum + Bellmouth Impingers)
  Plate 2 (ShapeKernel_v2_Turbo_Aero_Isogrid.png):
    1. Rutherford-Class 360° C-Scroll Spiral Volute (Solid Casing)
    2. Spiral Volute Cutaway + Positive Expanding Fluid Core
    3. NACA 2412 Swept Wing (Open Upper Skin showing Internal 60° Isogrid + Tubular Spar!)
    4. Symmetric 60° Cylindrical Isogrid Pressure Sleeve (Cutaway showing Dual ISO 3601 O-Ring Glands!)
"""
import os, sys, struct, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR  = os.path.join(BASE_DIR, "bin", "Release", "net9.0", "Output_STL")

def load_stl(path):
    with open(path, "rb") as f:
        f.read(80); n = struct.unpack("<I", f.read(4))[0]
        dt = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        data = np.fromfile(f, dtype=dt, count=n)
    return data["v"].astype(np.float32), os.path.getsize(path) / 1048576.0

def render_scene(layers, W=780, H=780, elev=22, azim=35, swap_xz=False):
    """layers = list of (verts, color_rgb, cut_fn_or_None, two_sided_bool)"""
    el, az = math.radians(elev), math.radians(azim)
    cam = np.array([math.cos(el)*math.cos(az), math.cos(el)*math.sin(az), math.sin(el)], dtype=np.float32)
    right = np.array([-math.sin(az), math.cos(az), 0.0], dtype=np.float32)
    up = np.cross(cam, right)

    all_v, all_rgb, all_n = [], [], []
    for verts, col, cut_fn, two_sided in layers:
        v = verts.copy()
        if cut_fn is not None:
            mids = v.mean(axis=1)
            v = v[cut_fn(mids)]
        if len(v) == 0: continue
        if swap_xz:
            # Put X-axis vertical (+Z display) for horizontal-X Thrust Chamber & Injector!
            v = np.stack([v[:, :, 1], v[:, :, 2], v[:, :, 0]], axis=2)

        e1 = v[:, 1] - v[:, 0]; e2 = v[:, 2] - v[:, 0]
        nrm = np.cross(e1, e2)
        nl = np.linalg.norm(nrm, axis=1, keepdims=True)
        nrm = nrm / np.maximum(nl, 1e-12)
        facing = np.ones(len(v), dtype=bool) if two_sided else ((nrm @ cam) > -0.10)
        v, n = v[facing], nrm[facing]

        l1 = np.array([0.45, -0.55, 0.70], dtype=np.float32); l1 /= np.linalg.norm(l1)
        l2 = np.array([-0.60, 0.65, 0.45], dtype=np.float32); l2 /= np.linalg.norm(l2)
        h1 = l1 + cam; h1 /= np.linalg.norm(h1)
        d1 = np.abs(n @ l1) if two_sided else np.clip(n @ l1, 0.0, 1.0)
        d2 = np.abs(n @ l2) if two_sided else np.clip(n @ l2, 0.0, 1.0)
        sp = np.clip(np.abs(n @ h1) if two_sided else (n @ h1), 0.0, 1.0) ** 24.0
        sh = 0.16 + 0.68 * d1 + 0.22 * d2
        rgb = np.clip(np.stack([col[0]*sh + 0.26*sp, col[1]*sh + 0.28*sp, col[2]*sh + 0.34*sp], axis=1), 0.0, 1.0)
        all_v.append(v); all_rgb.append(rgb)

    V = np.concatenate(all_v, axis=0)
    RGB = np.concatenate(all_rgb, axis=0)

    pts_flat = V.reshape(-1, 3)
    ctr = 0.5 * (pts_flat.min(axis=0) + pts_flat.max(axis=0))
    P = V - ctr
    u, w, z = P @ right, P @ up, P @ cam
    half = max(float(np.abs(u).max()), float(np.abs(w).max())) * 1.12

    sx = (W - 1) / (2.0 * half)
    px = (u + half) * sx; py = (half - w) * sx
    x0, y0, z0 = px[:, 0], py[:, 0], z[:, 0]
    x1, y1, z1 = px[:, 1], py[:, 1], z[:, 1]
    x2, y2, z2 = px[:, 2], py[:, 2], z[:, 2]

    minx = np.clip(np.floor(np.minimum(np.minimum(x0, x1), x2)).astype(np.int32), 0, W - 1)
    maxx = np.clip(np.ceil (np.maximum(np.maximum(x0, x1), x2)).astype(np.int32), 0, W - 1)
    miny = np.clip(np.floor(np.minimum(np.minimum(y0, y1), y2)).astype(np.int32), 0, H - 1)
    maxy = np.clip(np.ceil (np.maximum(np.maximum(y0, y1), y2)).astype(np.int32), 0, H - 1)
    area_px = (maxx - minx + 1) * (maxy - miny + 1)

    zbuf = np.full((H, W), -1e9, dtype=np.float32)
    img  = np.full((H, W, 3), np.array([11/255, 19/255, 43/255], dtype=np.float32), dtype=np.float32)

    small = (area_px <= 16)
    if np.any(small):
        for a, b, c in [(1/3,1/3,1/3),(0.7,0.15,0.15),(0.15,0.7,0.15),(0.15,0.15,0.7),(0.45,0.45,0.1),(0.45,0.1,0.45),(0.1,0.45,0.45)]:
            ix = np.clip(np.round(a*x0[small] + b*x1[small] + c*x2[small]).astype(np.int32), 0, W - 1)
            iy = np.clip(np.round(a*y0[small] + b*y1[small] + c*y2[small]).astype(np.int32), 0, H - 1)
            iz = a*z0[small] + b*z1[small] + c*z2[small]
            ord_s = np.argsort(iz)
            flat = iy[ord_s] * W + ix[ord_s]
            zflat = zbuf.ravel()
            keep = iz[ord_s] > zflat[flat]
            if np.any(keep):
                fk = flat[keep]; zflat[fk] = iz[ord_s][keep]
                img.reshape(-1, 3)[fk] = RGB[small][ord_s][keep]

    for i in np.where(~small)[0]:
        ix0, ix1, iy0, iy1 = minx[i], maxx[i], miny[i], maxy[i]
        ax, ay, bx, by, cx, cy = x0[i], y0[i], x1[i], y1[i], x2[i], y2[i]
        denom = (by - cy)*(ax - cx) + (cx - bx)*(ay - cy)
        if abs(denom) < 1e-8: continue
        inv_d = 1.0 / denom
        gx = np.arange(ix0, ix1 + 1, dtype=np.float32)[None, :]
        gy = np.arange(iy0, iy1 + 1, dtype=np.float32)[:, None]
        w0 = ((by - cy)*(gx - cx) + (cx - bx)*(gy - cy)) * inv_d
        w1 = ((cy - ay)*(gx - cx) + (ax - cx)*(gy - cy)) * inv_d
        w2 = 1.0 - w0 - w1
        inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not np.any(inside): continue
        zp = w0*z0[i] + w1*z1[i] + w2*z2[i]
        sub_z = zbuf[iy0:iy1+1, ix0:ix1+1]
        upd = inside & (zp > sub_z)
        if np.any(upd):
            sub_z[upd] = zp[upd]
            img[iy0:iy1+1, ix0:ix1+1][upd] = RGB[i]
    return img

def render_plate1():
    v_tc_s, mb_tc = load_stl(os.path.join(OUT_DIR, "SK2_ThrustChamber_Solid.stl"))
    v_tc_f, _     = load_stl(os.path.join(OUT_DIR, "SK2_ThrustChamber_FluidCore.stl"))
    v_in_s, mb_in = load_stl(os.path.join(OUT_DIR, "SK2_InjectorHead_Solid.stl"))
    v_in_f, _     = load_stl(os.path.join(OUT_DIR, "SK2_InjectorHead_FluidCore.stl"))

    p1 = render_scene([(v_tc_s, (0.84, 0.76, 0.62), None, False)], elev=18, azim=38, swap_xz=True)
    p2 = render_scene([(v_tc_s, (0.78, 0.72, 0.60), lambda m: m[:, 1] >= 0.0, True),
                       (v_tc_f, (0.05, 0.85, 0.90), lambda m: m[:, 1] < 0.0, False)], elev=12, azim=-82, swap_xz=True)
    p3 = render_scene([(v_in_s, (0.86, 0.62, 0.44), None, False)], elev=26, azim=35, swap_xz=True)
    p4 = render_scene([(v_in_s, (0.80, 0.58, 0.42), lambda m: m[:, 1] >= 0.0, True),
                       (v_in_f, (0.10, 0.86, 0.92), None, False)], elev=14, azim=-82, swap_xz=True)

    fig, axes = plt.subplots(2, 2, figsize=(15.8, 15.0), dpi=155, facecolor="#0b132b")
    fig.suptitle("ShapeKernel v2.0 — Marco Visual #1: Câmara de Empuxo Dendrítica + Cabeçote Injetor Monolítico",
                 color="#f0f4f8", fontsize=14.8, fontweight="bold", y=0.965)
    fig.text(0.5, 0.935, "MeridianSdf2D + DendriticSpiralCooling (6→36→18) + SuperDracoFractalFlange + ConformalToTeardropRunners + DualFluidSolidBuilder",
             ha="center", color="#9fb3c8", fontsize=10.2)

    titles = [
        f"1. Câmara de Empuxo Regenerativa (Inconel 718 · {mb_tc:.2f} MB)\nCanais Externos Espirais + Suporte Fractal Diamante 3 Gerações (SuperDraco)",
        f"2. Corte X-Z + Núcleo Fluido Positivo CFD (Câmara)\nBifurcação Dendrítica 6→36→18 + Coletor Traseiro + Entrada Bellmouth",
        f"3. Cabeçote Injetor Bipropelente (CuCrZr · {mb_in:.2f} MB)\nFlange 8 Orelhas + Canal O-Ring Frontal ISO 3601 + Haste Oxidante",
        f"4. Corte X-Z + Núcleo Fluido Positivo (Injetor)\nLoft Superelipse Conformal→Gota 45° + 6 Micro-Bocais Impinging Bellmouth",
    ]
    for ax, im, t in zip(axes.ravel(), [p1, p2, p3, p4], titles):
        ax.imshow(im); ax.set_title(t, color="#f0f4f8", fontsize=10.2, fontweight="bold", pad=8); ax.axis("off")

    fig.subplots_adjust(left=0.03, right=0.97, top=0.885, bottom=0.03, wspace=0.06, hspace=0.16)
    out = os.path.join(BASE_DIR, "ShapeKernel_v2_Propulsion_Core.png")
    fig.savefig(out, dpi=155, facecolor="#0b132b"); plt.close(fig)
    print(f"Saved: {out}")

def render_plate2():
    v_vs, mb_v  = load_stl(os.path.join(OUT_DIR, "SK2_SpiralVolute_Solid.stl"))
    v_vf, _     = load_stl(os.path.join(OUT_DIR, "SK2_SpiralVolute_FluidCore.stl"))
    v_wg, mb_w  = load_stl(os.path.join(OUT_DIR, "SK2_Naca2412_IsogridWing.stl"))
    v_cy, mb_c  = load_stl(os.path.join(OUT_DIR, "SK2_CylindricalIsogrid_ORing.stl"))

    p1 = render_scene([(v_vs, (0.78, 0.84, 0.92), None, False)], elev=28, azim=35, swap_xz=False)
    p2 = render_scene([(v_vs, (0.74, 0.80, 0.88), lambda m: m[:, 2] <= 0.0, True),
                       (v_vf, (0.08, 0.86, 0.92), None, False)], elev=46, azim=25, swap_xz=False)
    p3 = render_scene([(v_wg, (0.72, 0.86, 0.84), None, False)], elev=42, azim=-40, swap_xz=False)
    p4 = render_scene([(v_cy, (0.80, 0.82, 0.88), lambda m: m[:, 1] >= 0.0, True)], elev=18, azim=-68, swap_xz=False)

    fig, axes = plt.subplots(2, 2, figsize=(15.8, 15.0), dpi=155, facecolor="#0b132b")
    fig.suptitle("ShapeKernel v2.0 — Marco Visual #2: Turbomáquina, Asa NACA Isogrid & Vaso Cilíndrico O-Ring",
                 color="#f0f4f8", fontsize=14.8, fontweight="bold", y=0.965)
    fig.text(0.5, 0.935, "SpiralVoluteScroll (Rutherford) + NacaIsogridWing (NACA 2412 + Isogrid 60°) + CylindricalIsogrid + ORingSealGland (ISO 3601)",
             ha="center", color="#9fb3c8", fontsize=10.2)

    titles = [
        f"1. Voluta Espiral C-Scroll 360° (Al6061 · {mb_v:.2f} MB)\nExpansão de Área Contínua + Difusor Tangencial (Ref. Rutherford)",
        f"2. Voluta em Corte Z=0 + Núcleo Fluido Positivo CFD\nOlho de Sucção + Caracol 360° + Língua Cutwater + Descarga",
        f"3. Asa NACA 2412 Enflechada (AlSi10Mg · {mb_w:.2f} MB)\nCorte Superior Exibindo Isogrid Triangular 60° + Longarina Tubular",
        f"4. Vaso Cilíndrico Isogrid 60° Simétrico (Ti6Al4V · {mb_c:.2f} MB)\nCorte Longitudinal com Duplo Canal de Vedação O-Ring ISO 3601",
    ]
    for ax, im, t in zip(axes.ravel(), [p1, p2, p3, p4], titles):
        ax.imshow(im); ax.set_title(t, color="#f0f4f8", fontsize=10.2, fontweight="bold", pad=8); ax.axis("off")

    fig.subplots_adjust(left=0.03, right=0.97, top=0.885, bottom=0.03, wspace=0.06, hspace=0.16)
    out = os.path.join(BASE_DIR, "ShapeKernel_v2_Turbo_Aero_Isogrid.png")
    fig.savefig(out, dpi=155, facecolor="#0b132b"); plt.close(fig)
    print(f"Saved: {out}")

if __name__ == "__main__":
    arg = sys.argv[1].lower() if len(sys.argv) > 1 else "all"
    if arg in ("all", "batch1"): render_plate1()
    if arg in ("all", "batch2"): render_plate2()
