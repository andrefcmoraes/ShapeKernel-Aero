# ShapeKernel-Aero (`PicoGK.Aero` + `ShapeKernel v2.1` — Noyron-Class CEM)

Industrial Computational Engineering Model (CEM) & Aerospace Propulsion Kernel in **C# / .NET** built on top of **[PicoGK 2.4.0](https://github.com/leap71/PicoGK)** (OpenVDB), engineered for **Physics-IN $\rightarrow$ Hardware-OUT synthesis**, **L-PBF/SLM Metal 3D Printing**, automated **DfAM Overhang & Min-Wall Physics Gating**, typed **`MatingInterface`** multi-part assemblies, watertight 2-manifold meshes (`Open/NM = 0/0`), adaptive **Garland-Heckbert QEM** (`-80%` to `-96%` STL size at `< 10 µm` RMS), native **`.3MF`** export, automated **$N \times N$ DFA clash audits**, and continuum **FEA**.

---

## Architecture (3-Layer Modular Stack — `ShapeKernel v2.1`)

```text
Your Application (ShapeKernel.V21NoyronDemo, ShapeKernel.WormGearDrive, ShapeKernel.HybridRocketChamber, ShapeKernel.MicroJetEdf, ...)
       │  Single reference: <ProjectReference Include="..\ShapeKernel\ShapeKernel.csproj" />
       ▼
ShapeKernel v2.1  (Modular Noyron-Class Computational Engineering Model)
  ├── Core/
  │     • FieldGraph (SdfField fluent operator algebra: |, &, -, ~, RoundUnion, SmoothUnion, PolarRepeatX/Z, Shell, AutoPhaseShift)
  │     • DfamPhysicsAuditor (automated L-PBF overhang >45° % audit, inward SDF min-wall probing, trapped-powder Shells==1 check)
  │     • AssemblyEngine (typed MatingInterface contracts, EngineeringAssembly N×N Boolean DFA matrix & unified Certification Report)
  │     • Frames, Splines, Modulations, BaseShapes, SdfOperators, MeridianSdfGrid2D, DualFluidSolidBuilder, Sh.Run/Sh.ExportPart
  ├── Lattices/
  │     • Full Analytic-Gradient TPMS Engine (Gyroid, Schwarz-P, Diamond, Split-P, Lidinoid — Sheet-Based & Skeletal-Based)
  │     • 90° Aerospace Orthogrids (Cylindrical, Planar, Conformal) & Spherical Isogrid, BaseFlange, BaseBspPort, BaseCoolingJacket
  ├── Propulsion/
  │     • PropulsionPhysics (RocketPropulsionSolver: Mission Thrust/Pc/Burn/Alloy -> Throat, Summerfield Rao Bell & Bartz Wall Sizing!)
  │     • HybridHeatSinkChamber (Draco C¹ convergent, Rao bell, Bartz Minkowski variable wall, full-length Mercator 60° Isogrid)
  │     • DendriticSpiralCooling (3-stage 7→30→15 helical cooling) & SuperDracoFractalFlange (3-gen binary diamond fractal tree)
  ├── Turbomachinery/
  │     • NacaAirfoilA08, BaseEdfRotor & BaseEdfStator (BEM + NACA a=0.8 cylindrical lofting per Guo & Zhou 2022) + MicroJetEdf
  │     • SpiralVoluteScroll (360° centrifugal pump volute) & NacaIsogridWing (swept wing + internal 60° Isogrid)
  └── Mechanics/
        • WormGearDrive (DIN 3975 / ISO 10828 Type ZA helical worm, kinematic-hobbed throated bronze wheel, output shaft & pedestals)
        • HermeticPressureComponents (HermeticORingGland, HelicalThreadOps, SymmetricTaperedCylindricalIsogrid, HermeticN2OOpener)
       │
       ▼
PicoGK.Aero  (Customized Aerospace Extension directly inside namespace PicoGK)
  • In-memory Adaptive Garland-Heckbert QEM Decimation with Strict 2-Manifold Link Condition
  • Native compressed indexed .3MF export & sub-voxel OpenVDB speck sanitizer
  • AeroGlassRenderer — C# Per-Pixel Phong + 14-Layer K-Buffer Optical/Frosted Glass & Opaque Studio Renderer (0% STL mesh lines!)
  • Automated MeshAuditReport (Open/NM edges, Connected Shells, Euler χ, RMS µm, alloy mass) & 1-line Boolean clash audit
       │
       ▼
PicoGK 2.4.0  (C++/OpenVDB native voxelization, Booleans, Marching Cubes & OpenGL Viewer)
```

---

## Visual Benchmarks & Generated Hardware

### 1. ShapeKernel v2.1 Noyron-Class Pipeline — 35 N @ 20 bar Physics-Synthesized Hybrid Thruster + Auto-Mated Injector (`ShapeKernel.V21NoyronDemo`)
End-to-end demonstration of `RocketPropulsionSolver` (mission thrust `35 N`, `Pc = 20 bar`, `2.5 s` burn, `SS 316L` $\rightarrow$ auto-sized throat Ø `4.09 mm`, Summerfield-safe Rao bell $\varepsilon = 4.90$, Bartz peak `7.93 MW/m²`, `0.80 → 2.80 mm` variable heat-sink wall), typed **`MatingInterface`** 1:1 coupling to a monolithic 6-bolt $\text{N}_2\text{O}$ teardrop injector head built via fluent **`SdfField`** operator algebra, certified by **`DfamPhysicsAuditor`** and **`EngineeringAssembly`** — **`0.140 mm` voxel, `Open/NM = 0/0`, `Shells = 1` on all 5 volumes, `3/3 DFA PASS: 0.0000 mm³` clash, `152.3 g` total SS 316L hardware (`88.0 g` chamber + `64.2 g` injector)**.

![ShapeKernel v2.1 Noyron Physics-to-Hardware Thruster System](docs/images/ShapeKernel_v21_Noyron_Thruster_System.png)

### 2. Parametric Industrial Worm & Single-Enveloping Worm-Gear Drive — DIN 3975 / ISO 10828 (`ShapeKernel.WormGearDrive`)
Fully parametric mechanical gear drive built via `WormGearDriveSpec` (`m_x`, `z_1`, `z_2`, `q`, `alpha_n`, RH/LH hand, backlash, keyways, bearing seats & pedestal dimensions): **DIN 3975 Type ZA cylindrical worm** (`m = 3.0 mm`, `z₁ = 1`, `z₂ = 24`, `24:1` self-locking ratio, $\gamma = 6.34^\circ$, `C = 49.50 mm`), **exact kinematically hobbed single-enveloping throated bronze worm wheel** (concave toroidal throat + 6 web lightening holes + DIN 6885 keyway), **keyed output shaft**, and **ribbed industrial baseplate with 2× wheel pillow-blocks & 2× arched worm bearing towers** — **`0.220 mm` voxel, `-90.9%` to `-96.0%` QEM (`RMS = 0.2–1.9 µm`, `Open/NM = 0/0`, `Shells = 1` on all 4 parts, `6/6 DFA PASS: 0.0000 mm³` clash at both `0°` and `180°` kinematic rotation!)**.

![Parametric Industrial Worm Gear Drive Showcase](docs/images/WormGearDrive_Assembly_Showcase.png)

### 2. Draco-Class Non-Regenerative Hybrid Rocket Chamber in SS 316L (`ShapeKernel.HybridRocketChamber`)
Compact SLM-optimized heat-sink hybrid rocket thrust chamber sized for **$\text{N}_2\text{O}$ @ `8.0 g/s` + Paraffin Wax** ($O/F = 7.0$, $P_c = 14.2\text{ bar}$, $F \approx 19.0\text{ N}$, $I_{\text{sp}} \approx 212\text{ s}$) built via `HybridHeatSinkChamber`: Ø `22.0 mm` bore (`56 mm` barrel for paraffin grain + pre/post-combustion), compact Draco-style $C^1$ rounded converging dome (`L = 15.0 mm`, `42.2° <= 45°`), shortened ~80% **Rao parabolic bell** (`L = 8.2 mm`, $\varepsilon = 5.79$, $\theta_n = 31.5^\circ \rightarrow \theta_e = 11.0^\circ$, zero sea-level flow separation), **Bartz heat-flux variable wall thickness** (`0.80 → 1.45 → 2.40 mm` throat heat-sink `→ 0.80 mm` exit via loop-free Minkowski outer envelope), **full-length low-profile Mercator conformal 60° Isogrid** (`9 × 11` rows, `1.10 → 0.65 mm` rib height wrapping seamlessly from fractal root to nozzle exit lip with 45° self-supporting hoop bevels), and **optimized 6-bolt scalloped SuperDraco fractal flange** (`6× M4`, BCD Ø `35.6 mm`, `4.0 mm` thick, `AS568-020` face O-ring) — **`0.120 mm` voxel, `-88.7%` QEM (`RMS = 2.1 µm`, `Open/NM = 0/0`, `Shells = 1`, `82.6 g` SS 316L, `0.0000 mm³` grain clash, `SF = 22.2× @ 20°C / 7.4× @ 700°C`)**.

![Draco-Class Hybrid Rocket Thrust Chamber SS 316L](docs/images/HybridN2OParaffin_Chamber_SS316L.png)
![Emerald Frosted Glass Cutaway with Opaque Paraffin Core](docs/images/HybridN2OParaffin_EmeraldFrosted_Cutaway.png)

### 3. Complete TPMS Library (Sheet-Based × Skeletal-Based) & 90° Orthogrids (`ShapeKernel.Samples`)
Exact analytic partial-derivative normalization ($d \approx f / \|\nabla f\|$) across **Gyroid**, **Schwarz-P**, **Diamond (Schwarz-D)**, **Split-P**, and **Lidinoid** in both **Sheet-Based** (uniform wall thickness separating two fluid domains) and **Skeletal-Based** (calibrated solid strut networks) topologies — paired with **90° Aerospace Orthogrids** (`CylindricalOrthogrid`, `PlanarOrthogrid`, and `ConformalOrthogridShell` with 45° self-supporting L-PBF hoop bevels). All 24 meshes verified `Open/NM = 0/0`.

![TPMS Library Sheet-Based vs Skeletal-Based](docs/images/ShapeKernel_TPMS_Sheet_vs_Skeletal.png)
![Aerospace 90° Orthogrids](docs/images/ShapeKernel_Orthogrids.png)
![12-Vase Collection — Orthogrids & Complete TPMS Sheet vs Skeletal](docs/images/ShapeKernel_Vase_Collection_12x.png)

### 4. Micro Jet EDF Ø 30 mm for E88 Coreless Motor (`ShapeKernel.MicroJetEdf`)
Compact Ø 30 mm Electric Ducted Fan built for E88 micro-drone motors (`E88-8520` default + `--716` preset for Ø 26 mm `E88-716`) implementing the **BEM + NACA $a = 0.8$ meanline** blade methodology from **[Guo & Zhou, *MDPI Aerospace* 2022, 9(5), 241](https://www.mdpi.com/2226-4310/9/5/241)**: exact 3D cylindrical stream-surface airfoil lofting (linear `13.5% → 8.0%` root-to-tip thickness taper, hyperbolic BEM pitch twist, 35% chord CG stacking, truncated conical spinner), 5 lofted NACA $a = 0.8$ deswirl stators, elliptical intake bellmouth, converging jet exhaust nozzle (`82%` FSA), central motor pod with rear wire tunnel, and conformal **60° Equilateral Aerospace Isogrid** outer shell — **`0.100 mm` voxel, `-92.0%` to `-93.1%` QEM (`RMS = 1.4–1.6 µm`, `Open/NM = 0/0`, `Shells = 1`, `10.98 g` PA12/Resin total, `0.0000 mm³` DFA clash, `0.40 mm` tip clearance)**.

![Micro Jet EDF E88 4-Panel Showcase](docs/images/MicroJetEdf_E88_Showcase.png)

### 5. Hermetic Isogrid 60° 8g $\text{N}_2\text{O}$ Cartridge Opener (`ShapeKernel.N2OOpener`)
1:1 parametric reconstruction built entirely on `ShapeKernel` (`HermeticN2OOpener`, `HermeticORingGland`, `HelicalThreadOps`, `SymmetricTaperedCylindricalIsogrid`) with 1/4" twin-ferrule compression stub, `9×8` symmetric 60° equilateral Isogrid pressure vessel, integral hollow beveled lance, **triple-redundant Viton O-ring sealing** (`AS568-010` face + `AS568-011` radial neck + `AS568-017` hermetic cap below `M22×1.5` threads), and sculpted 3-lobed drive cap — **`0.120 mm` voxel, `-92.6%` QEM `Metrological` (`RMS = 1.8 µm`, `9.31 MB` STL / `2.27 MB` `.3MF`, `Open/NM = 0/0`, `5/5 DFA checks PASS`, `0.0000 mm³` clash, `11.398 mm³` positive lance breach)**.

![Hermetic N2O Opener Complete Assembly](docs/images/N2OOpener_Complete_Assembly.png)
![Hermetic N2O Opener DFA Exploded Assembly](docs/images/N2OOpener_DFA_Assembly.png)

### 6. Dendritic Spiral Thrust Chamber & Mated Bipropellant Injector Head (`ShapeKernel.V2Showcase`)
1:1 reconstruction of a 3-stage dendritic helical thrust chamber (`7 → 30 → 15` channels, aerodynamic teardrop rear collector, compact 5-ear pentagonal flange with 3-generation binary diamond fractal support) mated to a monolithic conformal-to-teardrop injector head — **`0.16 mm` voxel, `-89.9%` QEM (`11.04 MB` STL / `2.74 MB` `.3MF`, `RMS = 5.2 µm`, `Open/NM = 0/0`)**.

![Thrust Chamber & Injector 1:1 Comparison](docs/images/ShapeKernel_v2_ThrustChamber_1to1_Compare.png)

### 7. Turbomachinery, NACA 2412 Isogrid Wing & Cylindrical Isogrid O-Ring Vessel (`ShapeKernel.V2Showcase`)
Rutherford-class 360° C-Scroll spiral volute (+ positive CFD fluid core), swept `NACA 2412` wing with internal 60° triangular Isogrid & tubular spar, and symmetric 60° cylindrical Isogrid sleeve with dual ISO 3601 O-ring seal glands.

![Turbomachinery, NACA Wing & Cylindrical Isogrid](docs/images/ShapeKernel_v2_Turbo_Aero_Isogrid.png)

### 8. High-Pressure Spherical $\text{N}_2\text{O}$ Tank in Al6061-T6 (`OrganicN2OSphereTank`) + Continuum FEA
`1.833 L` (`1.22 kg` liquid $\text{N}_2\text{O}$ @ 85% fill), MEOP `75 bar`, Hydrostatic Proof `112.5 bar` (zero yielding, `SF = 1.42`), plastic burst `~292 bar`, Frequency-4 Geodesic Spherical Isogrid, 45° support-free north polar ogive, 4-vane anti-vortex baffle, `3× 1/2" BSP` ports (`+Z` Solenoid Vent, `-Z` Engine Feed, `+X` QD Fill), and monolithic `6× M6` trabecular skirt (`21.20 MB` STL / `5.39 MB` `.3MF`, `Open/NM = 0/0`, `Shells = 1`, `0.0000 mm³` collision).

![Spherical N2O Tank Assembly](docs/images/N2OSphereTank_Complete_Assembly.png)
![Spherical N2O Tank Cross-Sections](docs/images/N2OSphereTank_CrossSections.png)
![Axisymmetric Q4 Continuum FEA](docs/images/N2OSphereTank_FEA_Axisymmetric_Pressure.png)
![Full 3D H8 Continuum FEA](docs/images/N2OSphereTank_FEA_3D_Pressure_Launch.png)

### 9. Zero-Boilerplate `Sh.Run(...)` Samples & Adaptive QEM Optimization (`StlQemOptimizer` & `PicoGK.Aero`)
Reduces OpenVDB STLs by **80%–96%** (and **95%–98%** in `.3MF`) with **< 10 µm RMS surface error** and mathematically guaranteed 2-manifold topology (`Open/NM = 0/0`, `Shells` preserved).

![Gyroid Vase & ShapeKernel Samples](docs/images/ShapeKernel_Samples_GyroidVase.png)
![Before & After QEM Visual Quality Comparison](docs/images/N2OSphereTank_QEM_BeforeAfter.png)

---

## Quick Start

### Prerequisites
- [.NET 9 or .NET 10 SDK](https://dotnet.microsoft.com/) (all projects include `<RollForward>Major</RollForward>`)
- Optional (for Python FEA & PNG rendering): Python 3.10+ with `numpy`, `scipy`, `matplotlib`

### Build the Entire Solution
```powershell
dotnet build ShapeKernel-Aero.sln -c Release
```

### Run Any Included Project
```powershell
# 0. ShapeKernel v2.1 Noyron Demo (Physics-IN -> 35N @ 20 bar Thruster + Auto-Mated Injector + DfAM & DFA!)
dotnet run --project ShapeKernel.V21NoyronDemo -c Release -- 0.140 --exit
python ShapeKernel.V21NoyronDemo/render_v21_noyron.py

# 0A. Parametric Industrial Worm & Single-Enveloping Worm-Gear Drive (DIN 3975, all CLI params editable!)
dotnet run --project ShapeKernel.WormGearDrive -c Release -- 0.220 --m 3.0 --z1 1 --z2 24 --q 9.0 --exit
python ShapeKernel.WormGearDrive/render_worm_drive.py

# 0B. Draco-Class Non-Regenerative SS 316L Hybrid Rocket Chamber (N2O 8 g/s + Paraffin, 0.80 mm SLM)
dotnet run --project ShapeKernel.HybridRocketChamber -c Release -- 0.120 --exit
python ShapeKernel.HybridRocketChamber/render_hybrid_chamber.py
python ShapeKernel.HybridRocketChamber/render_emerald_cutaway.py

# 1. Full 12-Vase Gallery (Orthogrids + Gyroid, Schwarz-P, Diamond, Split-P, Lidinoid Sheet & Skeletal)
dotnet run --project ShapeKernel.Samples -c Release -- 0.30 --vase-gallery --exit
python ShapeKernel.Samples/render_vase_gallery.py

# 2. Orthogrid & TPMS Unit-Cell Benchmarks (Sheet-Based vs Skeletal-Based)
dotnet run --project ShapeKernel.Samples -c Release -- 0.22 --lattices --exit
python ShapeKernel.Samples/render_lattices.py

# 3. Micro Jet EDF Ø 30 mm for E88 Coreless Motor (add --716 for Ø 26 mm E88-716)
dotnet run --project ShapeKernel.MicroJetEdf -c Release -- 0.100 --exit
python ShapeKernel.MicroJetEdf/render_micro_edf.py

# 4. Hermetic 8g N2O Cartridge Opener (Isogrid 60° + Triple O-Ring + Automated DFA Audit)
dotnet run --project ShapeKernel.N2OOpener -c Release -- 0.120 --exit
python ShapeKernel.N2OOpener/render_n2o_opener.py

# 5. Propulsion Core (Thrust Chamber + Injector) & Turbomachinery / NACA Wing
dotnet run --project ShapeKernel.V2Showcase -c Release -- batch1 0.16 --exit
dotnet run --project ShapeKernel.V2Showcase -c Release -- batch2 0.28 --exit

# 6. Spherical Al6061 N2O Pressure Tank + Continuum FEA (Q4 Axisymmetric + 3D H8)
dotnet run --project OrganicN2OSphereTank -c Release -- 0.520 --exit
python OrganicN2OSphereTank/run_pressure_fea.py

# 7. Standalone CLI QEM Optimizer on any existing binary STL
dotnet run --project StlQemOptimizer -c Release -- input.stl output_opt.stl 0.025 0.05 --3mf
```

### Minimal New Project Example (TPMS Sheet & Skeletal + Conformal Orthogrid)
```csharp
using System.IO;
using PicoGK;
using ShapeKernel;

Sh.Run(args, fDefaultVoxelMM: 0.28f, outDir =>
{
    var rContour = LineModulation.PiecewiseSmooth(
        (0.00f, 20.5f), (0.20f, 32.5f), (0.48f, 34.0f), (0.78f, 20.0f), (1.00f, 25.0f));

    // 1. Conformal 90° Orthogrid Vessel (45° self-supporting L-PBF hoop bevels)
    using Voxels vOrtho = new ConformalOrthogridShell(rContour, heightMM: 100f).voxConstruct();
    Sh.ExportPart(vOrtho, Path.Combine(outDir, "Orthogrid_Vase.stl"), AeroMaterial.Al6061_RAM2);

    // 2. Analytic-Gradient TPMS Sheet-Based (Split-P) & Skeletal-Based (Lidinoid)
    var fVase = new Frames(100f, LocalFrame.World, 96);
    using Voxels vShell = new BasePipe(fVase, 10f, 15f).SetRadius(rContour.Add(-5.2f), rContour).voxConstruct();
    using Voxels vSplitPSheet = BaseTpmsVolume.Sheet(TpmsType.SplitP, 17.5f, 1.75f).voxConstructInside(vShell);
    using Voxels vLidSkeletal = BaseTpmsVolume.Skeletal(TpmsType.Lidinoid, 18.0f, 0.42f).voxConstructInside(vShell);

    Sh.ExportPart(vSplitPSheet, Path.Combine(outDir, "SplitP_Sheet_Vase.stl"), AeroMaterial.Inconel718);
    Sh.ExportPart(vLidSkeletal, Path.Combine(outDir, "Lidinoid_Skeletal_Vase.stl"), AeroMaterial.Ti6Al4V);

    // 3. Standalone Custom 70 mm EDF Rotor & Deswirl Stators (Guo & Zhou BEM + NACA a=0.8)
    using Voxels vEdfRotor  = new BaseEdfRotor(hubRadiusMM: 14f, tipRadiusMM: 34.4f, bladeCount: 9, designRpm: 28000f,
        designAxialVelMS: 42f, rootChordMM: 13f, maxChordMM: 18f, tipChordMM: 15f).voxConstruct();
    using Voxels vEdfStator = new BaseEdfStator(hubRadiusMM: 14f, outerRadiusMM: 35f, statorCount: 7).voxConstruct();
    Sh.ExportPart(vEdfRotor, Path.Combine(outDir, "EDF70_Rotor.stl"), AeroMaterial.AlSi10Mg, QemPreset.Metrological);
});
```

---

## Repository Structure

| Folder | Description |
| :--- | :--- |
| `PicoGK.Aero/` | Custom aerospace extension in `namespace PicoGK` (QEM decimation, `.3MF`, continuity audit, clash audit, alloys, BSP specs) |
| `ShapeKernel/` | Parametric computational geometry kernel v2.0 (Frames, Splines, Modulations, BaseShapes, Orthogrids, Full Sheet/Skeletal TPMS, Hermetic O-Rings/Threads, MeridianSdf2D, Dendritic Cooling, Fractal Flanges, Injectors, Spiral Volutes, NACA Isogrid Wings) |
| `ShapeKernel.MicroJetEdf/` | Ø 30 mm Micro Jet EDF for E88 coreless motor (7-blade XAERO-inspired rotor + 5 deswirl stators + 60° Isogrid duct) |
| `ShapeKernel.N2OOpener/` | Hermetic 8g $\text{N}_2\text{O}$ Cartridge Opener (60° Isogrid + Triple Viton O-Ring + `M22×1.5` Drive Cap + Automated DFA Audit) |
| `ShapeKernel.Samples/` | Zero-boilerplate `Sh.Run(...)` suite: 12-Vase Collection, TPMS Sheet vs Skeletal Matrix & Aerospace 90° Orthogrids |
| `ShapeKernel.V2Showcase/` | 1:1 Thrust Chamber + Injector Head + Spiral Volute + NACA 2412 Wing + Cylindrical Isogrid O-Ring benchmarks |
| `OrganicN2OSphereTank/` | Al6061 Geodesic Isogrid Spherical $\text{N}_2\text{O}$ Tank + Python Q4/3D H8 Continuum FEA solver |
| `StlQemOptimizer/` | Standalone CLI QEM adaptive STL & `.3MF` optimizer |
| `docs/images/` | 15 high-resolution rendered engineering, EDF, lattice & FEA verification plates |

## License
MIT License — see [LICENSE](LICENSE).
