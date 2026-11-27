# ShapeKernel-Aero (`PicoGK.Aero` + `ShapeKernel v2.0`)

Industrial Computational Geometry & Aerospace Propulsion Kernel in **C# / .NET** built on top of **[PicoGK 2.4.0](https://github.com/leap71/PicoGK)** (OpenVDB), engineered for **L-PBF Metal 3D Printing**, watertight 2-manifold meshes (`Open/NM = 0/0`), adaptive **Garland-Heckbert QEM** mesh optimization (`-80%` to `-94%` STL size at `< 10 µm` RMS error), native **`.3MF`** export, and continuum **FEA** pressure verification.

---

## Architecture (3-Layer Stack)

```text
Your Application (OrganicN2OSphereTank, ShapeKernel.V2Showcase, ShapeKernel.Samples, ...)
       │  Single reference: <ProjectReference Include="..\ShapeKernel\ShapeKernel.csproj" />
       ▼
ShapeKernel v2.0  (Parametric Engineering Geometry & Exact ||∇d||=1 SDF Modules)
  • Frames (LocalFrame + twist-free Bishop Frames), ControlPointSpline, TangentialSpline
  • LineModulation & SurfaceModulation (Rao-bell profiles, helical flutes)
  • BaseCylinder, BasePipe, BasePipeSegment, BaseBox, BaseTorus, BaseOgiveSphere, BaseLattice
  • MeridianSdfGrid2D (parallel 15–35 µm Euclidean 2D SDF) & RocketChamberMeridian
  • DendriticSpiralCooling (3-stage 7→30→15 helical cooling + conformal exterior flutes)
  • SuperDracoFractalFlange (compact scalloped flange + 360° 3-gen binary diamond fractal tree)
  • DualFluidSolidBuilder (atomic Solid + CFD Fluid Core), ConformalToTeardropRunners,
    ImpingingNozzleArray (hyperbolic bellmouths), ORingSealGland (ISO 3601)
  • SpiralVoluteScroll (360° C-Scroll centrifugal volute), NacaIsogridWing, CylindricalIsogrid,
    BaseSphericalIsogrid (O(1) geodesic), BaseTpmsVolume (Gyroid, Schwarz-D, Schwarz-P), BaseBspPort
  • Zero-boilerplate launcher: Sh.Run(args, voxelMM, outDir => { ... })
       │
       ▼
PicoGK.Aero  (Customized Aerospace Extension directly inside namespace PicoGK)
  • In-memory Adaptive Garland-Heckbert QEM Decimation with Strict 2-Manifold Link Condition
  • Native compressed indexed .3MF export & sub-voxel OpenVDB speck sanitizer
  • Automated MeshAuditReport (Open/NM edges, Connected Shells, Euler χ, RMS µm, alloy mass)
  • 1-line Boolean clash audit (vA.fClashVolumeMM3(vB)) & ISO 228-1 BSP / L-PBF alloy presets
       │
       ▼
PicoGK 2.4.0  (C++/OpenVDB native voxelization, Booleans, Marching Cubes & OpenGL Viewer)
```

---

## Visual Benchmarks & Generated Hardware

### 1. Dendritic Spiral Thrust Chamber & Mated Bipropellant Injector Head (`ShapeKernel.V2Showcase`)
1:1 reconstruction of a 3-stage dendritic helical thrust chamber (`7 → 30 → 15` channels, aerodynamic teardrop rear collector, compact 5-ear pentagonal flange with 3-generation binary diamond fractal support) mated to a monolithic conformal-to-teardrop injector head — **0.16 mm voxel, `-89.9%` QEM (`11.04 MB` STL / `2.74 MB` `.3MF`, `RMS = 5.2 µm`, `Open/NM = 0/0`)**.

![Thrust Chamber & Injector 1:1 Comparison](docs/images/ShapeKernel_v2_ThrustChamber_1to1_Compare.png)

### 2. Turbomachinery, NACA 2412 Isogrid Wing & Cylindrical Isogrid O-Ring Vessel (`ShapeKernel.V2Showcase`)
Rutherford-class 360° C-Scroll spiral volute (+ positive CFD fluid core), swept `NACA 2412` wing with internal 60° triangular Isogrid & tubular spar, and symmetric 60° cylindrical Isogrid sleeve with dual ISO 3601 O-ring seal glands.

![Turbomachinery, NACA Wing & Cylindrical Isogrid](docs/images/ShapeKernel_v2_Turbo_Aero_Isogrid.png)

### 3. High-Pressure Spherical $\text{N}_2\text{O}$ Tank in Al6061-T6 (`OrganicN2OSphereTank`) + Continuum FEA
`1.833 L` (`1.22 kg` liquid $\text{N}_2\text{O}$ @ 85% fill), MEOP `75 bar`, Hydrostatic Proof `112.5 bar` (zero yielding, `SF = 1.42`), plastic burst `~292 bar`, Frequency-4 Geodesic Spherical Isogrid, 45° support-free north polar ogive, 4-vane anti-vortex baffle, `3× 1/2" BSP` ports (`+Z` Solenoid Vent, `-Z` Engine Feed, `+X` QD Fill), and monolithic `6× M6` trabecular skirt (`21.20 MB` STL / `5.39 MB` `.3MF`, `Open/NM = 0/0`, `Shells = 1`, `0.0000 mm³` collision).

![Spherical N2O Tank Assembly](docs/images/N2OSphereTank_Complete_Assembly.png)
![Spherical N2O Tank Cross-Sections](docs/images/N2OSphereTank_CrossSections.png)
![Axisymmetric Q4 Continuum FEA](docs/images/N2OSphereTank_FEA_Axisymmetric_Pressure.png)
![Full 3D H8 Continuum FEA](docs/images/N2OSphereTank_FEA_3D_Pressure_Launch.png)

### 4. Zero-Boilerplate `Sh.Run(...)` Samples — Organic Gyroid TPMS Vases (`ShapeKernel.Samples`)
Generated in ~40 lines of C# using `Sh.Run(...)`, `BasePipe`, `BaseTpmsVolume(TpmsType.Gyroid)`, and `SurfaceModulation.WithHelicalFlutes`.

![Gyroid Vase & ShapeKernel Samples](docs/images/ShapeKernel_Samples_GyroidVase.png)

### 5. Adaptive QEM STL Optimization (`StlQemOptimizer` & `PicoGK.Aero`)
Reduces OpenVDB STLs by **80%–94%** (and **95%–98%** in `.3MF`) with **< 10 µm RMS surface error** and mathematically guaranteed 2-manifold topology (`Open/NM = 0/0`, `Shells` preserved).

![Before & After QEM Visual Quality Comparison](docs/images/N2OSphereTank_QEM_BeforeAfter.png)

---

## Quick Start

### Prerequisites
- [.NET 9 or .NET 10 SDK](https://dotnet.microsoft.com/) (projects include `<RollForward>Major</RollForward>`)
- Optional (for Python FEA & PNG rendering): Python 3.10+ with `numpy`, `scipy`, `matplotlib`

### Build the Entire Solution
```powershell
dotnet build ShapeKernel-Aero.sln -c Release
```

### Run Any Included Project
```powershell
# 1. Zero-boilerplate Gyroid Vase & TPMS samples (pass --viewer to keep 3D window open)
dotnet run --project ShapeKernel.Samples -c Release -- 0.35

# 2. Propulsion Core (Thrust Chamber + Injector) & Turbomachinery / NACA Wing
dotnet run --project ShapeKernel.V2Showcase -c Release -- batch1 0.16 --exit
dotnet run --project ShapeKernel.V2Showcase -c Release -- batch2 0.28 --exit

# 3. Spherical Al6061 N2O Pressure Tank + Continuum FEA (Q4 Axisymmetric + 3D H8)
dotnet run --project OrganicN2OSphereTank -c Release -- 0.520 --exit
python OrganicN2OSphereTank/run_pressure_fea.py

# 4. Standalone CLI QEM Optimizer on any existing binary STL
dotnet run --project StlQemOptimizer -c Release -- input.stl output_opt.stl 0.025 0.05 --3mf
```

### Minimal New Project Example
```csharp
using System.IO;
using System.Numerics;
using PicoGK;
using ShapeKernel;

Sh.Run(args, fDefaultVoxelMM: 0.35f, outDir =>
{
    var fVase = new Frames(110f, LocalFrame.World, 96);
    var rVase = LineModulation.PiecewiseSmooth(
        (0.00f, 22f), (0.18f, 34f), (0.45f, 36.5f), (0.76f, 21.5f), (1.00f, 27f));

    using Voxels vShell  = new BasePipe(fVase, 10f, 15f).SetRadius(rVase.Add(-5.5f), rVase).voxConstruct();
    using Voxels vGyroid = new BaseTpmsVolume(TpmsType.Gyroid, 13.5f, 1.9f).voxConstructInside(vShell);
    using Voxels vBase   = new BaseCylinder(LocalFrame.World, 4.5f, 22.8f).voxConstruct();
    using Voxels vRim    = new BaseTorus(new LocalFrame(new Vector3(0, 0, 109.5f)), 24.5f, 2.8f).voxConstruct();

    using Voxels vVase   = Sh.voxUnion(vGyroid, vBase, vRim);
    Sh.ExportPart(vVase, Path.Combine(outDir, "Gyroid_Vase.stl"), AeroMaterial.AlSi10Mg);
});
```

---

## Repository Structure

| Folder | Description |
| :--- | :--- |
| `PicoGK.Aero/` | Custom aerospace extension in `namespace PicoGK` (QEM decimation, `.3MF`, continuity audit, clash audit, alloys, BSP specs) |
| `ShapeKernel/` | Parametric computational geometry kernel v2.0 (Frames, Splines, Modulations, BaseShapes, MeridianSdf2D, Dendritic Cooling, Fractal Flanges, Injectors, Spiral Volutes, NACA Isogrid Wings, TPMS) |
| `StlQemOptimizer/` | Standalone CLI QEM adaptive STL & `.3MF` optimizer |
| `ShapeKernel.V2Showcase/` | 1:1 Thrust Chamber + Injector Head + Spiral Volute + NACA 2412 Wing + Cylindrical Isogrid O-Ring benchmarks |
| `ShapeKernel.Samples/` | Minimal `Sh.Run(...)` Gyroid TPMS & fluted vase sample suite |
| `OrganicN2OSphereTank/` | Al6061 Geodesic Isogrid Spherical $\text{N}_2\text{O}$ Tank + Python Q4/3D H8 Continuum FEA solver |
| `docs/images/` | Rendered engineering & FEA verification plates |

## License
MIT License — see [LICENSE](LICENSE).
