// =============================================================================
// ENTRY POINT: HIGH-PRESSURE SPHERICAL N2O TANK — Al6061 L-PBF GEODESIC ISOGRID
// Architecture : Ø 150 mm Spherical Pressure Vessel (~1.83 L, MEOP 75 bar) with
//                Frequency-4 Exact Geodesic Spherical Isogrid, 45° Self-Supporting
//                Internal Polar Ogive, 4-Vane Anti-Vortex Baffle & 6-Point A-Frame
//                Trabecular Mounting Skirt
// Material     : 3D-Printed Aluminum 6061 (6061-RAM2 / Al6061-T6, rho=2.70 g/cm³)
// Ports (3x)   : 1/2" BSP (G 1/2 ISO 228-1, Ø 18.65 mm tap-drill, Ø 32 mm spotface)
//                  1. Top (+Z)    : Solenoid Pressure Relief Valve Outlet
//                  2. Bottom (-Z) : Main Engine Feed Outlet
//                  3. Lower (+X)  : Quick Disconnect (QD) Fill Inlet
// =============================================================================

using System;
using System.Globalization;
using System.IO;
using PicoGK;

namespace Leap71.OrganicN2OSphereTank
{
    internal class Program
    {
        private static void Main(string[] args)
        {
            float fVoxelSizeMM = 0.520f;
            if (args.Length > 0 && float.TryParse(args[0], NumberStyles.Float, CultureInfo.InvariantCulture, out float fCustomVoxel))
            {
                fVoxelSizeMM = Math.Clamp(fCustomVoxel, 0.20f, 1.00f);
            }

            string strOutputDir = Path.Combine(AppContext.BaseDirectory, "Output_STL");
            Directory.CreateDirectory(strOutputDir);
            string strLogFile = Path.Combine(strOutputDir, "PicoGK.log");

            Console.WriteLine("========================================================================");
            Console.WriteLine(" HIGH-PRESSURE SPHERICAL N2O TANK — Al6061 L-PBF GEODESIC ISOGRID");
            Console.WriteLine(" 3x 1/2\" BSP Ports (Solenoid Vent + Motor Feed + QD Fill) + 6x M6 Skirt");
            Console.WriteLine($" Voxel Size: {fVoxelSizeMM:F3} mm | Output: {strOutputDir}");
            Console.WriteLine("========================================================================");

            bool bEndWithTask = Array.Exists(args, a => a.Equals("--exit", StringComparison.OrdinalIgnoreCase));

            try
            {
                Library.Go(
                    fVoxelSizeMM,
                    N2OSphereTankRunner.Run,
                    strLogFile,
                    bEndAppWithTask: bEndWithTask
                );
            }
            catch (Exception ex)
            {
                Console.Error.WriteLine($"[PicoGK Error] {ex.Message}");
                throw;
            }
        }
    }
}
