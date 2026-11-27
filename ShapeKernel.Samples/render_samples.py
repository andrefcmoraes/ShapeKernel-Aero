"""
4-Panel Engineering Showcase PNG of ShapeKernel.Samples (using Sh.Run(...) zero-boilerplate API!):
  1. Open Gyroid Lattice Vase (Isometric)
  2. Open Gyroid Lattice Vase (Longitudinal Cutaway X-Z — showing continuous TPMS walls!)
  3. Hybrid Watertight Liner + Exposed Gyroid Structural Jacket Vessel (Cutaway)
  4. Helical Fluted Organic Vase (SurfaceModulation.WithHelicalFlutes)
"""
import os, sys
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(BASE_DIR, "..", "ShapeKernel.V2Showcase")))
from render_v2_plates import load_stl, render_scene
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR  = os.path.join(BASE_DIR, "bin", "Release", "net9.0", "Output_STL")
SAVE_PNG = os.path.join(BASE_DIR, "ShapeKernel_Samples_GyroidVase.png")

def main():
    v1, mb1 = load_stl(os.path.join(OUT_DIR, "Sample_01_Gyroid_Vase.stl"))
    v2, mb2 = load_stl(os.path.join(OUT_DIR, "Sample_02_Hybrid_Gyroid_Vessel.stl"))
    v3, mb3 = load_stl(os.path.join(OUT_DIR, "Sample_03_Helical_Fluted_Vase.stl"))

    p1 = render_scene([(v1, (0.45, 0.86, 0.88), None, False)], W=780, H=780, elev=22, azim=35, swap_xz=False)
    p2 = render_scene([(v1, (0.45, 0.86, 0.88), lambda m: m[:, 1] >= 0.0, True)], W=780, H=780, elev=14, azim=-82, swap_xz=False)
    p3 = render_scene([(v2, (0.78, 0.84, 0.92), lambda m: m[:, 1] >= 0.0, True)], W=780, H=780, elev=16, azim=-72, swap_xz=False)
    p4 = render_scene([(v3, (0.86, 0.72, 0.56), None, False)], W=780, H=780, elev=20, azim=35, swap_xz=False)

    fig, axes = plt.subplots(2, 2, figsize=(15.5, 14.8), dpi=155, facecolor="#0b132b")
    fig.suptitle("ShapeKernel v2.0 · Amostras de Geração Rápida com Sh.Run(...) — Vaso Giroide TPMS",
                 color="#f0f4f8", fontsize=14.8, fontweight="bold", y=0.965)
    fig.text(0.5, 0.935, "Gerado em ~40 linhas C# usando apenas ShapeKernel · Otimização QEM nativa (≤ 25 µm) · Open/NM = 0/0 · Exportação .STL + .3MF",
             ha="center", color="#9fb3c8", fontsize=10.3)

    titles = [
        f"1. Vaso Orgânico em Estrutura Giroide (TPMS)\nBasePipe + BaseTpmsVolume(Gyroid) · {len(v1):,} tris · {mb1:.2f} MB STL",
        "2. Vaso Giroide — Corte Longitudinal (X-Z)\nParede contínua autoportante de superfície mínima (1,9 mm)",
        f"3. Vaso Híbrido (Liner Estanque + Jaqueta Giroide)\nCorte X-Z · {len(v2):,} tris · {mb2:.2f} MB STL (Al6061-T6)",
        f"4. Vaso Canelado Helicoidal (SurfaceModulation)\n18 canais helicoidais · {len(v3):,} tris · {mb3:.2f} MB STL (Ti6Al4V)",
    ]
    for ax, im, t in zip(axes.ravel(), [p1, p2, p3, p4], titles):
        ax.imshow(im); ax.set_title(t, color="#f0f4f8", fontsize=10.4, fontweight="bold", pad=8); ax.axis("off")

    fig.subplots_adjust(left=0.03, right=0.97, top=0.885, bottom=0.03, wspace=0.06, hspace=0.16)
    fig.savefig(SAVE_PNG, dpi=155, facecolor="#0b132b"); plt.close(fig)
    print(f"Saved: {SAVE_PNG}")

if __name__ == "__main__":
    main()
