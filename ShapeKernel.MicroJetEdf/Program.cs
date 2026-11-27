// =============================================================================
// ShapeKernel.MicroJetEdf — Ø 30 mm Modern Micro Jet EDF for E88 Coreless Motor
//   - 7-Blade 3D Scimitar Swept NACA-Cambered Rotor + Ogive Spinner
//   - Conformal 60° Aerospace Isogrid Jet Duct + 5 Curved Deswirl Stators
//   - E88 (8520) Motor Pod + Aerodynamic Tailcone + Automated DFA Clash Audit
// Run: dotnet run --project ShapeKernel.MicroJetEdf -c Release -- 0.100 --exit
// =============================================================================

using System;
using System.IO;
using System.Text;
using PicoGK;
using ShapeKernel;

bool use716 = Array.Exists(args, a => a.Equals("--716", StringComparison.OrdinalIgnoreCase));
var spec = use716 ? MicroEdfSpec.E88_716() : MicroEdfSpec.E88_8520();

Sh.Run(args, fDefaultVoxelMM: 0.100f, outDir =>
{
    Console.WriteLine("========================================================================");
    Console.WriteLine($"  SHAPEKERNEL v2.0 — MICRO JET EDF (Ø {2f * spec.FanThroatRadiusMM:F0} mm) FOR {spec.MotorModel} MOTOR");
    Console.WriteLine($"  Voxel: {Library.fVoxelSizeMM:F3} mm | {spec.BladeCount}x 3D Scimitar Blades | {spec.StatorCount}x Curved Stators | 60° Isogrid Duct");
    Console.WriteLine("========================================================================");

    var edf = new MicroJetEdf(spec);
    using var asm = edf.voxConstructAssembly();

    var rDuct  = Sh.ExportPart(asm.DuctIsogrid, Path.Combine(outDir, "MicroEDF_Duct_Isogrid.stl"), AeroMaterial.AlSi10Mg, QemPreset.Metrological);
    var rRotor = Sh.ExportPart(asm.Rotor7Blade, Path.Combine(outDir, "MicroEDF_Rotor_7Blade.stl"), AeroMaterial.AlSi10Mg, QemPreset.Metrological);
    var rMotor = Sh.ExportPart(asm.MotorE88Ref, Path.Combine(outDir, "MicroEDF_Motor_E88_Ref.stl"), AeroMaterial.SS316L,   QemPreset.Metrological);

    double ductAlG  = asm.DuctIsogrid.fMassGrams(AeroMaterial.AlSi10Mg, out double ductCm3);
    double rotorAlG = asm.Rotor7Blade.fMassGrams(AeroMaterial.AlSi10Mg, out double rotorCm3);
    // Estimate lightweight SLA/PA12 nylon print mass (rho ≈ 1.05 g/cm³) for actual E88 micro-drone test flight!
    double ductPa12G  = ductCm3 * 1.05;
    double rotorPa12G = rotorCm3 * 1.05;

    var dfa = asm.DfaAudit;
    var sb = new StringBuilder();
    sb.AppendLine("====================================================================================");
    sb.AppendLine($"  SHAPEKERNEL v2.0 — MICRO JET EDF (Ø {2f * spec.FanThroatRadiusMM:F0} mm, Motor {spec.MotorModel}) AUDIT");
    sb.AppendLine("====================================================================================");
    sb.AppendLine($"  Voxel Resolution       : {Library.fVoxelSizeMM:F3} mm");
    sb.AppendLine($"  Duct Isogrid Volume    : {ductCm3:F3} cm³ | PA12/Resin = {ductPa12G:F2} g | AlSi10Mg = {ductAlG:F2} g");
    sb.AppendLine($"  {spec.BladeCount}-Blade Rotor Volume  : {rotorCm3:F3} cm³ | PA12/Resin = {rotorPa12G:F2} g | AlSi10Mg = {rotorAlG:F2} g");
    sb.AppendLine($"  Total Printed EDF Mass : PA12/Resin = {ductPa12G + rotorPa12G:F2} g | AlSi10Mg = {ductAlG + rotorAlG:F2} g");
    sb.AppendLine("------------------------------------------------------------------------------------");
    sb.AppendLine("  AUTOMATED DFA CLEARANCE AUDIT (PicoGK.Aero Boolean Clash)");
    sb.AppendLine("------------------------------------------------------------------------------------");
    sb.AppendLine($"  1. {spec.BladeCount}-Blade Rotor vs Isogrid Duct Clash: {dfa.RotorVsDuctClashMM3:F4} mm³  [{(dfa.RotorVsDuctClashMM3 <= 0.001f ? "PASS" : "FAIL")}]");
    sb.AppendLine($"  2. E88 Motor vs Central Pod Clash      : {dfa.MotorVsDuctClashMM3:F4} mm³  [{(dfa.MotorVsDuctClashMM3 <= 0.001f ? "PASS" : "FAIL")}]");
    sb.AppendLine($"  OVERALL DFA VERDICT                    : {(dfa.AllPassed ? "ALL CHECKS PASSED (100%)" : "CHECK REQUIRED")}");
    sb.AppendLine("------------------------------------------------------------------------------------");
    sb.AppendLine(rDuct.FormatSummary(AeroMaterial.AlSi10Mg));
    sb.AppendLine(rRotor.FormatSummary(AeroMaterial.AlSi10Mg));
    sb.AppendLine(rMotor.FormatSummary(AeroMaterial.SS316L));
    sb.AppendLine("====================================================================================");

    string report = sb.ToString();
    Console.WriteLine(report);
    File.WriteAllText(Path.Combine(outDir, "MicroEDF_Audit_Report.txt"), report, Encoding.UTF8);
});
