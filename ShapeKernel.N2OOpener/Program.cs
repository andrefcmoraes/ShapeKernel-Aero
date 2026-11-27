// =============================================================================
// ShapeKernel.N2OOpener — Hermetic 8g N2O Cartridge Opener (Isogrid 60° + 3x O-Ring)
// Zero-Boilerplate ShapeKernel + PicoGK.Aero Implementation!
// Run: dotnet run -c Release -- 0.120 --exit
// =============================================================================

using System;
using System.IO;
using System.Text;
using PicoGK;
using ShapeKernel;

namespace ShapeKernel.N2OOpener
{
    public static class Program
    {
        public static void Main(string[] args)
        {
            Sh.Run(args, fDefaultVoxelMM: 0.120f, outDir =>
            {
                Console.WriteLine("========================================================================");
                Console.WriteLine("  SHAPEKERNEL v2.0 — HERMETIC ISOGRID 60° 8g N2O CARTRIDGE OPENER       ");
                Console.WriteLine($"  Voxel: {Library.fVoxelSizeMM:F3} mm | Triple O-Ring (AS568-010/011/017) | 1/4\" Stub");
                Console.WriteLine("========================================================================");

                var opener = new HermeticN2OOpener(new N2OOpenerSpec());
                Console.WriteLine($"  Isogrid Lattice: {opener.Isogrid.CircumferentialBays} bays x {opener.Isogrid.IntegerRows} exact equilateral 60° rows " +
                                  $"(Z = {opener.Isogrid.StartZMM:F1}..{opener.Isogrid.AlignedEndZMM:F1} mm)");

                using var asm = opener.voxConstructAssembly();

                // 1-line QEM-optimized watertight .STL + .3MF exports via ShapeKernel + PicoGK.Aero (10 um Metrological!)
                var rBody  = Sh.ExportPart(asm.BodyMetal,      Path.Combine(outDir, "N2OOpener_Body_Metal.stl"),     AeroMaterial.AlSi10Mg, QemPreset.Metrological);
                var rCap   = Sh.ExportPart(asm.DriveCap,       Path.Combine(outDir, "N2OOpener_DriveCap_M22.stl"),   AeroMaterial.AlSi10Mg, QemPreset.Metrological);
                var rSeals = Sh.ExportPart(asm.TripleSealsCad, Path.Combine(outDir, "N2OOpener_Seals_3xORings.stl"), AeroMaterial.AlSi10Mg, QemPreset.Metrological);
                var rCart  = Sh.ExportPart(asm.Cartridge8gRef, Path.Combine(outDir, "N2OOpener_Cartridge8g_Ref.stl"),AeroMaterial.SS316L,   QemPreset.Metrological);
                var rFluid = Sh.ExportPart(asm.GasFluidCore,   Path.Combine(outDir, "N2OOpener_FluidCore_N2O.stl"),  AeroMaterial.AlSi10Mg, QemPreset.Metrological);

                var dfa = asm.DfaAudit;
                double bodyAlG  = asm.BodyMetal.fMassGrams(AeroMaterial.AlSi10Mg, out double bodyCm3);
                double bodySsG  = asm.BodyMetal.fMassGrams(AeroMaterial.SS316L, out _);
                double capAlG   = asm.DriveCap.fMassGrams(AeroMaterial.AlSi10Mg, out double capCm3);
                double capSsG   = asm.DriveCap.fMassGrams(AeroMaterial.SS316L, out _);

                var sb = new StringBuilder();
                sb.AppendLine("====================================================================================");
                sb.AppendLine("  SHAPEKERNEL v2.0 — HERMETIC 8g N2O OPENER (ISOGRID 60° + TRIPLE O-RING) AUDIT     ");
                sb.AppendLine("====================================================================================");
                sb.AppendLine($"  Voxel Resolution       : {Library.fVoxelSizeMM:F3} mm");
                sb.AppendLine($"  Isogrid Lattice        : {opener.Isogrid.CircumferentialBays} bays x {opener.Isogrid.IntegerRows} exact 60° rows");
                sb.AppendLine($"  Body Volume & Mass     : {bodyCm3:F3} cm³ | AlSi10Mg = {bodyAlG:F2} g | 316L SS = {bodySsG:F2} g");
                sb.AppendLine($"  Drive Cap Volume & Mass: {capCm3:F3} cm³ | AlSi10Mg = {capAlG:F2} g | 316L SS = {capSsG:F2} g");
                sb.AppendLine($"  Total Metal Assembly   : AlSi10Mg = {bodyAlG + capAlG:F2} g | 316L SS = {bodySsG + capSsG:F2} g");
                sb.AppendLine("------------------------------------------------------------------------------------");
                sb.AppendLine("  AUTOMATED DFA & POSITIVE PIERCING AUDIT (PicoGK.Aero Boolean Clash)");
                sb.AppendLine("------------------------------------------------------------------------------------");
                sb.AppendLine($"  1. Cartridge Drop-In Sweep Clash : {dfa.DropInBlockVolMM3:F4} mm³  [{(dfa.DropInBlockVolMM3 <= 0.001f ? "PASS" : "FAIL")}]");
                sb.AppendLine($"  2. Upper Vessel Sleeve Clash     : {dfa.SleeveClashVolMM3:F4} mm³  [{(dfa.SleeveClashVolMM3 <= 0.001f ? "PASS" : "FAIL")}]");
                sb.AppendLine($"  3. Positive Lance Foil Breach    : {dfa.PositiveLancePierceVolMM3:F3} mm³  [{(dfa.PositiveLancePierceVolMM3 >= 10.0f ? "PASS" : "FAIL")}]");
                sb.AppendLine($"  4. M22 Drive Cap vs Body Clash   : {dfa.CapBodyClashVolMM3:F4} mm³  [{(dfa.CapBodyClashVolMM3 <= 0.001f ? "PASS" : "FAIL")}]");
                sb.AppendLine($"  5. M22 Drive Cap vs Cart Clash   : {dfa.CapCartridgeClashVolMM3:F4} mm³  [{(dfa.CapCartridgeClashVolMM3 <= 0.001f ? "PASS" : "FAIL")}]");
                sb.AppendLine($"  OVERALL DFA VERDICT              : {(dfa.AllChecksPassed ? "ALL 5 CHECKS PASSED (100%)" : "CHECK REQUIRED")}");
                sb.AppendLine("------------------------------------------------------------------------------------");
                sb.AppendLine(rBody.FormatSummary(AeroMaterial.AlSi10Mg));
                sb.AppendLine(rCap.FormatSummary(AeroMaterial.AlSi10Mg));
                sb.AppendLine(rSeals.FormatSummary(AeroMaterial.AlSi10Mg));
                sb.AppendLine(rCart.FormatSummary(AeroMaterial.SS316L));
                sb.AppendLine(rFluid.FormatSummary(AeroMaterial.AlSi10Mg));
                sb.AppendLine("====================================================================================");

                string repText = sb.ToString();
                Console.WriteLine(repText);
                File.WriteAllText(Path.Combine(outDir, "N2OOpener_Audit_Report.txt"), repText, Encoding.UTF8);
            });
        }
    }
}
