using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace KaraKonak.Kurucu
{
    // Ust menuden tek tikla oyunu .exe ya da .app olarak cikarir (Cikti klasorune)
    public static class Derleme
    {
        [MenuItem("Kara Konak/Windows icin cikar (.exe)", priority = 40)]
        static void Windows() => Cikar(BuildTarget.StandaloneWindows64, "Cikti/Windows/KaraKonak.exe", "Windows Build Support (Mono)");

        [MenuItem("Kara Konak/Mac icin cikar (.app)", priority = 41)]
        static void Mac() => Cikar(BuildTarget.StandaloneOSX, "Cikti/Mac/KaraKonak.app", "Mac Build Support (Mono)");

        static void Cikar(BuildTarget h, string yol, string modul)
        {
            if (!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Standalone, h))
            {
                EditorUtility.DisplayDialog("Kara Konak", "Bu platform icin Unity modulu kurulu degil.\n\nUnity Hub > Installs > 6000.3 yanindaki disli > Add modules > " + modul, "Tamam"); return;
            }
            if (!File.Exists(SahneKurucu.SahneYolu)) SahneKurucu.Kur(false);
            Directory.CreateDirectory(Path.GetDirectoryName(yol));
            var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { SahneKurucu.SahneYolu }, locationPathName = yol, target = h, targetGroup = BuildTargetGroup.Standalone, options = BuildOptions.None });
            if (r.summary.result == BuildResult.Succeeded) { EditorUtility.RevealInFinder(yol); Debug.Log("Oyun hazir: " + yol); }
            else EditorUtility.DisplayDialog("Kara Konak", "Cikarma basarisiz oldu (" + r.summary.totalErrors + " hata). Alttaki Console penceresindeki kirmizi satirlari bana gonder.", "Tamam");
        }
    }
}
