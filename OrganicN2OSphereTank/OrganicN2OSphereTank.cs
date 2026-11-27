// =============================================================================
// HIGH-PRESSURE SPHERICAL N2O TANK — Al6061 L-PBF FREQUENCY-4 GEODESIC ISOGRID
// Powered by PicoGK.Aero (Custom Aerospace Edition of PicoGK 2.4.0!)
//
// Highlights:
//   - Uses PicoGK.Aero native primitives: AeroSdf, GeodesicIsogrid, BspPortSpec.G_1_2,
//     AeroSegmentGroup, Voxels.fClashVolumeMM3, and Voxels.SaveOptimizedStl (QEM + .3MF)!
//   - Higher voxel fidelity (0.520 mm) with automatic ~80% smaller watertight .STL + .3MF!
// =============================================================================

using System;
using System.Collections.Generic;
using System.IO;
using System.Numerics;
using System.Text;
using PicoGK;

namespace Leap71.OrganicN2OSphereTank
{
    public class N2OSphereTankParameters
    {
        public float VoxelSizeMM                 { get; set; } = 0.520f;
        public QemPreset ExportPreset            { get; set; } = QemPreset.MetalLPBF; // 25 um L-PBF auto-optimization!

        // --- Spherical Pressure Vessel Core (Al6061-T6, MEOP 75 bar, SF_yield > 2.1 / Proof SF=1.42) ---
        public float InnerSphereRadiusMM         { get; set; } = 75.000f; // Ø 150.0 mm internal (~1.833 L)
        public float HermeticWallThickMM         { get; set; } =  3.200f; // R_skin = 78.20 mm
        public float IsogridRibHeightMM          { get; set; } =  3.200f; // R_rib  = 81.40 mm
        public float IsogridRibHalfWidthMM       { get; set; } =  1.075f; // 2.15 mm thin symmetric geodesic ribs
        public int   IsogridFrequency            { get; set; } =  4;      // 320 equilateral geodesic triangles

        // --- Standardized ISO 228-1 1/2" BSP (G 1/2) Port Spec from PicoGK.Aero ---
        public BspPortSpec PortBsp               { get; set; } = BspPortSpec.G_1_2;

        // --- 3x Port Positions ---
        public float TopPortFaceZMM              { get; set; } = 112.000f; // +Z Solenoid Relief Valve
        public float BotPortFaceZMM              { get; set; } = -102.000f;// -Z Main Engine Feed
        public float QdPortCenterZMM             { get; set; } = -46.000f; // +X Quick Disconnect Fill
        public float QdPortFaceXMM               { get; set; } =  94.000f;

        // --- Monolithic 6-Point Aerospace Mounting Skirt (6x M6 on Ø 172 mm BCD) ---
        public float SkirtBaseZMM                { get; set; } = -88.000f;
        public float SkirtFlangeThickMM          { get; set; } =   7.000f;
        public float SkirtBcdRadiusMM            { get; set; } =  86.000f;
        public float SkirtInnerRadiusMM          { get; set; } =  77.500f;
        public float SkirtOuterRadiusMM          { get; set; } =  96.000f;
        public float MountBoltHoleRadiusMM       { get; set; } =   3.300f;

        public float SkinOuterRadiusMM           => InnerSphereRadiusMM + HermeticWallThickMM;
        public float RibOuterRadiusMM            => SkinOuterRadiusMM + IsogridRibHeightMM;
    }

    public sealed class N2OSphereTankOuterField : IImplicit
    {
        private readonly N2OSphereTankParameters m_p;
        private readonly GeodesicIsogrid m_isogrid;
        private readonly AeroSegmentGroup[] m_skirtStruts;

        public N2OSphereTankOuterField(N2OSphereTankParameters p)
        {
            m_p = p;
            m_isogrid = new GeodesicIsogrid(p.IsogridFrequency, 0.5f * (p.SkinOuterRadiusMM + p.RibOuterRadiusMM));
            m_skirtStruts = BuildTrabecularMountingSkirt(p);
        }

        private static AeroSegmentGroup[] BuildTrabecularMountingSkirt(N2OSphereTankParameters prm)
        {
            var groups = new List<AeroSegmentGroup>();
            float zBase = prm.SkirtBaseZMM + 0.5f * prm.SkirtFlangeThickMM;
            float rBcd  = prm.SkirtBcdRadiusMM;
            float rTank = prm.SkinOuterRadiusMM - 1.2f;

            for (int k = 0; k < 6; k++)
            {
                float thPad = (30.0f + k * 60.0f) * (MathF.PI / 180.0f);
                foreach (float da in new[] { -22.0f, +22.0f })
                {
                    float thTop = thPad + da * (MathF.PI / 180.0f);
                    float angWrap = MathF.Atan2(MathF.Sin(thTop), MathF.Cos(thTop)) * (180.0f / MathF.PI);
                    Vector3 pPad = new Vector3(rBcd * MathF.Cos(thPad), rBcd * MathF.Sin(thPad), zBase);
                    if (MathF.Abs(angWrap) < 18.0f)
                    {
                        float zHi = -25.0f, rHi = MathF.Sqrt(rTank * rTank - zHi * zHi);
                        Vector3 pTop  = new Vector3(rHi * MathF.Cos(thTop), rHi * MathF.Sin(thTop), zHi);
                        Vector3 pCtrl = new Vector3((rBcd + 3.0f) * MathF.Cos(0.5f * (thPad + thTop)), (rBcd + 3.0f) * MathF.Sin(0.5f * (thPad + thTop)), -50.0f);
                        groups.Add(AeroSegmentGroup.CreateBoneArch(pPad, pCtrl, pTop, 3.6f, 2.7f, 3.6f, 5));
                    }
                    else
                    {
                        float zTop = -27.0f, rTop = MathF.Sqrt(rTank * rTank - zTop * zTop);
                        Vector3 pTop  = new Vector3(rTop * MathF.Cos(thTop), rTop * MathF.Sin(thTop), zTop);
                        Vector3 pCtrl = new Vector3(85.5f * MathF.Cos(0.5f * (thPad + thTop)), 85.5f * MathF.Sin(0.5f * (thPad + thTop)), -54.0f);
                        groups.Add(AeroSegmentGroup.CreateBoneArch(pPad, pCtrl, pTop, 3.6f, 2.7f, 3.6f, 4));
                    }
                }

                // Inner radial brace tying each M6 pad cleanly to the lower sphere belly
                float zBelly = -58.0f, rBelly = MathF.Sqrt(rTank * rTank - zBelly * zBelly);
                groups.Add(AeroSegmentGroup.CreateBoneArch(
                    new Vector3((rBcd - 5.0f) * MathF.Cos(thPad), (rBcd - 5.0f) * MathF.Sin(thPad), zBase),
                    new Vector3(70.5f * MathF.Cos(thPad), 70.5f * MathF.Sin(thPad), -73.0f),
                    new Vector3(rBelly * MathF.Cos(thPad), rBelly * MathF.Sin(thPad), zBelly),
                    3.2f, 2.4f, 3.4f, 4));
            }

            // 6x Upper & 6x Lower Polar Gusset Ribs
            for (int k = 0; k < 6; k++)
            {
                float thU = k * (MathF.PI / 3.0f);
                groups.Add(AeroSegmentGroup.CreateBoneArch(
                    new Vector3(44.0f * MathF.Cos(thU), 44.0f * MathF.Sin(thU), 66.0f),
                    new Vector3(26.0f * MathF.Cos(thU), 26.0f * MathF.Sin(thU), 92.0f),
                    new Vector3(15.5f * MathF.Cos(thU), 15.5f * MathF.Sin(thU), prm.TopPortFaceZMM - 3.5f),
                    2.8f, 2.1f, 2.5f, 4));

                float thL = (30.0f + k * 60.0f) * (MathF.PI / 180.0f);
                groups.Add(AeroSegmentGroup.CreateBoneArch(
                    new Vector3(15.5f * MathF.Cos(thL), 15.5f * MathF.Sin(thL), prm.BotPortFaceZMM + 3.5f),
                    new Vector3(26.0f * MathF.Cos(thL), 26.0f * MathF.Sin(thL), -84.0f),
                    new Vector3(44.0f * MathF.Cos(thL), 44.0f * MathF.Sin(thL), -64.0f),
                    2.8f, 2.1f, 2.5f, 4));
            }
            return groups.ToArray();
        }

        public float fSignedDistance(in Vector3 pRaw)
        {
            Vector3 p = AeroSdf.PhaseShift(pRaw);
            var prm = m_p;
            float r3D = p.Length();
            float rXY = MathF.Sqrt(p.X * p.X + p.Y * p.Y);
            float rBoss = prm.PortBsp.BossOuterRadiusMM;

            // 1. Continuous hermetic spherical-ogive pressure shell
            float dSkin = AeroSdf.SdSelfSupportingSphere(p, prm.SkinOuterRadiusMM);
            float dTank = dSkin;

            // 2. Frequency-4 Geodesic Spherical Isogrid + Girth Thrust Ring (Z = -27 mm)
            if (r3D > prm.SkinOuterRadiusMM - 3.5f && r3D < prm.RibOuterRadiusMM + 6.0f && p.Z < 74.0f && p.Z > -42.0f)
            {
                Vector3 uDir = p / MathF.Max(r3D, 1e-5f);
                float hAboveSkin = Math.Clamp(r3D - prm.SkinOuterRadiusMM, 0.0f, prm.IsogridRibHeightMM);
                float halfW = prm.IsogridRibHalfWidthMM + 0.10f - 0.07f * hAboveSkin;

                float dIsoSurf  = m_isogrid.EvalRibSurfaceDistance(uDir, halfW, 0.55f);
                float dIsoOuter = AeroSdf.SdSelfSupportingSphere(p, prm.RibOuterRadiusMM);
                float dLatBand  = MathF.Max(-27.0f - p.Z, p.Z - 64.5f);
                float dIsogrid  = MathF.Max(MathF.Max(dIsoSurf, dIsoOuter), dLatBand);

                float rGirth = MathF.Sqrt(prm.SkinOuterRadiusMM * prm.SkinOuterRadiusMM - 27.0f * 27.0f) - 0.5f;
                float dGirthRing = AeroSdf.SdTorusZ(p, -27.0f, rGirth, 4.8f);

                dTank = AeroSdf.SmoothMin(dSkin, dIsogrid, 0.75f);
                dTank = AeroSdf.SmoothMin(dTank, dGirthRing, 2.2f);
            }

            // 3. Three 1/2" BSP (G 1/2) reinforced port bosses with 45° outer chamfers
            float dBossTop = AeroSdf.SdCylinderZ(p, 0.0f, 0.0f, 70.0f, prm.TopPortFaceZMM, rBoss);
            dBossTop = MathF.Max(dBossTop, ((p.Z - (prm.TopPortFaceZMM - 0.80f)) + (rXY - rBoss)) * 0.7071f);

            float dBossBot = AeroSdf.SdCylinderZ(p, 0.0f, 0.0f, prm.BotPortFaceZMM, -70.0f, rBoss);
            dBossBot = MathF.Max(dBossBot, (((prm.BotPortFaceZMM + 0.80f) - p.Z) + (rXY - rBoss)) * 0.7071f);

            float dBossQd = AeroSdf.SdCylinderX(p, 0.0f, prm.QdPortCenterZMM, 52.0f, prm.QdPortFaceXMM, rBoss);
            float rQdYZ = MathF.Sqrt(p.Y * p.Y + (p.Z - prm.QdPortCenterZMM) * (p.Z - prm.QdPortCenterZMM));
            dBossQd = MathF.Max(dBossQd, ((p.X - (prm.QdPortFaceXMM - 0.80f)) + (rQdYZ - rBoss)) * 0.7071f);
            float dQdSupport = AeroSdf.SdTeardropPortX(p, 0.0f, prm.QdPortCenterZMM - 4.0f, 52.0f, prm.QdPortFaceXMM - 3.0f, rBoss * 0.85f);
            dBossQd = AeroSdf.SmoothMin(dBossQd, MathF.Max(dQdSupport, p.Z - prm.QdPortCenterZMM), 2.5f);

            dTank = AeroSdf.SmoothMin(dTank, dBossTop, 3.8f);
            dTank = AeroSdf.SmoothMin(dTank, dBossBot, 3.8f);
            dTank = AeroSdf.SmoothMin(dTank, dBossQd,  4.2f);

            // 4. Scalloped 6-point mounting skirt ring + AABB-culled trabecular A-frame struts
            float zSkirtTop = prm.SkirtBaseZMM + prm.SkirtFlangeThickMM;
            float dSkirtRing = MathF.Max(
                AeroSdf.SdCylinderZ(p, 0.0f, 0.0f, prm.SkirtBaseZMM, zSkirtTop, prm.SkirtOuterRadiusMM),
                -AeroSdf.SdCylinderZ(p, 0.0f, 0.0f, prm.SkirtBaseZMM - 2.0f, zSkirtTop + 2.0f, prm.SkirtInnerRadiusMM));
            float thMod = MathF.Abs(AeroSdf.WrapSym(MathF.Atan2(p.Y, p.X), MathF.PI / 3.0f));
            float ringScallop = 4.5f * MathF.Exp(-MathF.Pow(thMod / 0.24f, 2.0f));
            dSkirtRing = MathF.Max(dSkirtRing, rXY - (prm.SkirtOuterRadiusMM - ringScallop));

            float dStruts = AeroSegmentGroup.EvalSmoothUnion(m_skirtStruts, p, dTank, 3.2f);
            float dSolid = AeroSdf.SmoothMin(AeroSdf.SmoothMin(dTank, dStruts, 3.2f), dSkirtRing, 3.0f);

            // Precision flat datum planes
            dSolid = MathF.Max(dSolid, p.Z - prm.TopPortFaceZMM);
            dSolid = MathF.Max(dSolid, prm.BotPortFaceZMM - p.Z);
            dSolid = MathF.Max(dSolid, p.X - prm.QdPortFaceXMM);
            if (rXY > 38.0f) dSolid = MathF.Max(dSolid, prm.SkirtBaseZMM - p.Z);

            return dSolid;
        }
    }

    public sealed class N2OSphereTankInternalVoidField : IImplicit
    {
        private readonly N2OSphereTankParameters m_p;
        public N2OSphereTankInternalVoidField(N2OSphereTankParameters p) { m_p = p; }

        public float fSignedDistance(in Vector3 pRaw)
        {
            Vector3 p = AeroSdf.PhaseShift(pRaw);
            var prm = m_p;
            var bsp = prm.PortBsp;
            float rXY = MathF.Sqrt(p.X * p.X + p.Y * p.Y);

            float dCavity = AeroSdf.SdSelfSupportingSphere(p, prm.InnerSphereRadiusMM);

            // Port 1: Top 1/2" BSP Solenoid Vent
            float zTopBot = prm.TopPortFaceZMM - bsp.ThreadDepthMM;
            float dTopTap = AeroSdf.SdCylinderZ(p, 0, 0, zTopBot, prm.TopPortFaceZMM + 4.0f, bsp.TapDrillRadiusMM);
            float dTopThr = AeroSdf.SdCylinderZ(p, 0, 0, 70.0f, zTopBot + 2.0f, bsp.RecommendedThroatRadiusMM);
            float dTopLead = MathF.Max((((prm.TopPortFaceZMM - bsp.LeadInChamferMM) - p.Z) + (rXY - (bsp.TapDrillRadiusMM + bsp.LeadInChamferMM))) * 0.7071f,
                                       (prm.TopPortFaceZMM - 2.0f) - p.Z);

            // Port 2: Bottom 1/2" BSP Main Engine Feed
            float zBotTop = prm.BotPortFaceZMM + bsp.ThreadDepthMM;
            float dBotTap = AeroSdf.SdCylinderZ(p, 0, 0, prm.BotPortFaceZMM - 4.0f, zBotTop, bsp.TapDrillRadiusMM);
            float dBotThr = AeroSdf.SdCylinderZ(p, 0, 0, zBotTop - 2.0f, -68.0f, bsp.RecommendedThroatRadiusMM);
            float dBotLead = MathF.Max(((p.Z - (prm.BotPortFaceZMM + bsp.LeadInChamferMM)) + (rXY - (bsp.TapDrillRadiusMM + bsp.LeadInChamferMM))) * 0.7071f,
                                       p.Z - (prm.BotPortFaceZMM + 2.0f));

            // Port 3: Lower Side +X 1/2" BSP Quick Disconnect Fill (45° teardrop conduit)
            float xQdIn = prm.QdPortFaceXMM - bsp.ThreadDepthMM;
            float rQdYZ = MathF.Sqrt(p.Y * p.Y + (p.Z - prm.QdPortCenterZMM) * (p.Z - prm.QdPortCenterZMM));
            float dQdTap = AeroSdf.SdCylinderX(p, 0, prm.QdPortCenterZMM, xQdIn, prm.QdPortFaceXMM + 4.0f, bsp.TapDrillRadiusMM);
            float dQdCon = AeroSdf.SdTeardropPortX(p, 0, prm.QdPortCenterZMM, 48.0f, xQdIn + 2.0f, bsp.RecommendedThroatRadiusMM);
            float dQdLead = MathF.Max((((prm.QdPortFaceXMM - bsp.LeadInChamferMM) - p.X) + (rQdYZ - (bsp.TapDrillRadiusMM + bsp.LeadInChamferMM))) * 0.7071f,
                                      (prm.QdPortFaceXMM - 2.0f) - p.X);

            float dFluid = AeroSdf.SmoothMin(dCavity, MathF.Min(dTopThr, MathF.Min(dBotThr, dQdCon)), 2.2f);
            dFluid = MathF.Min(dFluid, MathF.Min(MathF.Min(dTopTap, dTopLead), MathF.Min(dBotTap, dBotLead)));
            dFluid = MathF.Min(dFluid, MathF.Min(dQdTap, dQdLead));

            // Preserve 4 monolithic anti-vortex baffle vanes inside bottom motor outlet
            float dVaneX = AeroSdf.SdRoundedBox(p, new Vector3(0, 0, -71.0f), new Vector3(14.5f, 1.25f, 6.0f), 0.50f);
            float dVaneY = AeroSdf.SdRoundedBox(p, new Vector3(0, 0, -71.0f), new Vector3(1.25f, 14.5f, 6.0f), 0.50f);
            float dVanes = MathF.Max(MathF.Min(dVaneX, dVaneY), -AeroSdf.SdCylinderZ(p, 0, 0, -80.0f, -60.0f, 3.80f));
            dFluid = MathF.Max(dFluid, -dVanes);

            // 6x M6 mounting bolt holes on Ø 172 mm BCD
            float dBolts = 1e6f;
            for (int k = 0; k < 6; k++)
            {
                float th = (30.0f + k * 60.0f) * (MathF.PI / 180.0f);
                float dH = AeroSdf.SdCylinderZ(p, prm.SkirtBcdRadiusMM * MathF.Cos(th), prm.SkirtBcdRadiusMM * MathF.Sin(th),
                    prm.SkirtBaseZMM - 3.0f, prm.SkirtBaseZMM + prm.SkirtFlangeThickMM + 3.0f, prm.MountBoltHoleRadiusMM);
                if (dH < dBolts) dBolts = dH;
            }
            return MathF.Min(dFluid, dBolts);
        }
    }

    public sealed class N2OSphereFluidCoreField : IImplicit
    {
        private readonly N2OSphereTankParameters m_p;
        public N2OSphereFluidCoreField(N2OSphereTankParameters p) { m_p = p; }

        public float fSignedDistance(in Vector3 pRaw)
        {
            Vector3 p = AeroSdf.PhaseShift(pRaw);
            var prm = m_p;
            float rThr = prm.PortBsp.RecommendedThroatRadiusMM;
            float dCavity  = AeroSdf.SdSelfSupportingSphere(p, prm.InnerSphereRadiusMM);
            float dTopPort = AeroSdf.SdCylinderZ(p, 0, 0, 70.0f, prm.TopPortFaceZMM, rThr);
            float dBotPort = AeroSdf.SdCylinderZ(p, 0, 0, prm.BotPortFaceZMM, -68.0f, rThr);
            float dQdPort  = AeroSdf.SdTeardropPortX(p, 0, prm.QdPortCenterZMM, 48.0f, prm.QdPortFaceXMM, rThr);

            float dFluid = AeroSdf.SmoothMin(dCavity, MathF.Min(dTopPort, MathF.Min(dBotPort, dQdPort)), 2.0f);
            float dVaneX = AeroSdf.SdRoundedBox(p, new Vector3(0, 0, -71.0f), new Vector3(14.5f, 1.25f, 6.0f), 0.50f);
            float dVaneY = AeroSdf.SdRoundedBox(p, new Vector3(0, 0, -71.0f), new Vector3(1.25f, 14.5f, 6.0f), 0.50f);
            float dVanes = MathF.Max(MathF.Min(dVaneX, dVaneY), -AeroSdf.SdCylinderZ(p, 0, 0, -80.0f, -60.0f, 3.80f));
            dFluid = MathF.Max(dFluid, -dVanes);

            dFluid = MathF.Max(dFluid, p.Z - prm.TopPortFaceZMM);
            dFluid = MathF.Max(dFluid, prm.BotPortFaceZMM - p.Z);
            dFluid = MathF.Max(dFluid, p.X - prm.QdPortFaceXMM);
            return dFluid;
        }
    }

    public sealed class N2OTankExternalFittingsField : IImplicit
    {
        private readonly N2OSphereTankParameters m_p;
        public N2OTankExternalFittingsField(N2OSphereTankParameters p) { m_p = p; }

        public float fSignedDistance(in Vector3 pRaw)
        {
            Vector3 p = AeroSdf.PhaseShift(pRaw);
            var prm = m_p;

            float zT = prm.TopPortFaceZMM + 0.8f;
            float dTopSol = MathF.Min(
                MathF.Min(AeroSdf.SdHexPrismZ(p, 0, 0, 13.5f, zT, zT + 9.0f), AeroSdf.SdCylinderZ(p, 0, 0, zT + 8.0f, zT + 18.0f, 10.0f)),
                MathF.Min(AeroSdf.SdRoundedBox(p, new Vector3(0, 0, zT + 31.0f), new Vector3(15.0f, 15.0f, 14.0f), 2.0f),
                          AeroSdf.SdCylinderX(p, 0, zT + 14.0f, 8.0f, 24.0f, 6.5f)));

            float zB = prm.BotPortFaceZMM - 0.8f;
            float dBotFeed = MathF.Min(AeroSdf.SdHexPrismZ(p, 0, 0, 13.5f, zB - 9.0f, zB), AeroSdf.SdCylinderZ(p, 0, 0, zB - 28.0f, zB - 8.0f, 8.5f));

            float xQ = prm.QdPortFaceXMM + 0.8f, zQ = prm.QdPortCenterZMM;
            float dQdCoup = MathF.Min(
                MathF.Min(AeroSdf.SdHexPrismX(p, 0, zQ, 13.5f, xQ, xQ + 9.0f), AeroSdf.SdCylinderX(p, 0, zQ, xQ + 9.0f, xQ + 28.0f, 14.2f)),
                AeroSdf.SdCylinderX(p, 0, zQ, xQ + 27.0f, xQ + 40.0f, 9.5f));

            return MathF.Min(dTopSol, MathF.Min(dBotFeed, dQdCoup));
        }
    }

    public static class N2OSphereTankRunner
    {
        public static void Run()
        {
            var param = new N2OSphereTankParameters { VoxelSizeMM = Library.fVoxelSizeMM };

            BBox3 bTank  = new BBox3(new Vector3(-100.0f, -100.0f, -106.0f), new Vector3(100.0f, 100.0f, 116.0f));
            BBox3 bFluid = new BBox3(new Vector3( -78.0f,  -78.0f, -104.0f), new Vector3( 96.0f,  78.0f, 114.0f));
            BBox3 bFit   = new BBox3(new Vector3( -28.0f,  -28.0f, -135.0f), new Vector3(142.0f,  28.0f, 162.0f));

            Library.Log("1/4 Voxelizing Al6061 Spherical N2O Tank (PicoGK.Aero Engine)...");
            using Voxels vOuter = new Voxels(new N2OSphereTankOuterField(param), bTank);
            using Voxels vVoid  = new Voxels(new N2OSphereTankInternalVoidField(param), bTank);
            using Voxels vTank  = vOuter - vVoid;

            Library.Log("2/4 Voxelizing N2O Fluid Core & 3x 1/2\" BSP Reference Fittings...");
            using Voxels vFluid = new Voxels(new N2OSphereFluidCoreField(param), bFluid);
            using Voxels vFit   = new Voxels(new N2OTankExternalFittingsField(param), bFit);

            Library.Log("3/4 Running PicoGK.Aero Automated Clearance Audits...");
            float volFitTankClash = vFit.fClashVolumeMM3(vTank);

            string outDir = Path.Combine(AppContext.BaseDirectory, "Output_STL");
            Directory.CreateDirectory(outDir);

            Library.Log($"4/4 Exporting QEM-Optimized Watertight .STL + .3MF ({param.ExportPreset.Name}, <= {param.ExportPreset.MaxErrorMM * 1000.0:F0} um)...");
            var rTank  = vTank.SaveOptimizedStl (Path.Combine(outDir, "N2OSphereTank_Al6061_Isogrid.stl"), param.ExportPreset, bAlsoSave3mf: true);
            var rFluid = vFluid.SaveOptimizedStl(Path.Combine(outDir, "N2OSphereTank_FluidCore_N2O.stl"),  param.ExportPreset, bAlsoSave3mf: true);
            var rFit   = vFit.SaveOptimizedStl  (Path.Combine(outDir, "N2OSphereTank_Fittings_Ref.stl"),   param.ExportPreset, bAlsoSave3mf: true);

            Vector3 dims = rTank.MaxBounds - rTank.MinBounds;
            double volFluidL = rFluid.VolumeMM3 / 1_000_000.0;
            double n2oFillKg = volFluidL * 0.85 * AeroMaterial.N2O_Liq_20C.DensityGPerCm3;

            var sb = new StringBuilder();
            sb.AppendLine("============================================================================================================================================");
            sb.AppendLine($" PicoGK.Aero — HIGH-PRESSURE SPHERICAL N2O TANK (Voxel = {param.VoxelSizeMM:F3} mm | QEM = {param.ExportPreset.Name} <= {param.ExportPreset.MaxErrorMM*1000:F0} um)");
            sb.AppendLine($" Tank Envelope: {dims.X:F1} x {dims.Y:F1} x {dims.Z:F1} mm | Internal Vol = {volFluidL:F3} L | N2O @85% = {n2oFillKg:F2} kg | Dry Al6061 = {rTank.MassGrams(AeroMaterial.Al6061_RAM2):F1} g");
            sb.AppendLine("============================================================================================================================================");
            sb.AppendLine(rTank.FormatSummary(AeroMaterial.Al6061_RAM2));
            sb.AppendLine(rFluid.FormatSummary(AeroMaterial.N2O_Liq_20C));
            sb.AppendLine(rFit.FormatSummary(AeroMaterial.SS316L));
            sb.AppendLine("--------------------------------------------------------------------------------------------------------------------------------------------");
            sb.AppendLine(" AUTOMATED PICOGK.AERO AUDITS:");
            sb.AppendLine($"   3x 1/2\" BSP Fittings vs Tank/Skirt Collision : {volFitTankClash:F4} mm³  [{(volFitTankClash == 0f ? "PASS - ZERO COLLISION" : "FAIL")}]");
            sb.AppendLine($"   Monolithic Al6061 Tank Single Watertight     : Open/NM={rTank.OpenBoundaryEdges}/{rTank.NonManifoldEdges} | Shells={rTank.ConnectedShells} | VolDiff={rTank.VolumeDiffPct:F4}%  [{(rTank.IsWatertight2Manifold && rTank.ConnectedShells == 1 ? "PASS 100%" : "FAIL")}]");
            sb.AppendLine($"   Fluid Core Single Connected Volume           : Open/NM={rFluid.OpenBoundaryEdges}/{rFluid.NonManifoldEdges} | Shells={rFluid.ConnectedShells} | VolDiff={rFluid.VolumeDiffPct:F4}%  [{(rFluid.IsWatertight2Manifold && rFluid.ConnectedShells == 1 ? "PASS 100%" : "FAIL")}]");
            sb.AppendLine("============================================================================================================================================");

            File.WriteAllText(Path.Combine(outDir, "N2OSphereTank_Continuity_Report.txt"), sb.ToString());
            Console.WriteLine();
            Console.WriteLine(sb.ToString());
            Library.Log("Completed Al6061 Spherical N2O Tank via PicoGK.Aero!");
        }
    }
}
