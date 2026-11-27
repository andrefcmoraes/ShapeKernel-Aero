// =============================================================================
// ShapeKernel v2.0 — Modern Micro Jet Electric Ducted Fan (EDF) Engine:
//   - MicroEdfSpec     (Parametric presets for E88 8520 & E88 716 micro motors)
//   - MicroJetEdf      (3D Swept Scimitar NACA-Cambered Fan Rotor + Ogive Spinner,
//                       5 Counter-Cambered Deswirl Stators, E88 Motor Pod + Wire Tunnel,
//                       Elliptical Intake Bellmouth, Converging Jet Exhaust Nozzle &
//                       Conformal 60° Equilateral Aerospace Isogrid Outer Duct!)
// =============================================================================

using System;
using System.Numerics;
using System.Runtime.CompilerServices;
using PicoGK;

namespace ShapeKernel
{
    /// <summary>
    /// Full parametric aerospace specification for a Micro Jet EDF (Electric Ducted Fan).
    /// Includes ready-to-use presets for E88 drone coreless motors (8520 and 716).
    /// </summary>
    public sealed class MicroEdfSpec
    {
        // --- E88 Coreless Motor Dimensions ---
        public string MotorModel              { get; set; } = "E88-8520";
        public float MotorDiaMM               { get; set; } =  8.50f;
        public float MotorLengthMM            { get; set; } = 20.00f;
        public float MotorShaftDiaMM          { get; set; } =  1.00f;
        public float MotorShaftStickoutMM     { get; set; } =  5.00f;
        public float MotorFitClearanceMM      { get; set; } =  0.16f; // Radial/diametral press-fit allowance

        // --- Fan Duct & Converging Jet Nozzle Geometry (Z = 0 Inlet -> Z = TotalLengthMM Exhaust) ---
        public float FanThroatRadiusMM        { get; set; } = 15.00f; // Ø 30.0 mm Micro-EDF
        public float IntakeLipFlareMM         { get; set; } =  2.10f; // Elliptical bellmouth intake radius flare
        public float IntakeLengthMM           { get; set; } =  6.00f;
        public float NozzleStartZMM           { get; set; } = 22.00f;
        public float NozzleExitRadiusMM       { get; set; } = 12.75f; // ~82% FSA high-velocity jet exit
        public float TotalLengthMM            { get; set; } = 46.00f;
        public float DuctSkinWallMM           { get; set; } =  1.05f; // Continuous hermetic aerodynamic inner duct

        // --- Conformal 60° Equilateral Aerospace Isogrid on Duct Exterior ---
        public float IsogridRibHeightMM       { get; set; } =  1.35f;
        public float IsogridRibWidthMM        { get; set; } =  0.88f;
        public int   IsogridCircumBays        { get; set; } = 14;
        public float IsogridStartZMM          { get; set; } =  6.20f;
        public float IsogridEndZMM            { get; set; } = 42.80f;

        // --- Central Motor Pod & Aerodynamic Tailcone ---
        public float PodWallThickMM           { get; set; } =  1.20f;
        public float PodStartZMM              { get; set; } = 14.40f; // Clean axial gap behind rotor hub
        public float TailconeEndZMM           { get; set; } = 44.50f;
        public float HubRadiusMM              => 0.5f * (MotorDiaMM + MotorFitClearanceMM) + PodWallThickMM; // ~5.53 mm

        // --- Modern XAERO-Inspired 7-Blade Swept Rotor (Clean Radial Root + Subtle Forward Arc) ---
        public int   BladeCount               { get; set; } =  7;     // Clean micro-EDF blade spacing (coprime to 5 stators!)
        public float RotorCenterZMM           { get; set; } = 10.60f;
        public float RotorHubStartZMM         { get; set; } =  7.20f;
        public float RotorHubEndZMM           { get; set; } = 13.70f;
        public float SpinnerTipZMM            { get; set; } =  1.40f; // Crisp CNC-style conical EDF nose spinner
        public float TipClearanceMM           { get; set; } =  0.42f; // Safe clearance inside Ø 30 mm shroud
        public float BladeRootChordMM         { get; set; } =  5.40f;
        public float BladeTipChordMM          { get; set; } =  6.80f; // Clean tapered wide-chord EDF blade
        public float BladeRootPitchDeg        { get; set; } = 46.0f;  // Clean root stagger (zero spiral pinch!)
        public float BladeTipPitchDeg         { get; set; } = 24.0f;  // Aerodynamic free-vortex tip angle
        public float BladeMaxCamberRatio      { get; set; } =  0.052f; // Subtle realistic EDF airfoil camber
        public float RotationDirSign          { get; set; } = -1.0f;  // -1 = CCW looking into front intake

        // --- Counter-Cambered Deswirl Stator Vanes (Outlet Guide Vanes) ---
        public int   StatorCount              { get; set; } =  5;
        public float StatorStartZMM           { get; set; } = 16.40f;
        public float StatorEndZMM             { get; set; } = 26.20f;
        public float StatorThickMM            { get; set; } =  1.05f;

        /// <summary>Preset tuned for E88 8520 coreless motor (Ø 8.5 × 20 mm, Ø 1.0 mm shaft) inside a Ø 30 mm Micro-EDF.</summary>
        public static MicroEdfSpec E88_8520() => new();

        /// <summary>Ultra-compact preset tuned for E88 716 coreless motor (Ø 7.0 × 16 mm, Ø 0.8 mm shaft) inside a Ø 26 mm Micro-EDF.</summary>
        public static MicroEdfSpec E88_716() => new()
        {
            MotorModel = "E88-716",
            MotorDiaMM = 7.00f,
            MotorLengthMM = 16.00f,
            MotorShaftDiaMM = 0.80f,
            FanThroatRadiusMM = 13.00f,
            NozzleExitRadiusMM = 11.05f,
            TotalLengthMM = 40.00f,
            NozzleStartZMM = 19.50f,
            IsogridEndZMM = 37.00f,
            IsogridCircumBays = 12,
            PodStartZMM = 13.80f,
            TailconeEndZMM = 38.80f,
            BladeRootChordMM = 5.60f,
            BladeTipChordMM = 6.80f,
            StatorStartZMM = 15.60f,
            StatorEndZMM = 24.00f
        };
    }

    /// <summary>Automated DFA clearance audit metrics for the Micro Jet EDF assembly.</summary>
    public readonly struct MicroEdfDfaReport
    {
        public readonly float RotorVsDuctClashMM3;
        public readonly float MotorVsDuctClashMM3;
        public readonly float RotorShaftEngageMM3;

        public bool AllPassed => RotorVsDuctClashMM3 <= 0.001f && MotorVsDuctClashMM3 <= 0.001f;

        public MicroEdfDfaReport(float rotorDuct, float motorDuct, float shaftEngage)
        {
            RotorVsDuctClashMM3 = rotorDuct;
            MotorVsDuctClashMM3 = motorDuct;
            RotorShaftEngageMM3 = shaftEngage;
        }
    }

    /// <summary>Complete synthesized voxel assembly of the Micro Jet EDF.</summary>
    public sealed class MicroEdfAssembly : IDisposable
    {
        public Voxels DuctIsogrid   { get; }
        public Voxels Rotor7Blade   { get; }
        public Voxels MotorE88Ref   { get; }
        public MicroEdfDfaReport DfaAudit { get; }

        internal MicroEdfAssembly(Voxels duct, Voxels rotor, Voxels motor, MicroEdfDfaReport dfa)
        {
            DuctIsogrid = duct;
            Rotor7Blade = rotor;
            MotorE88Ref = motor;
            DfaAudit = dfa;
        }

        public void Dispose()
        {
            DuctIsogrid.Dispose();
            Rotor7Blade.Dispose();
            MotorE88Ref.Dispose();
        }
    }

    /// <summary>
    /// High-level ShapeKernel generator for a Modern Micro Jet EDF with:
    ///   - 3D Scimitar-Swept Wide-Chord Cambered Fan Blades + Ogive Spinner
    ///   - Counter-Cambered Deswirl Stator Vanes + E88 Motor Pod + Wire Tunnel + Tailcone
    ///   - Conformal 60° Equilateral Triangular Aerospace Isogrid Duct Shell!
    /// </summary>
    public sealed class MicroJetEdf
    {
        public MicroEdfSpec Spec { get; }

        public MicroJetEdf(MicroEdfSpec? spec = null)
        {
            Spec = spec ?? MicroEdfSpec.E88_8520();
        }

        // --- Aerodynamic Inner Duct Contour R_inner(z): Elliptical Bellmouth -> Fan Shroud -> Converging Jet Nozzle ---
        [MethodImpl(MethodImplOptions.AggressiveInlining)]
        public float EvalDuctInnerRadius(float z)
        {
            var s = Spec;
            if (z <= s.IntakeLengthMM)
            {
                // Smooth quarter-ellipse bellmouth intake lip (zero separation!)
                float u = Math.Clamp(z / MathF.Max(s.IntakeLengthMM, 0.5f), 0.0f, 1.0f);
                float bell = 1.0f - MathF.Sqrt(MathF.Max(0.0f, 1.0f - (1.0f - u) * (1.0f - u)));
                // Actually smooth tangent at u=1: y = 1 - sqrt(1 - (1-u)^2) -> 1 at u=0, 0 at u=1 with zero slope at u=1!
                return s.FanThroatRadiusMM + s.IntakeLipFlareMM * (1.0f - MathF.Sqrt(MathF.Max(0.0f, 1.0f - (1.0f - u) * (1.0f - u))));
            }
            if (z >= s.NozzleStartZMM)
            {
                // Smooth quintic converging jet exhaust nozzle
                float u = AeroSdf.QuinticStep((z - s.NozzleStartZMM) / MathF.Max(s.TotalLengthMM - s.NozzleStartZMM, 1.0f));
                return s.FanThroatRadiusMM + (s.NozzleExitRadiusMM - s.FanThroatRadiusMM) * u;
            }
            return s.FanThroatRadiusMM;
        }

        // --- Outer Skin Radius R_skin(z) with Smooth Rounded Aerodynamic Intake Leading Edge ---
        [MethodImpl(MethodImplOptions.AggressiveInlining)]
        public float EvalDuctSkinOuterRadius(float z)
        {
            var s = Spec;
            float rIn = EvalDuctInnerRadius(z);
            float baseSkin = rIn + s.DuctSkinWallMM;
            // Thickened aerodynamic cowl fairing at intake lip tapering smoothly into Isogrid bay
            if (z < s.IntakeLengthMM + 2.5f)
            {
                float u = Math.Clamp(z / (s.IntakeLengthMM + 2.5f), 0.0f, 1.0f);
                float lipThick = 1.15f * MathF.Sin(MathF.PI * MathF.Pow(u, 0.65f));
                return MathF.Max(baseSkin, s.FanThroatRadiusMM + s.DuctSkinWallMM + 0.55f + lipThick);
            }
            return baseSkin;
        }

        // --- 1. Conformal 60° Isogrid Duct + 5 Curved Deswirl Stators + E88 Motor Pod + Tailcone ---
        public float EvalDuctAssemblySdf(in Vector3 pRaw)
        {
            Vector3 p = AeroSdf.PhaseShift(pRaw);
            var s = Spec;
            float r = MathF.Sqrt(p.X * p.X + p.Y * p.Y);
            float theta = MathF.Atan2(p.Y, p.X);

            // A. Aerodynamic Duct Inner/Outer Wall with Rounded Bellmouth Leading Edge
            float zClamped = Math.Clamp(p.Z, 0.0f, s.TotalLengthMM);
            float rIn = EvalDuctInnerRadius(zClamped);
            float rSkin = EvalDuctSkinOuterRadius(zClamped);
            float rRibOut = rSkin + s.IsogridRibHeightMM;

            // Approximate wall slope cos(alpha) so wall thickness stays Lipschitz-accurate along nozzle cone
            float dzEps = 0.25f;
            float drdz = (EvalDuctInnerRadius(Math.Min(s.TotalLengthMM, zClamped + dzEps))
                        - EvalDuctInnerRadius(Math.Max(0.0f, zClamped - dzEps))) / (2.0f * dzEps);
            float invSlope = 1.0f / MathF.Sqrt(1.0f + drdz * drdz);

            // Smooth rounded leading-edge torus at Z = 1.1 mm + smooth skin body
            float rLipCenter = s.FanThroatRadiusMM + 0.5f * s.IntakeLipFlareMM + 0.85f;
            float dLipTorus = AeroSdf.SdTorusZ(p, 1.35f, rLipCenter, 1.35f);

            float dWallRadial = MathF.Max((rIn - r) * invSlope, (r - rSkin) * invSlope);
            float dDuctZ = MathF.Max(1.0f - p.Z, p.Z - s.TotalLengthMM);
            float dSkin = SdfOps.SdBox2D(dWallRadial, dDuctZ);
            dSkin = AeroSdf.SmoothMin(dSkin, dLipTorus, 0.90f);

            // Ensure aerodynamic inner intake throat stays cleanly carved through the leading-edge lip
            float dInletCarve = SdfOps.SdBox2D(r - rIn, MathF.Max(-2.0f - p.Z, p.Z - (s.TotalLengthMM + 2.0f)));
            dSkin = MathF.Max(dSkin, -dInletCarve);

            // B. Conformal 60° Equilateral Triangular Aerospace Isogrid wrapped over the curved nozzle duct!
            float rRef = 0.5f * (s.FanThroatRadiusMM + s.NozzleExitRadiusMM) + s.DuctSkinWallMM + 0.5f * s.IsogridRibHeightMM;
            float aPitch = (2.0f * MathF.PI * rRef) / s.IsogridCircumBays;
            float hRow = aPitch * 0.8660254f; // Exact 60° equilateral altitude
            int nRows = Math.Max(2, (int)MathF.Round((s.IsogridEndZMM - s.IsogridStartZMM) / hRow));
            float zIsoEnd = s.IsogridStartZMM + nRows * hRow;

            // Unwrap in normalized circumferential-axial conformal coordinates (sArc = rRef * theta, zRel = p.Z - start)
            float sArc = rRef * theta;
            float zRel = p.Z - s.IsogridStartZMM;
            float hAboveSkin = Math.Clamp((r - rSkin) * invSlope, 0.0f, s.IsogridRibHeightMM);
            float hw = 0.5f * s.IsogridRibWidthMM + 0.06f - 0.08f * hAboveSkin;

            float uPlus  = sArc * 0.8660254f - zRel * 0.5f;
            float uMinus = sArc * 0.8660254f + zRel * 0.5f;
            float dRibPlus  = MathF.Abs(AeroSdf.WrapSym(uPlus,  hRow)) - hw;
            float dRibMinus = MathF.Abs(AeroSdf.WrapSym(uMinus, hRow)) - hw;
            float dRibRing  = MathF.Abs(AeroSdf.WrapSym(zRel,   hRow)) - hw;

            // Crisp framing rings at front & rear edges of the Isogrid bay
            float dFrontRing = MathF.Abs(p.Z - s.IsogridStartZMM) - (hw + 0.35f);
            float dRearRing  = MathF.Abs(p.Z - zIsoEnd) - (hw + 0.35f);

            float dIso2D = AeroSdf.SmoothMin(AeroSdf.SmoothMin(dRibPlus, dRibMinus, 0.24f), dRibRing, 0.24f);
            dIso2D = AeroSdf.SmoothMin(dIso2D, MathF.Min(dFrontRing, dRearRing), 0.28f);

            float dIsoBandR = MathF.Max((rSkin - 0.35f - r) * invSlope, (r - rRibOut) * invSlope);
            float dIsoBandZ = MathF.Max((s.IsogridStartZMM - 0.55f) - p.Z, p.Z - (zIsoEnd + 0.55f));
            float dIsogrid = MathF.Max(dIso2D, SdfOps.SdBox2D(dIsoBandR, dIsoBandZ));

            float dDuct = AeroSdf.SmoothMin(dSkin, dIsogrid, 0.30f);

            // C. Central E88 Coreless Motor Pod + Smooth Aerodynamic Exhaust Tailcone
            float rHub = s.HubRadiusMM;
            float zPodEnd = s.PodStartZMM + s.MotorLengthMM;
            float rPodAtZ;
            if (p.Z <= zPodEnd)
            {
                rPodAtZ = rHub;
            }
            else
            {
                // Sleek parabolic jet exhaust tailcone plug!
                float uCone = Math.Clamp((p.Z - zPodEnd) / MathF.Max(s.TailconeEndZMM - zPodEnd, 1.0f), 0.0f, 1.0f);
                rPodAtZ = rHub * MathF.Pow(1.0f - uCone * uCone, 0.80f);
            }
            float dPodOuter = SdfOps.SdBox2D(r - rPodAtZ, MathF.Max(s.PodStartZMM - p.Z, p.Z - s.TailconeEndZMM));

            // D. 5 Counter-Cambered Swept Deswirl Stator Vanes (Connecting Pod to Duct!)
            float dStators = 1e6f;
            float stPeriod = (2.0f * MathF.PI) / s.StatorCount;
            float thFold = AeroSdf.WrapSym(theta, stPeriod); // [-stPeriod/2, +stPeriod/2]
            float spanU = Math.Clamp((r - rHub) / MathF.Max(s.FanThroatRadiusMM - rHub, 1.0f), 0.0f, 1.0f);

            // Gentle acoustic sweep along span
            float zSt0 = s.StatorStartZMM + 1.35f * spanU;
            float zSt1 = s.StatorEndZMM + 0.70f * spanU;
            float chordSt = zSt1 - zSt0;
            float xiSt = (p.Z - zSt0) / MathF.Max(chordSt, 1.0f);

            // Counter-swirl camber arc opposing rotor rotation dirRot (straightens exhaust swirl into pure axial jet!)
            float xiC = Math.Clamp(xiSt, 0.0f, 1.0f);
            float camberArcMM = -s.RotationDirSign * 1.95f * MathF.Sin(MathF.PI * xiC) * (0.45f + 0.55f * spanU);
            // Airfoil thickness envelope (thickest at 30% chord, tapered LE/TE)
            float halfTSt = 0.5f * s.StatorThickMM * (0.35f + 0.95f * MathF.Sqrt(MathF.Max(xiC, 0.005f)) * (1.0f - 0.68f * xiC));
            // Thicken bottom stator (#0 at theta ≈ 0) slightly? Keep all 5 symmetric & carve wire slot along bottom (+X) vane!
            float sPerpSt = r * thFold - camberArcMM;
            float dStChord = MathF.Max(zSt0 - p.Z, p.Z - zSt1);
            float dStSpan  = MathF.Max((rHub - 0.9f) - r, r - (EvalDuctInnerRadius(Math.Clamp(p.Z, 0, s.TotalLengthMM)) + 0.9f));
            dStators = SdfOps.SdBox2D(SdfOps.SdBox2D(MathF.Abs(sPerpSt) - halfTSt, dStChord), dStSpan);

            // Smooth structural fillets bonding stators to both duct wall and motor pod!
            float dSolid = AeroSdf.SmoothMin(dDuct, dPodOuter, 0.55f);
            dSolid = AeroSdf.SmoothMin(dSolid, dStators, 0.65f);

            // E. Subtract E88 Motor Press-Fit Cavity + Front Shaft Pass-Through + Rear Cooling/Wire Vent!
            float rMotorBore = 0.5f * (s.MotorDiaMM + s.MotorFitClearanceMM);
            // Motor slides in from the front (Z = PodStartZ -> PodStartZ + MotorLengthMM) with rear retention stop!
            float dMotorBore = AeroSdf.SdCylinderZ(p, 0.0f, 0.0f, s.PodStartZMM - 1.5f, zPodEnd, rMotorBore);
            // Rear ventilation & power wire exit port out through tailcone center (Ø 4.0 mm)
            float dWireRear = AeroSdf.SdCylinderZ(p, 0.0f, 0.0f, zPodEnd - 1.0f, s.TailconeEndZMM + 2.0f, 2.00f);

            return MathF.Max(dSolid, -MathF.Min(dMotorBore, dWireRear));
        }

        // --- 2. Modern XAERO-Inspired 7-Blade Swept Rotor + Conical EDF Spinner ---
        public float EvalRotorSdf(in Vector3 pRaw)
        {
            Vector3 p = AeroSdf.PhaseShift(pRaw);
            var s = Spec;
            float r = MathF.Sqrt(p.X * p.X + p.Y * p.Y);
            float theta = MathF.Atan2(p.Y, p.X);

            // A. Sleek CNC-Style Truncated Conical EDF Spinner + Cylindrical Rotor Hub
            float rHub = s.HubRadiusMM;
            float rHubAtZ;
            if (p.Z < s.RotorHubStartZMM)
            {
                float uSpin = Math.Clamp((p.Z - s.SpinnerTipZMM) / MathF.Max(s.RotorHubStartZMM - s.SpinnerTipZMM, 1.0f), 0.0f, 1.0f);
                // Straight conical EDF spinner with crisp 1.15 mm flat nose tip (like XAERO machined aluminum cone!)
                float rNoseTip = 1.15f;
                rHubAtZ = rNoseTip + (rHub - rNoseTip) * MathF.Pow(uSpin, 0.92f);
            }
            else
            {
                rHubAtZ = rHub;
            }
            float dHub = SdfOps.SdBox2D(r - rHubAtZ, MathF.Max(s.SpinnerTipZMM - p.Z, p.Z - s.RotorHubEndZMM));
            // Subtle nose tip edge chamfer
            float dNoseCh = ((s.SpinnerTipZMM + 0.30f) - p.Z) + (r - 1.15f);
            dHub = MathF.Max(dHub, dNoseCh * 0.7071f);

            // B. XAERO-Inspired 7-Blade Swept Airfoil Fan Blades (Zero Center Pinch / Single Clean Forward Arc!)
            float rTip = s.FanThroatRadiusMM - s.TipClearanceMM;
            float spanLen = MathF.Max(rTip - rHub, 1.0f);
            float spanU = Math.Clamp((r - rHub) / spanLen, 0.0f, 1.0f);

            // 1. Smooth free-vortex pitch twist: 46° at hub -> 24° at tip
            float betaRad = (s.BladeRootPitchDeg + (s.BladeTipPitchDeg - s.BladeRootPitchDeg) * MathF.Pow(spanU, 0.85f)) * (MathF.PI / 180.0f);
            float sinB = MathF.Sin(betaRad);
            float cosB = MathF.Cos(betaRad);

            // 2. Clean XAERO Forward-Swept Arc:
            //    Exits hub radially straight (sweep = 0, dsweep/du = 0 -> ZERO wrong concavity near hub!)
            //    and curves gently forward (+dirRot) toward the outer blade tip!
            float dirRot = s.RotationDirSign;
            float sweepRotRad = 0.13f * spanU * spanU;
            float axialLeanMM = -0.35f * MathF.Sin(MathF.PI * spanU);

            // Fold azimuth onto nearest of N blades (exact rotational symmetry)
            float bladePeriod = (2.0f * MathF.PI) / s.BladeCount;
            float dTheta = AeroSdf.WrapSym(theta - dirRot * sweepRotRad, bladePeriod);

            // Local cylindrical coordinates aligned with rotation direction sRot = dirRot * r * dTheta
            float sRot = dirRot * r * dTheta;
            float zLoc = p.Z - (s.RotorCenterZMM + axialLeanMM);

            // Orthonormal airfoil section frame:
            //   uChord: LE (-halfChord, front -Z & forward +sRot) -> TE (+halfChord, rear +Z & aft -sRot)
            //   vNorm : +vNorm points toward front intake (-Z, suction surface); -vNorm = concave pressure surface!
            float uChord =  zLoc * sinB - sRot * cosB;
            float vNorm  = -zLoc * cosB - sRot * sinB;

            // Clean XAERO blade planform: gently widens from root to ~68% span, crisp squared-off aerodynamic tip!
            float chord = s.BladeRootChordMM
                        + (s.BladeTipChordMM - s.BladeRootChordMM) * MathF.Sin(0.68f * MathF.PI * spanU)
                        - 0.35f * MathF.Pow(Math.Max(0.0f, spanU - 0.85f) / 0.15f, 2.0f);
            float halfChord = 0.5f * MathF.Max(chord, 2.0f);
            float xi = Math.Clamp((uChord + halfChord) / MathF.Max(chord, 1.0f), 0.0f, 1.0f);

            // Crisp NACA 4-digit cambered EDF airfoil (convex front suction / concave rear pressure scoop)
            float camber = s.BladeMaxCamberRatio * chord * 4.0f * xi * (1.0f - xi);
            float tcRatio = 0.115f - 0.045f * spanU; // Sleek thin high-RPM EDF blade (11.5% root -> 7.0% tip)
            float nacaHalfT = 5.0f * tcRatio * chord * (
                0.2969f * MathF.Sqrt(MathF.Max(xi, 1e-4f))
                - 0.1260f * xi
                - 0.3516f * xi * xi
                + 0.2843f * xi * xi * xi
                - 0.1015f * xi * xi * xi * xi);
            nacaHalfT = MathF.Max(nacaHalfT, 0.26f);

            float dAirfoilNorm  = MathF.Abs(vNorm - camber) - nacaHalfT;
            float dAirfoilChord = MathF.Abs(uChord) - halfChord;
            float dBlade2D = SdfOps.SdBox2D(dAirfoilNorm, dAirfoilChord);

            // Bound radially from deep inside hub out to exact rTip
            float dSpanBound = MathF.Max((rHub - 1.5f) - r, r - rTip);
            float dBlades = SdfOps.SdBox2D(dBlade2D, dSpanBound);

            // Keep blade trailing edges strictly clear of motor pod front face
            dBlades = MathF.Max(dBlades, p.Z - (s.RotorHubEndZMM + 0.10f));

            // Clean root fillet welding all 7 blades onto the conical spinner hub
            float dRotor = AeroSdf.SmoothMin(dHub, dBlades, 0.42f);

            // C. Subtract Precision E88 Press-Fit Motor Shaft Bore
            float rShaftBore = 0.5f * s.MotorShaftDiaMM + 0.04f;
            float dShaftHole = AeroSdf.SdCylinderZ(p, 0.0f, 0.0f, s.RotorHubEndZMM - (s.MotorShaftStickoutMM + 0.5f), s.RotorHubEndZMM + 1.5f, rShaftBore);
            return MathF.Max(dRotor, -dShaftHole);
        }

        // --- 3. Reference E88 Coreless Motor CAD (Body + Front Boss + Output Shaft) ---
        public float EvalMotorE88RefSdf(in Vector3 pRaw)
        {
            Vector3 p = AeroSdf.PhaseShift(pRaw);
            var s = Spec;
            float zFront = s.PodStartZMM + 0.25f; // +0.25 mm seated clearance inside pod
            float zRear  = zFront + s.MotorLengthMM - 0.30f;
            float dCan   = AeroSdf.SdCylinderZ(p, 0.0f, 0.0f, zFront, zRear, 0.5f * s.MotorDiaMM);
            float dShaft = AeroSdf.SdCylinderZ(p, 0.0f, 0.0f, zFront - s.MotorShaftStickoutMM, zFront + 1.0f, 0.5f * s.MotorShaftDiaMM);
            return MathF.Min(dCan, dShaft);
        }

        /// <summary>Synthesizes all 3 bodies via OpenVDB and runs automated DFA clearance audits!</summary>
        public MicroEdfAssembly voxConstructAssembly()
        {
            var s = Spec;
            float padR = s.FanThroatRadiusMM + s.IntakeLipFlareMM + s.DuctSkinWallMM + s.IsogridRibHeightMM + 3.0f;

            BBox3 bDuct  = new(new Vector3(-padR, -padR, -1.5f), new Vector3(padR, padR, s.TotalLengthMM + 1.5f));
            BBox3 bRotor = new(new Vector3(-(s.FanThroatRadiusMM + 1f), -(s.FanThroatRadiusMM + 1f), 0.5f),
                               new Vector3( (s.FanThroatRadiusMM + 1f),  (s.FanThroatRadiusMM + 1f), s.RotorHubEndZMM + 1.5f));
            BBox3 bMotor = new(new Vector3(-(0.5f * s.MotorDiaMM + 1.5f), -(0.5f * s.MotorDiaMM + 1.5f), s.PodStartZMM - s.MotorShaftStickoutMM - 1f),
                               new Vector3( (0.5f * s.MotorDiaMM + 1.5f),  (0.5f * s.MotorDiaMM + 1.5f), s.PodStartZMM + s.MotorLengthMM + 1.5f));

            Voxels vDuct  = new(new LambdaField(p => EvalDuctAssemblySdf(p)), bDuct);
            Voxels vRotor = new(new LambdaField(p => EvalRotorSdf(p)),        bRotor);
            Voxels vMotor = new(new LambdaField(p => EvalMotorE88RefSdf(p)),  bMotor);

            // Automated DFA clearance audits via PicoGK.Aero!
            float clashRotorDuct = vRotor.fClashVolumeMM3(vDuct);
            float clashMotorDuct = vMotor.fClashVolumeMM3(vDuct);
            float clashMotorRot  = vMotor.fClashVolumeMM3(vRotor);

            return new MicroEdfAssembly(vDuct, vRotor, vMotor,
                new MicroEdfDfaReport(clashRotorDuct, clashMotorDuct, clashMotorRot));
        }
    }
}
