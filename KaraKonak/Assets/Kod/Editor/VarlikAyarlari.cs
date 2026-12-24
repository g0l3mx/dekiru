using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace KaraKonak.Kurucu
{
    // Unity bir dosyayi ice aktarirken dogru ayari kendiliginden verir.
    // Neden: 500 dokunun ayarini elle yapmamak icin. (_N: normal haritasi, _M: puruz/metal, _R: renk)
    public class VarlikAyarlari : AssetPostprocessor
    {
        public override uint GetVersion() => 3;

        static readonly HashSet<string> alfali = new HashSet<string> { "Hayalet_Etek", "Sac_Kart", "Lamba_5", "Hayalet_Elbise" };

        void OnPreprocessTexture()
        {
            var t = (TextureImporter)assetImporter; string p = assetPath, ad = Path.GetFileNameWithoutExtension(p);
            if (p.StartsWith("Assets/Resources/Arayuz/"))
            {
                t.textureType = TextureImporterType.Default; t.sRGBTexture = true; t.alphaIsTransparency = true; t.npotScale = TextureImporterNPOTScale.None; t.mipmapEnabled = false; t.wrapMode = TextureWrapMode.Clamp;
                t.maxTextureSize = 2048; t.textureCompression = TextureImporterCompression.CompressedHQ; return;
            }
            if (!p.StartsWith("Assets/Dokular/")) return;
            if (p.EndsWith(".hdr"))
            {
                t.textureShape = TextureImporterShape.TextureCube; t.generateCubemap = TextureImporterGenerateCubemap.Cylindrical; t.sRGBTexture = false; t.mipmapEnabled = true; t.maxTextureSize = 2048; t.textureCompression = TextureImporterCompression.CompressedHQ; t.wrapMode = TextureWrapMode.Clamp; return;
            }
            t.mipmapEnabled = true; t.maxTextureSize = 2048; t.anisoLevel = p.Contains("/Yuzey/") || p.Contains("/Hali/") || p.Contains("/Bahce/") ? 8 : 4; t.textureCompression = TextureImporterCompression.Compressed; t.streamingMipmaps = true;
            if (ad == "Fener_Cerezi") { t.sRGBTexture = false; t.wrapMode = TextureWrapMode.Clamp; t.streamingMipmaps = false; return; }
            if (ad.EndsWith("_N")) { t.textureType = TextureImporterType.NormalMap; return; }
            if (ad.EndsWith("_M")) { t.sRGBTexture = false; return; }
            t.sRGBTexture = true;
            string ks = ad.EndsWith("_R") ? ad.Substring(0, ad.Length - 2) : ad;
            if (p.EndsWith(".png") && (p.Contains("/Cikartma/") || alfali.Contains(ks) || ks.StartsWith("Alev"))) t.alphaIsTransparency = true;
            if (p.Contains("/Cikartma/") || ks.StartsWith("Alev")) t.wrapMode = TextureWrapMode.Clamp;
            if (alfali.Contains(ks)) { t.mipMapsPreserveCoverage = true; t.alphaTestReferenceValue = 0.4f; }
        }

        static bool Bizim(string p) => p.StartsWith("Assets/Modeller/");

        void OnPreprocessModel()
        {
            if (!Bizim(assetPath)) return;
            var m = (ModelImporter)assetImporter; string ad = Path.GetFileNameWithoutExtension(assetPath); bool hayalet = ad == "Hayalet";
            m.globalScale = 1f; m.useFileScale = true; m.preserveHierarchy = true; m.sortHierarchyByName = false;
            m.importCameras = false; m.importLights = false; m.importVisibility = false; m.importConstraints = false; m.importBlendShapes = hayalet; m.importBlendShapeNormals = ModelImporterNormals.Calculate;
            m.importNormals = ModelImporterNormals.Import; m.importTangents = ModelImporterTangents.CalculateMikk; m.swapUVChannels = false; m.generateSecondaryUV = false; m.weldVertices = true; m.addCollider = false;
            m.meshCompression = ModelImporterMeshCompression.Off; m.isReadable = ad == "EvCarpisma" || ad == "Bahce" || ad == "Ev" || ad == "Olcu";
            m.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription; m.materialLocation = ModelImporterMaterialLocation.InPrefab;
            m.animationType = hayalet ? ModelImporterAnimationType.Generic : ModelImporterAnimationType.None; m.importAnimation = hayalet;
            if (hayalet) { m.avatarSetup = ModelImporterAvatarSetup.NoAvatar; m.optimizeGameObjects = false; m.resampleCurves = true; m.animationCompression = ModelImporterAnimationCompression.KeyframeReduction; m.maxBonesPerVertex = 4; }
        }

        static readonly HashSet<string> birKez = new HashSet<string> { "Sersem", "Yakala", "Baglan" };

        void OnPreprocessAnimation()
        {
            if (!Bizim(assetPath) || Path.GetFileNameWithoutExtension(assetPath) != "Hayalet") return;
            var m = (ModelImporter)assetImporter; var k = m.defaultClipAnimations;
            foreach (var c in k) { int i = c.name.LastIndexOf('|'); if (i >= 0) c.name = c.name.Substring(i + 1); c.loopTime = !birKez.Contains(c.name); c.loopPose = false; }
            m.clipAnimations = k;
        }

        void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith("Assets/Resources/Sesler/")) return;
            var a = (AudioImporter)assetImporter; var s = a.defaultSampleSettings; long boy = new FileInfo(assetPath).Exists ? new FileInfo(assetPath).Length : 0;
            // Uzun sesler bellekte sikisik durur, kisalar hemen calsin diye acilir
            s.loadType = boy > 170000 ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad; s.compressionFormat = AudioCompressionFormat.Vorbis; s.quality = 0.75f;
            a.defaultSampleSettings = s; a.forceToMono = false;
        }
    }
}
