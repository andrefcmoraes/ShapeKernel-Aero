// =============================================================================
// ShapeKernel.Samples — Zero-Boilerplate Demonstration using ONLY `Sh.Run(...)`!
//   Modes:
//     --vases        : Original 3 Gyroid/Fluted Vases
//     --lattices     : 12 Orthogrid + TPMS (Sheet vs Skeletal) Unit Specimens
//     --vase-gallery : Full 12-Vase Collection — 1 Sculpted Vase for EVERY
//                      Orthogrid & TPMS Family (Sheet-Based & Skeletal-Based)!
//     (default)      : Runs --vase-gallery!
// =============================================================================

using System;
using System.IO;
using System.Numerics;
using PicoGK;
using ShapeKernel;

bool runVases       = Array.Exists(args, a => a.Equals("--vases",        StringComparison.OrdinalIgnoreCase));
bool runLattices    = Array.Exists(args, a => a.Equals("--lattices",     StringComparison.OrdinalIgnoreCase));
bool runVaseGallery = Array.Exists(args, a => a.Equals("--vase-gallery", StringComparison.OrdinalIgnoreCase));
if (!runVases && !runLattices && !runVaseGallery) { runVaseGallery = true; }

float defaultVox = runLattices && !runVaseGallery ? 0.22f : 0.28f;

Sh.Run(args, fDefaultVoxelMM: defaultVox, outDir =>
{
    // -------------------------------------------------------------------------
    // MODE 1: ORIGINAL 3 GYROID / FLUTED VASES (--vases)
    // -------------------------------------------------------------------------
    if (runVases)
    {
        var fVase = new Frames(110.0f, LocalFrame.World, 96);
        var rVase = LineModulation.PiecewiseSmooth(
            (0.00f, 22.0f), (0.18f, 34.0f), (0.45f, 36.5f), (0.76f, 21.5f), (1.00f, 27.0f));

        using Voxels vVaseShell = new BasePipe(fVase, 10f, 15f)
            .SetRadius(rVase.Add(-5.5f), rVase)
            .SetResolution(144, 96).voxConstruct();
        using Voxels vGyroidWall = BaseTpmsVolume.Sheet(TpmsType.Gyroid, cellSizeMM: 13.5f, wallThickMM: 1.9f)
            .voxConstructInside(vVaseShell);
        using Voxels vBaseDisk = new BaseCylinder(LocalFrame.World, 4.5f, 22.8f).SetResolution(120, 8).voxConstruct();
        using Voxels vTopRim   = new BaseTorus(new LocalFrame(new Vector3(0, 0, 109.5f)), 24.5f, 2.8f).voxConstruct();

        using Voxels vGyroidVase = Sh.voxUnion(vGyroidWall, vBaseDisk, vTopRim);
        Sh.ExportPart(vGyroidVase, Path.Combine(outDir, "Sample_01_Gyroid_Vase.stl"), AeroMaterial.AlSi10Mg);

        using Voxels vInnerLiner = new BasePipe(fVase, 10f, 15f)
            .SetRadius(rVase.Add(-7.2f), rVase.Add(-5.2f))
            .SetResolution(144, 96).voxConstruct();
        using Voxels vHybridVase = Sh.voxUnion(vInnerLiner, vGyroidWall, vBaseDisk, vTopRim);
        Sh.ExportPart(vHybridVase, Path.Combine(outDir, "Sample_02_Hybrid_Gyroid_Vessel.stl"), AeroMaterial.Al6061_RAM2);

        var rFlutedOut = new SurfaceModulation(rVase).WithHelicalFlutes(nFlutes: 18, amplitudeMM: 1.8f, twistTurns: 0.45f);
        using Voxels vFlutedBody = new BasePipe(fVase, 10f, 15f)
            .SetRadius(rVase.Add(-3.2f), rFlutedOut)
            .SetResolution(160, 96).voxConstruct();
        using Voxels vFlutedVase = Sh.voxUnion(vFlutedBody, vBaseDisk);
        Sh.ExportPart(vFlutedVase, Path.Combine(outDir, "Sample_03_Helical_Fluted_Vase.stl"), AeroMaterial.Ti6Al4V);
    }

    // -------------------------------------------------------------------------
    // MODE 2: 12 ORTHOGRID & TPMS UNIT-CELL SPECIMENS (--lattices)
    // -------------------------------------------------------------------------
    if (runLattices)
    {
        Console.WriteLine("========================================================================");
        Console.WriteLine("  SHAPEKERNEL v2.0 — ORTHOGRIDS & FULL TPMS (SHEET vs SKELETAL) SHOWCASE");
        Console.WriteLine($"  Voxel: {Library.fVoxelSizeMM:F3} mm | Exact ||∇f|| Taubin Normalization");
        Console.WriteLine("========================================================================");

        using Voxels vCylOrtho = new CylindricalOrthogrid(
            innerRadiusMM: 22.0f, skinWallMM: 1.4f, ribHeightMM: 2.8f,
            zMinMM: 0.0f, zMaxMM: 68.0f,
            axialStringers: 16, hoopBays: 6,
            stringerWidthMM: 1.4f, hoopWidthMM: 1.8f,
            draftTaperMM: 0.20f, selfSupportingHoopBevel: true,
            nodeFilletMM: 0.75f, rootFilletMM: 0.45f).voxConstruct();
        Sh.ExportPart(vCylOrtho, Path.Combine(outDir, "Ortho_Cylindrical_90deg.stl"), AeroMaterial.Al6061_RAM2);

        using Voxels vPlanarOrtho = new PlanarOrthogrid(
            sizeXMM: 68.0f, sizeYMM: 68.0f, skinThickMM: 1.4f, ribHeightMM: 5.0f,
            baysX: 5, baysY: 5, ribWidthXMM: 1.6f, ribWidthYMM: 1.6f,
            borderWidthMM: 2.8f, cornerFilletMM: 1.3f, rootFilletMM: 0.55f).voxConstruct();
        Sh.ExportPart(vPlanarOrtho, Path.Combine(outDir, "Ortho_Planar_Bulkhead.stl"), AeroMaterial.AlSi10Mg);

        BBox3 cube = new(new Vector3(-16.0f, -16.0f, -16.0f), new Vector3(16.0f, 16.0f, 16.0f));
        (TpmsType type, string tag)[] families =
        {
            (TpmsType.Gyroid,   "Gyroid"),
            (TpmsType.SchwarzP, "SchwarzP"),
            (TpmsType.Diamond,  "Diamond"),
            (TpmsType.SplitP,   "SplitP"),
            (TpmsType.Lidinoid, "Lidinoid"),
        };

        foreach (var (tpmsType, tag) in families)
        {
            using Voxels vSheet = BaseTpmsVolume.Sheet(tpmsType, cellSizeMM: 16.0f, wallThickMM: 1.45f).voxConstructInBox(cube);
            Sh.ExportPart(vSheet, Path.Combine(outDir, $"TPMS_{tag}_Sheet.stl"), AeroMaterial.Inconel718);

            using Voxels vSkel = BaseTpmsVolume.Skeletal(tpmsType, cellSizeMM: 16.0f, relativeDensity: 0.36f).voxConstructInBox(cube);
            Sh.ExportPart(vSkel, Path.Combine(outDir, $"TPMS_{tag}_Skeletal.stl"), AeroMaterial.Ti6Al4V);
        }
    }

    // -------------------------------------------------------------------------
    // MODE 3: 12-VASE COLLECTION — 1 SCULPTED VASE FOR EVERY GRID & TPMS! (--vase-gallery)
    // -------------------------------------------------------------------------
    if (runVaseGallery)
    {
        Console.WriteLine("========================================================================");
        Console.WriteLine("  SHAPEKERNEL v2.0 — 12-VASE COLLECTION (ORTHOGRIDS + ALL TPMS)         ");
        Console.WriteLine($"  Voxel: {Library.fVoxelSizeMM:F3} mm | Sheet-Based & Skeletal-Based Vases");
        Console.WriteLine("========================================================================");

        const float H = 100.0f;
        var fVase = new Frames(H, LocalFrame.World, 96);
        var rContour = LineModulation.PiecewiseSmooth(
            (0.00f, 20.5f), (0.20f, 32.5f), (0.48f, 34.0f), (0.78f, 20.0f), (1.00f, 25.0f));

        // Shared sculptural vase envelope, flat base disk & smooth top lip rim
        using Voxels vSheetDomain = new BasePipe(fVase, 10f, 15f)
            .SetRadius(rContour.Add(-5.2f), rContour)
            .SetResolution(144, 96).voxConstruct();
        using Voxels vSkelDomain = new BasePipe(fVase, 10f, 15f)
            .SetRadius(rContour.Add(-5.8f), rContour)
            .SetResolution(144, 96).voxConstruct();

        using Voxels vBaseDisk = new BaseCylinder(LocalFrame.World, 4.37f, 21.0f).SetResolution(120, 8).voxConstruct();
        using Voxels vTopRim   = new BaseTorus(new LocalFrame(new Vector3(0, 0, H - 0.63f)), 22.6f, 2.85f).voxConstruct();

        // 1. Conformal 90° Orthogrid Hermetic Vase (solid inner liner + curved stringers + 45° beveled hoops!)
        using Voxels vOrthoSolidBody = new ConformalOrthogridShell(
            rContour, heightMM: H, skinWallMM: 1.6f, ribHeightMM: 2.8f,
            meridianStringers: 16, hoopBays: 8,
            stringerWidthMM: 2.0f, hoopWidthMM: 2.2f,
            solidInnerSkin: true, selfSupportingHoopBevel: true).voxConstruct();
        using Voxels vVase01 = Sh.voxUnion(vOrthoSolidBody, vBaseDisk, vTopRim);
        Sh.ExportPart(vVase01, Path.Combine(outDir, "Vase_01_Orthogrid_Hermetic.stl"), AeroMaterial.Al6061_RAM2);

        // 2. Conformal 90° Orthogrid Open-Window Lattice Vase (zero inner skin — pure 90° waffle cage!)
        using Voxels vOrthoOpenBody = new ConformalOrthogridShell(
            rContour, heightMM: H, skinWallMM: 1.8f, ribHeightMM: 3.0f,
            meridianStringers: 16, hoopBays: 8,
            stringerWidthMM: 2.4f, hoopWidthMM: 2.4f,
            solidInnerSkin: false, selfSupportingHoopBevel: true).voxConstruct();
        using Voxels vVase02 = Sh.voxUnion(vOrthoOpenBody, vBaseDisk, vTopRim);
        Sh.ExportPart(vVase02, Path.Combine(outDir, "Vase_02_Orthogrid_OpenCage.stl"), AeroMaterial.AlSi10Mg);

        // 3..7. Five TPMS Sheet-Based Vases (Gyroid, Schwarz-P, Diamond, Split-P, Lidinoid)
        (int idx, TpmsType type, string tag, float cellMM, float wallMM)[] sheetSpecs =
        {
            (3, TpmsType.Gyroid,   "Gyroid",   14.0f, 1.85f),
            (4, TpmsType.SchwarzP, "SchwarzP", 15.0f, 1.85f),
            (5, TpmsType.Diamond,  "Diamond",  15.5f, 1.80f),
            (6, TpmsType.SplitP,   "SplitP",   17.5f, 1.75f),
            (7, TpmsType.Lidinoid, "Lidinoid", 18.5f, 1.75f),
        };

        foreach (var (idx, type, tag, cellMM, wallMM) in sheetSpecs)
        {
            using Voxels vWall = BaseTpmsVolume.Sheet(type, cellSizeMM: cellMM, wallThickMM: wallMM)
                .voxConstructInside(vSheetDomain);
            using Voxels vVase = Sh.voxUnion(vWall, vBaseDisk, vTopRim);
            vVase.TripleOffset(0.35f);
            Sh.ExportPart(vVase, Path.Combine(outDir, $"Vase_{idx:D2}_{tag}_Sheet.stl"), AeroMaterial.Inconel718);
        }

        // 8..12. Five TPMS Skeletal-Based Vases (Gyroid, Schwarz-P, Diamond, Split-P, Lidinoid)
        (int idx, TpmsType type, string tag, float cellMM, float relDens)[] skelSpecs =
        {
            ( 8, TpmsType.Gyroid,   "Gyroid",   14.5f, 0.40f),
            ( 9, TpmsType.SchwarzP, "SchwarzP", 15.0f, 0.42f),
            (10, TpmsType.Diamond,  "Diamond",  15.5f, 0.40f),
            (11, TpmsType.SplitP,   "SplitP",   17.0f, 0.40f),
            (12, TpmsType.Lidinoid, "Lidinoid", 18.0f, 0.42f),
        };

        foreach (var (idx, type, tag, cellMM, relDens) in skelSpecs)
        {
            using Voxels vWall = BaseTpmsVolume.Skeletal(type, cellSizeMM: cellMM, relativeDensity: relDens)
                .voxConstructInside(vSkelDomain);
            using Voxels vVase = Sh.voxUnion(vWall, vBaseDisk, vTopRim);
            vVase.TripleOffset(0.35f);
            Sh.ExportPart(vVase, Path.Combine(outDir, $"Vase_{idx:D2}_{tag}_Skeletal.stl"), AeroMaterial.Ti6Al4V);
        }
    }
});
