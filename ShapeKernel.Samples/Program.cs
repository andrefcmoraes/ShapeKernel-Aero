// =============================================================================
// ShapeKernel.Samples — Zero-Boilerplate Demonstration using ONLY `Sh.Run(...)`!
//   1. Organic Gyroid Vase (BasePipe + Smooth Contour + Gyroid TPMS + Solid Rim/Base)
//   2. Double-Wall Gyroid Vessel (Solid Inner Liner + Exposed Gyroid Structural Jacket)
//   3. Helical Fluted Schwarz-D Sample Vase (SurfaceModulation + Schwarz-D TPMS)
// =============================================================================

using System;
using System.IO;
using System.Numerics;
using PicoGK;
using ShapeKernel;

Sh.Run(args, fDefaultVoxelMM: 0.35f, outDir =>
{
    // Shared graceful vase contour R(u) along Z in [0..110 mm]
    var fVase = new Frames(110.0f, LocalFrame.World, 96);
    var rVase = LineModulation.PiecewiseSmooth(
        (0.00f, 22.0f), (0.18f, 34.0f), (0.45f, 36.5f), (0.76f, 21.5f), (1.00f, 27.0f));

    // -------------------------------------------------------------------------
    // 1. OPEN GYROID LATTICE VASE (Solid Base + Continuous Gyroid Body + Solid Lip)
    // -------------------------------------------------------------------------
    using Voxels vVaseShell = new BasePipe(fVase, 10f, 15f)
        .SetRadius(rVase.Add(-5.5f), rVase)
        .SetResolution(144, 96).voxConstruct();
    using Voxels vGyroidWall = new BaseTpmsVolume(TpmsType.Gyroid, cellSizeMM: 13.5f, wallThickMM: 1.9f, sheetMode: true)
        .voxConstructInside(vVaseShell);
    using Voxels vBaseDisk = new BaseCylinder(LocalFrame.World, 4.5f, 22.8f).SetResolution(120, 8).voxConstruct();
    using Voxels vTopRim   = new BaseTorus(new LocalFrame(new Vector3(0, 0, 109.5f)), 24.5f, 2.8f).voxConstruct();

    using Voxels vGyroidVase = Sh.voxUnion(vGyroidWall, vBaseDisk, vTopRim);
    Sh.ExportPart(vGyroidVase, Path.Combine(outDir, "Sample_01_Gyroid_Vase.stl"), AeroMaterial.AlSi10Mg);

    // -------------------------------------------------------------------------
    // 2. WATER-TIGHT LINER + GYROID STRUCTURAL JACKET VASE (Hybrid Vessel)
    // -------------------------------------------------------------------------
    using Voxels vInnerLiner = new BasePipe(fVase, 10f, 15f)
        .SetRadius(rVase.Add(-7.2f), rVase.Add(-5.2f))
        .SetResolution(144, 96).voxConstruct();
    using Voxels vHybridVase = Sh.voxUnion(vInnerLiner, vGyroidWall, vBaseDisk, vTopRim);
    Sh.ExportPart(vHybridVase, Path.Combine(outDir, "Sample_02_Hybrid_Gyroid_Vessel.stl"), AeroMaterial.Al6061_RAM2);

    // -------------------------------------------------------------------------
    // 3. HELICAL FLUTED VASE WITH SCHWARZ-D TPMS CORE (SurfaceModulation Demo)
    // -------------------------------------------------------------------------
    var rFlutedOut = new SurfaceModulation(rVase).WithHelicalFlutes(nFlutes: 18, amplitudeMM: 1.8f, twistTurns: 0.45f);
    using Voxels vFlutedBody = new BasePipe(fVase, 10f, 15f)
        .SetRadius(rVase.Add(-3.2f), rFlutedOut)
        .SetResolution(160, 96).voxConstruct();
    using Voxels vFlutedVase = Sh.voxUnion(vFlutedBody, vBaseDisk);
    Sh.ExportPart(vFlutedVase, Path.Combine(outDir, "Sample_03_Helical_Fluted_Vase.stl"), AeroMaterial.Ti6Al4V);
});
