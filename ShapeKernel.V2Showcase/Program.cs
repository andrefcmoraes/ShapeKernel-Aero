// =============================================================================
// ShapeKernel v2.0 — Industrial Aerospace & Propulsion Verification Suite
// Generates BOTH Solid Hardware AND Positive CFD Fluid Cores across 2 Milestones:
//   Batch 1 (Propulsion Core):
//     - Dendritic Helical Thrust Chamber (6->36->18 channels + SuperDraco 3-Gen Fractal Flange)
//     - Monolithic Bipropellant Injector Head (Conformal-to-Teardrop Loft + Impinging Bellmouths + O-Ring)
//   Batch 2 (Turbomachinery, Aero & Structures):
//     - Rutherford-Class 360° C-Scroll Centrifugal Pump Volute (+ Positive Fluid Core)
//     - NACA 2412 Swept Wing with Internal 60° Isogrid & Central Tubular Spar
//     - Symmetric 60° Cylindrical Isogrid Pressure Sleeve with Dual O-Ring Seal Glands
// =============================================================================

using System;
using System.Globalization;
using System.IO;
using System.Numerics;
using System.Text;
using PicoGK;
using ShapeKernel;

namespace ShapeKernel.V2Showcase
{
    internal static class Program
    {
        private static void Main(string[] args)
        {
            string mode = args.Length > 0 ? args[0].ToLowerInvariant() : "all";
            float voxelMM = 0.24f;
            if (args.Length > 1 && float.TryParse(args[1], NumberStyles.Float, CultureInfo.InvariantCulture, out float custom))
                voxelMM = Math.Clamp(custom, 0.10f, 1.0f);

            string outDir = Path.Combine(AppContext.BaseDirectory, "Output_STL");
            Directory.CreateDirectory(outDir);
            bool exitWhenDone = Array.Exists(args, a => a.Equals("--exit", StringComparison.OrdinalIgnoreCase));

            Library.Go(voxelMM, () => RunBenchmarks(outDir, mode), Path.Combine(outDir, "PicoGK.log"), bEndAppWithTask: exitWhenDone);
        }

        private static void RunBenchmarks(string outDir, string mode)
        {
            var sb = new StringBuilder();
            sb.AppendLine("============================================================================================================================================");
            sb.AppendLine($" SHAPEKERNEL v2.0 + PicoGK.Aero — INDUSTRIAL PROPULSION VERIFICATION (Mode={mode} | Voxel={Library.fVoxelSizeMM:F3} mm)");
            sb.AppendLine("============================================================================================================================================");

            if (mode == "all" || mode == "batch1")
            {
                RunBatch1PropulsionCore(outDir, sb);
            }
            if (mode == "all" || mode == "batch2")
            {
                RunBatch2TurboAeroIsogrid(outDir, sb);
            }

            sb.AppendLine("============================================================================================================================================");
            File.WriteAllText(Path.Combine(outDir, $"ShapeKernel_v2_{mode}_Report.txt"), sb.ToString());
            Console.WriteLine("\n" + sb.ToString());
        }

        // =====================================================================
        // BATCH 1: EXACT 1:1 REFERENCE THRUST CHAMBER + MATCHED INJECTOR HEAD
        // Matches user's LiquidEngineThrustChamber.cs & LiquidEngineInjectorBlock.cs!
        // =====================================================================
        private static void RunBatch1PropulsionCore(string outDir, StringBuilder sb)
        {
            // 1A. EXACT 1:1 LEAP 71 DENDRITIC SPIRAL THRUST CHAMBER (7->30->15 + 5-Ear Compact Fractal Flange!)
            Library.Log("[Batch 1.1] Building 1:1 Reference Dendritic Spiral Thrust Chamber (7->30->15 + 5-Ear SuperDraco Fractal Flange)...");
            var meridian = new RocketChamberMeridian(
                xFrontMM: -11.000f, chamberLenMM: 28.577f, convergingLenMM: 25.639f, divergingLenMM: 12.441f,
                rChamberMM: 10.521f, rThroatMM: 3.131f, rExitMM: 5.959f,
                hotWallChamberMM: 1.050f, hotWallThroatMM: 0.820f,
                chanHeightChamberMM: 1.150f, chanHeightThroatMM: 0.950f,
                outerWallMM: 1.150f, rearManifoldExpMM: 2.250f,
                helixAngleChamberDeg: 42.0f, helixAngleThroatDeg: 40.0f,
                meridianGridStepMM: 0.025f);

            var cooling = new DendriticSpiralCooling(
                meridian, frontSlotCount: 7, mainChannelCount: 15, subMultiplier: 2,
                splitMainOffsetMM: 3.80f, splitSubOffsetMM: 5.50f, mergeSubOffsetMM: 27.50f,
                primaryRibMM: 0.72f, mainRibMM: 0.56f, subRibMM: 0.52f,
                cornerFilletMM: 0.12f, exteriorFluteDepthMM: 0.38f);

            var fractalFlange = new SuperDracoFractalFlange(
                xFrontMM: -11.000f, flangeThickMM: 3.200f, chamberOuterRadiusMM: meridian.RChamberOuter,
                boltCount: 5, bcdRadiusMM: 15.000f, boltHoleDiaMM: 2.800f,
                earRadiusMM: 2.500f, scallopDepthMM: 0.450f, fractalSpanMM: 6.200f, rootFilletMM: 0.450f);

            // Inclined rear coolant inlet boss + hyperbolic bellmouth bore (exact 42.73° reference angle!)
            Vector3 bossOrig = new(meridian.XManifoldCenter, 0.0f, meridian.RManifoldCenter);
            float angRad = 42.7347f * (MathF.PI / 180.0f);
            Vector3 bossDir = Vector3.Normalize(new Vector3(-MathF.Sin(angRad), 0.0f, MathF.Cos(angRad)));
            float rBossOut = 3.00f, rBossBore = 1.50f, bossStandOff = 14.36f;

            var tcOuter = new LambdaField(pRaw =>
            {
                float x = pRaw.X + SdfOps.GridPhaseOffsetMM;
                float r = MathF.Sqrt(pRaw.Y * pRaw.Y + pRaw.Z * pRaw.Z);
                float th = MathF.Atan2(pRaw.Z, pRaw.Y);

                float dAx = meridian.OuterBodySdf.Sample(x, r);
                dAx -= cooling.EvalExteriorFluteRelief(x, th, fractalFlange.XFlangeRear + 0.55f * fractalFlange.FractalSpanMM);

                float dSolid = fractalFlange.ApplyToChamberSdf(x, r, th, dAx);
                dSolid = SdfOps.SdBox2D(dSolid, MathF.Max(meridian.XFront - x, x - meridian.XExit));

                // Inclined coolant inlet boss with concave root fillet
                Vector3 q = new(x - bossOrig.X, pRaw.Y - bossOrig.Y, pRaw.Z - bossOrig.Z);
                float tB = Vector3.Dot(q, bossDir);
                float rP = (q - tB * bossDir).Length();
                float dBoss = SdfOps.SdBox2D(SdfOps.RoundUnion(dSolid, SdfOps.SdBox2D(rP - rBossOut, -tB), 1.50f), tB - bossStandOff);
                return MathF.Min(dSolid, dBoss) - SdfOps.GridPhaseOffsetMM;
            });

            var tcFluid = new LambdaField(pRaw =>
            {
                float x = pRaw.X + SdfOps.GridPhaseOffsetMM;
                float r = MathF.Sqrt(pRaw.Y * pRaw.Y + pRaw.Z * pRaw.Z);
                float th = MathF.Atan2(pRaw.Z, pRaw.Y);

                float dCool = cooling.EvalCoolantChannelsSdf(x, r, th);
                Vector3 q = new(x - bossOrig.X, pRaw.Y - bossOrig.Y, pRaw.Z - bossOrig.Z);
                float tB = Math.Clamp(Vector3.Dot(q, bossDir), 0.70f, bossStandOff + 0.40f);
                float distAx = (q - tB * bossDir).Length();
                float uBell = Math.Clamp((3.20f - tB) / 2.50f, 0.0f, 1.0f);
                float dInlet = distAx - rBossBore * (1.0f + 0.35f * uBell * uBell);
                float dGuard = 0.85f - meridian.HotGasBoreSdf.Sample(x, r);
                dInlet = SdfOps.SdBox2D(dInlet, dGuard);
                dCool = SdfOps.SmoothMinC2(dCool, dInlet, 0.35f);

                float dHot = meridian.HotGasBoreSdf.Sample(x, r);
                return MathF.Min(dCool, dHot) - SdfOps.GridPhaseOffsetMM;
            });

            BBox3 bTC = new(new Vector3(-12.5f, -20.5f, -20.5f), new Vector3(meridian.XExit + 2.5f, 20.5f, 24.0f));
            var (vTcSolid, vTcFluid) = DualFluidSolidBuilder.voxSynthesize(tcOuter, tcFluid, bTC);
            using (vTcSolid) using (vTcFluid)
            {
                sb.AppendLine(Sh.ExportPart(vTcSolid, Path.Combine(outDir, "SK2_ThrustChamber_Solid.stl"), AeroMaterial.Inconel718).FormatSummary(AeroMaterial.Inconel718));
                sb.AppendLine(Sh.ExportPart(vTcFluid, Path.Combine(outDir, "SK2_ThrustChamber_FluidCore.stl"), AeroMaterial.N2O_Liq_20C).FormatSummary(AeroMaterial.N2O_Liq_20C));
            }

            // 1B. MATCHED 1:1 MONOLITHIC BIPROPELLANT INJECTOR HEAD (Mates 1:1 onto X = -11.000 mm, 5-Ear BCD 15.0 mm!)
            Library.Log("[Batch 1.2] Building Matched 1:1 Monolithic Bipropellant Injector Head (5-Ear BCD 15.0 mm + Conformal->Teardrop)...");
            float xFace = -11.000f;
            float rSlotMid = 10.521f + 1.050f + 0.575f; // exact alignment with chamber coolant slots!
            var runners = new ConformalToTeardropRunners(
                slotCount: 7, phaseOffsetRad: -0.5f * MathF.PI,
                xSlotFaceMM: xFace, rSlotMidMM: rSlotMid, slotRadialWidthMM: 0.90f, slotArcFillRatio: 0.72f,
                xTorusCenterMM: xFace - 4.0f, rTorusMajorMM: 8.0f, rTorusMinorMM: 2.0f,
                feederDiaMM: 2.10f, elbowDepthMM: 2.4f, samples: 40);

            var impingers = new ImpingingNozzleArray(
                count: 5, phaseOffsetRad: -0.5f * MathF.PI,
                orificeDiaMM: 0.75f, xFocusMM: xFace + 1.4f,
                xExitFaceMM: xFace, xPlenumPenetrateMM: xFace - 3.6f,
                inclinationFromAxisDeg: 60.0f, bellmouthFlare: 0.75f);

            var injOuter = new LambdaField(pRaw =>
            {
                float x = pRaw.X + SdfOps.GridPhaseOffsetMM;
                float r = MathF.Sqrt(pRaw.Y * pRaw.Y + pRaw.Z * pRaw.Z);
                float th = MathF.Atan2(pRaw.Z, pRaw.Y);

                // Exact matched 5-ear compact scalloped flange (R_BCD = 15.0 mm, R_ear = 2.50 mm!)
                float dTh = 2.0f * MathF.PI / 5.0f;
                float rel = SdfOps.FoldAngleSymmetric(th, -0.5f * MathF.PI, dTh);
                float dBoltCtr = MathF.Sqrt(MathF.Max(0.0f, r * r + 15.0f * 15.0f - 2.0f * r * 15.0f * MathF.Cos(rel)));
                float dFlangeRad = SdfOps.RoundUnion(r - (meridian.RChamberOuter + 1.40f), dBoltCtr - 2.50f, 1.85f);
                float dFlange = SdfOps.SdBox2D(dFlangeRad, MathF.Max((xFace - 5.0f) - x, x - xFace));

                float dDome = SdfOps.SdBox2D(MathF.Sqrt((x - (xFace - 4.2f)) * (x - (xFace - 4.2f)) + MathF.Max(r - 8.2f, 0.0f) * MathF.Max(r - 8.2f, 0.0f)) - 4.2f,
                                             MathF.Max((xFace - 8.4f) - x, x - xFace));
                float dStem = SdfOps.SdBox2D(r - 3.2f, MathF.Max((xFace - 22.0f) - x, x - (xFace - 6.0f)));

                float dSolid = SdfOps.RoundUnion(SdfOps.RoundUnion(dFlange, dDome, 1.2f), dStem, 2.2f);
                float dHole = SdfOps.SdBox2D(dBoltCtr - 1.45f, MathF.Max((xFace - 8.0f) - x, x - (xFace + 0.5f)));
                dSolid = MathF.Max(dSolid, -dHole);
                return dSolid - SdfOps.GridPhaseOffsetMM;
            });

            var injFluid = new LambdaField(pRaw =>
            {
                float x = pRaw.X + SdfOps.GridPhaseOffsetMM;
                float r = MathF.Sqrt(pRaw.Y * pRaw.Y + pRaw.Z * pRaw.Z);
                float th = MathF.Atan2(pRaw.Z, pRaw.Y);

                float dTorus = SdfOps.EvalTeardropTorus(x - (xFace - 4.0f), r - 8.0f, 2.0f, selfSupport45: true, crownDirSign: -1.0f);
                float dRunners = runners.EvalSdf(x, r, th);
                float dImp = impingers.EvalSdf(new Vector3(x, pRaw.Y, pRaw.Z));
                float dFuel = SdfOps.SmoothMinC2(SdfOps.SmoothMinC2(dTorus, dRunners, 0.42f), dImp, 0.30f);

                float sConv = SdfOps.SmoothStep(xFace - 7.0f, xFace - 2.5f, x);
                float rOx = 1.60f * (1.0f - sConv) + 0.60f * sConv;
                float dOx = SdfOps.SdBox2D(r - rOx, MathF.Max((xFace - 22.5f) - x, x - (xFace + 0.35f)));
                return MathF.Min(dFuel, dOx) - SdfOps.GridPhaseOffsetMM;
            });

            BBox3 bInj = new(new Vector3(xFace - 23.5f, -19.5f, -19.5f), new Vector3(xFace + 1.5f, 19.5f, 19.5f));
            var (vInjSolid, vInjFluid) = DualFluidSolidBuilder.voxSynthesize(injOuter, injFluid, bInj);
            using (vInjSolid) using (vInjFluid)
            {
                sb.AppendLine(Sh.ExportPart(vInjSolid, Path.Combine(outDir, "SK2_InjectorHead_Solid.stl"), AeroMaterial.CuCrZr).FormatSummary(AeroMaterial.CuCrZr));
                sb.AppendLine(Sh.ExportPart(vInjFluid, Path.Combine(outDir, "SK2_InjectorHead_FluidCore.stl"), AeroMaterial.N2O_Liq_20C).FormatSummary(AeroMaterial.N2O_Liq_20C));
            }
        }

        // =====================================================================
        // BATCH 2: SPIRAL VOLUTE + NACA 2412 ISOGRID WING + CYLINDRICAL ISOGRID
        // =====================================================================
        private static void RunBatch2TurboAeroIsogrid(string outDir, StringBuilder sb)
        {
            // 2A. Rutherford-Class 360° C-Scroll Centrifugal Pump Volute (+ Positive Fluid Core)
            Library.Log("[Batch 2.1] Building Rutherford-Class 360° C-Scroll Centrifugal Pump Volute...");
            var volute = new SpiralVoluteScroll(
                impellerRadiusMM: 22.0f, impellerHeightMM: 8.5f,
                scrollStartRadiusMM: 2.8f, scrollEndRadiusMM: 7.4f,
                casingWallMM: 2.6f, diffuserLengthMM: 34.0f, diffuserExitRadiusMM: 9.2f);
            var (vVolSolid, vVolFluid) = volute.voxConstruct();
            using (vVolSolid) using (vVolFluid)
            {
                sb.AppendLine(Sh.ExportPart(vVolSolid, Path.Combine(outDir, "SK2_SpiralVolute_Solid.stl"), AeroMaterial.Al6061_RAM2).FormatSummary(AeroMaterial.Al6061_RAM2));
                sb.AppendLine(Sh.ExportPart(vVolFluid, Path.Combine(outDir, "SK2_SpiralVolute_FluidCore.stl"), AeroMaterial.N2O_Liq_20C).FormatSummary(AeroMaterial.N2O_Liq_20C));
            }

            // 2B. NACA 2412 Swept Wing with Internal 60° Triangular Isogrid & Central Tubular Spar (Top Skin Cutaway!)
            Library.Log("[Batch 2.2] Building NACA 2412 Aerodynamic Wing with Internal 60° Isogrid & Spar...");
            var wing = new NacaIsogridWing(
                spanMM: 90.0f, rootChordMM: 56.0f, tipChordMM: 36.0f, sweepMM: 12.0f,
                maxCamber: 0.02f, camberPos: 0.40f, thickRatio: 0.14f,
                skinThickMM: 1.20f, isogridPitchMM: 14.0f, isogridRibWidthMM: 1.25f,
                sparRadiusMM: 3.2f, sparChordFrac: 0.34f, openTopSkinForInspection: true);
            using (var vWing = wing.voxConstruct())
            {
                sb.AppendLine(Sh.ExportPart(vWing, Path.Combine(outDir, "SK2_Naca2412_IsogridWing.stl"), AeroMaterial.AlSi10Mg).FormatSummary(AeroMaterial.AlSi10Mg));
            }

            // 2C. Symmetric 60° Cylindrical Isogrid Pressure Sleeve with Dual Internal O-Ring Seal Glands
            Library.Log("[Batch 2.3] Building Symmetric 60° Cylindrical Isogrid Sleeve with Dual O-Ring Glands...");
            var cylIso = new CylindricalIsogrid(
                innerRadiusMM: 22.0f, skinWallMM: 2.2f, ribHeightMM: 2.4f,
                zMinMM: 0.0f, zMaxMM: 72.0f, circumferentialBays: 12, ribWidthMM: 1.65f);
            var sleeveWithGlands = new LambdaField(p =>
            {
                float dBody = cylIso.fSignedDistance(p);
                float dG1 = ORingSealGland.EvalRadialBoreGrooveZ(p, 8.0f,  22.0f, cordDiaMM: 2.0f, squeezeRatio: 0.18f);
                float dG2 = ORingSealGland.EvalRadialBoreGrooveZ(p, 64.0f, 22.0f, cordDiaMM: 2.0f, squeezeRatio: 0.18f);
                return MathF.Max(dBody, -MathF.Min(dG1, dG2));
            });
            BBox3 bCyl = new(new Vector3(-30f, -30f, -2f), new Vector3(30f, 30f, 74f));
            using (var vCyl = new Voxels(sleeveWithGlands, bCyl))
            {
                sb.AppendLine(Sh.ExportPart(vCyl, Path.Combine(outDir, "SK2_CylindricalIsogrid_ORing.stl"), AeroMaterial.Ti6Al4V).FormatSummary(AeroMaterial.Ti6Al4V));
            }
        }
    }
}
