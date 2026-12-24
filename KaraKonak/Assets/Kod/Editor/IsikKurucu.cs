using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

namespace KaraKonak.Kurucu
{
    // Lambalar, mumlar, pencereden giren ay isigi, sis, gokyuzu, yansimalar ve aynalar.
    // Butun isik degerleri gercek birimdedir (kandela / luks); kameranin pozu sabit (EV 2.6): mum isiginin rahat gorundugu, karanligin karanlik kaldigi deger.
    public class IsikKurucu
    {
        readonly SahneKurucu.Veri v; readonly MalzemeKurucu mal; readonly Transform kok;
        public int lamba, mum, pencere, sonda, ayna; public Light ay; public Volume hacim;

        static readonly Color Akkor = new Color(1f, 0.79f, 0.56f), MumRengi = new Color(1f, 0.66f, 0.36f), AtesRengi = new Color(1f, 0.52f, 0.22f), AyRengi = new Color(0.60f, 0.74f, 1f);

        public IsikKurucu(SahneKurucu.Veri v, MalzemeKurucu mal, Transform kok) { this.v = v; this.mal = mal; this.kok = kok; }

        // ------------------------------------------------------------------ tek isik
        static Light Isik(Transform ust, string ad, LightType tur, Vector3 yer, float guc, float menzil, Color renk, int golge, float yaricap, float sis)
        {
            var g = new GameObject(ad); g.transform.SetParent(ust, false); g.transform.position = yer;
            var h = g.AddHDLight(tur); var l = g.GetComponent<Light>();
            l.lightUnit = tur == LightType.Directional ? LightUnit.Lux : LightUnit.Candela; l.intensity = guc; l.range = menzil; l.useColorTemperature = false; l.color = renk;
            h.shapeRadius = yaricap; h.affectsVolumetric = sis > 0f; h.volumetricDimmer = sis;
            h.EnableShadows(golge >= 0);
            if (golge >= 0)
            {
                // Golge isik yandiginda bir kez cizilir; kapi oynayinca yenilenir. Boylece onlarca golgeli isik ucuza gelir.
                h.SetShadowResolutionOverride(false); h.SetShadowResolutionLevel(golge);
                if (tur != LightType.Directional) { h.shadowUpdateMode = ShadowUpdateMode.OnEnable; h.shadowNearPlane = 0.06f; }
            }
            return l;
        }

        struct Ayar { public float guc, menzil, sis; public int golge; public Ayar(float g, float m, int go, float s = 0f) { guc = g; menzil = m; golge = go; sis = s; } }

        static Ayar LambaAyari(string model)
        {
            switch (model)
            {
                case "Avize_Buyuk": return new Ayar(900f, 20f, 1, 0.6f);
                case "Avize_Kucuk": return new Ayar(210f, 12f, 1, 0.5f);
                case "Avize_Sade": return new Ayar(100f, 10f, 0, 0.5f);
                case "Avize_ABO": return new Ayar(110f, 10f, 1, 0.5f);
                case "Sarkit": return new Ayar(62f, 9f, 0, 0.7f);
                case "Lamba_Ayakli": return new Ayar(32f, 7f, 0);
                case "Aplik_Antika": case "Aplik_1": case "Aplik_2": return new Ayar(12f, 5f, -1);
                default: return new Ayar(20f, 6f, 0);
            }
        }

        // ------------------------------------------------------------------ esyalarin isigi
        public void Esya(EsyaV e, Kimlik k)
        {
            ModelV m = v.Model(e.model); if (m == null) return;
            bool elektrik = e.elektrik == 1 && m.ampul != null && m.ampul.Length >= 3, yanik = e.yanik == 1 && m.alev != null && m.alev.Length >= 3;
            if (!elektrik && !yanik) return;
            var n = elektrik ? m.ampul : m.alev; int adet = n.Length / 3; Vector3 top = Vector3.zero; float ust = -99f;
            for (int i = 0; i < adet; i++) { var p = new Vector3(n[i * 3], n[i * 3 + 1], n[i * 3 + 2]); top += p; ust = Mathf.Max(ust, p.y); }
            top /= adet; var t = k.transform;
            // Isigi tasiyan esyanin kendi golgesi isigi bogmasin
            foreach (var r in t.GetComponentsInChildren<Renderer>(true)) r.shadowCastingMode = ShadowCastingMode.Off;
            var ik = k.gameObject.AddComponent<IsikKaynagi>(); ik.oda = e.oda; ik.esya = e.id;
            if (elektrik)
            {
                var a = LambaAyari(e.model); var yer = t.TransformPoint(top) + (e.model.StartsWith("Avize") || e.model == "Sarkit" ? Vector3.down * 0.05f : Vector3.zero);
                ik.tur = IsikTur.Ampul; ik.guc = a.guc; ik.isik = Isik(t, "Isik", LightType.Point, yer, a.guc, a.menzil, Akkor, a.golge, 0.05f, a.sis);
                ik.acikMalzeme = mal.ampulAcik; ik.kapaliMalzeme = mal.ampulKapali;
                ik.ampuller = t.GetComponentsInChildren<Renderer>(true).Where(r => r.sharedMaterials.Contains(mal.ampulKapali)).ToArray();
                if (ik.ampuller.Length == 0 && mal.abajur.TryGetValue(e.model, out var abajur))      // kumas abajur: ampulu degil, abajurun kendisi isildar
                {
                    ik.acikMalzeme = abajur; ik.kapaliMalzeme = mal.Bul(e.model); ik.ampuller = t.GetComponentsInChildren<Renderer>(true).Where(r => r.sharedMaterials.Contains(ik.kapaliMalzeme)).ToArray();
                }
                else if (ik.ampuller.Length == 0)                                                   // metal baslik: icine cam ampul konur
                {
                    var c = new GameObject("CamAmpul"); c.transform.SetParent(t, false); c.transform.localPosition = top + Vector3.down * (e.model == "Sarkit" ? 0.045f : 0f); c.transform.localScale = new Vector3(0.062f, 0.072f, 0.062f);
                    c.AddComponent<MeshFilter>().sharedMesh = mal.ampulOrgu; var r = c.AddComponent<MeshRenderer>(); r.sharedMaterial = mal.ampulKapali; r.shadowCastingMode = ShadowCastingMode.Off; ik.ampuller = new Renderer[] { r };
                }
                if (ik.ampuller.Length == 0) SahneKurucu.Uyar("Ampulu bulunamayan lamba: " + e.id);
                lamba++;
            }
            else
            {
                float g = 7f * Mathf.Pow(adet, 0.6f); if (e.model == "Fener" || e.model == "Gaz_Lambasi") g = 11f;
                ik.tur = IsikTur.Mum; ik.guc = g; var yer = t.TransformPoint(new Vector3(top.x, ust + 0.05f, top.z));
                ik.isik = Isik(t, "Isik", LightType.Point, yer, g, e.model == "Fener" ? 7f : 5.5f, MumRengi, 0, 0.02f, e.oda == "Bahce" ? 1f : 0f);
                ik.alevler = new Transform[adet];
                for (int i = 0; i < adet; i++) ik.alevler[i] = Alev(t, t.TransformPoint(new Vector3(n[i * 3], n[i * 3 + 1], n[i * 3 + 2])), 0.013f, 0.036f);
                mum++;
            }
            ik.isik.gameObject.SetActive(false);
        }

        Transform Alev(Transform ust, Vector3 yer, float en, float boy)
        {
            var g = new GameObject("Alev"); g.transform.SetParent(ust, false); g.transform.position = yer; g.transform.rotation = Quaternion.identity;
            var o = ust.lossyScale; g.transform.localScale = new Vector3(en / Mathf.Max(o.x, 0.01f), boy / Mathf.Max(o.y, 0.01f), en / Mathf.Max(o.z, 0.01f));
            g.AddComponent<MeshFilter>().sharedMesh = mal.alevOrgu; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = mal.alev; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false;
            return g.transform;
        }

        // ------------------------------------------------------------------ somine atesi ve kazandaki kor
        public void AtesVeKor(IsikV[] liste)
        {
            var u = new GameObject("Ates ve kor").transform; u.SetParent(kok, false); var rs = new System.Random(5);
            foreach (var i in liste)
            {
                bool ates = i.tur == "ates"; var g = new GameObject(i.id); g.transform.SetParent(u, false); g.transform.position = new Vector3(i.x, i.y, i.z);
                var ik = g.AddComponent<IsikKaynagi>(); ik.oda = i.oda; ik.esya = i.id; ik.tur = ates ? IsikTur.Ates : IsikTur.Kor; ik.guc = i.guc;
                ik.isik = Isik(g.transform, "Isik", LightType.Point, g.transform.position + (ates ? new Vector3(0.14f, 0.12f, 0f) : Vector3.zero), i.guc, ates ? 9f : 5f, AtesRengi, 0, 0.12f, ates ? 0.5f : 0f);
                if (ates)
                {
                    var a = new List<Transform>();
                    for (int n = 0; n < 13; n++)
                    {
                        float z = (float)(rs.NextDouble() - 0.5) * 0.52f, x = (float)(rs.NextDouble() - 0.5) * 0.16f, b = Mathf.Lerp(0.30f, 0.11f, Mathf.Abs(z) / 0.26f) * (0.75f + 0.5f * (float)rs.NextDouble());
                        a.Add(Alev(g.transform, g.transform.position + new Vector3(x, -0.20f, z), b * 0.34f, b));
                    }
                    ik.alevler = a.ToArray();
                }
                ik.isik.gameObject.SetActive(false);
            }
        }

        // ------------------------------------------------------------------ pencerelerden giren isik
        public void Pencereler(PencereV[] liste)
        {
            var u = new GameObject("Pencere isiklari").transform; u.SetParent(kok, false);
            foreach (var w in liste)
            {
                var ic = new Vector3(w.nx, 0f, w.nz); var yan = Vector3.Cross(Vector3.up, ic); var orta = new Vector3(w.x, w.y, w.z);
                bool kucuk = w.boy < 0.7f, sundurma = w.nz > 0.5f && w.y < 2.5f && w.x > 7.6f && w.x < 14.9f, ayli = w.nx > 0.5f || w.nz > 0.5f;   // ay evin on solunda
                float yuk = sundurma ? 14f : kucuk ? 52f : 38f, sapma = w.nx > 0.5f ? -20f : w.nz > 0.5f ? -24f : 12f, uz = kucuk ? 2.4f : 4.6f;
                // Isik disaridan iceri ve asagi bakar; sapma ile hepsi ayni yonden geliyor gibi olur
                var yon = Quaternion.AngleAxis(sapma, Vector3.up) * (ic * Mathf.Cos(yuk * Mathf.Deg2Rad) + Vector3.down * Mathf.Sin(yuk * Mathf.Deg2Rad));
                var yer = orta - yon * uz; float g = (ayli ? 900f : 480f) * (kucuk ? 0.3f : 1f) * (sundurma ? 0.55f : 1f);
                var o = new GameObject("Pencere_" + w.ad); o.transform.SetParent(u, false); o.transform.position = orta + ic * 0.6f;
                var l = Isik(o.transform, "Isik", LightType.Spot, yer, g, 17f, AyRengi, 1, 0.05f, 2.6f); l.transform.rotation = Quaternion.LookRotation(yon, Vector3.up);
                float yari = Mathf.Atan2(Mathf.Sqrt(w.en * w.en + w.boy * w.boy) * 0.5f + 0.12f, uz) * Mathf.Rad2Deg; l.spotAngle = Mathf.Clamp(yari * 2f, 20f, 70f); l.innerSpotAngle = l.spotAngle * 0.8f;
                var ik = o.AddComponent<IsikKaynagi>(); ik.tur = IsikTur.Pencere; ik.oda = w.oda; ik.esya = "pencere_" + w.ad; ik.guc = g; ik.isik = l; l.gameObject.SetActive(false); pencere++;
            }
        }

        // ------------------------------------------------------------------ ay
        public void Ay()
        {
            var yon = new Vector3(-0.72f, 0.52f, -0.46f).normalized;      // isigin geldigi yon: evin on solu
            ay = Isik(kok, "Ay", LightType.Directional, new Vector3(-20f, 25f, -20f), 32f, 100f, AyRengi, 2, 0f, 0.35f); ay.transform.rotation = Quaternion.LookRotation(-yon, Vector3.up);
            var h = ay.GetComponent<HDAdditionalLightData>(); h.angularDiameter = 1.2f; h.interactsWithSky = false;
        }

        // ------------------------------------------------------------------ genel goruntu: poz, sis, renk
        static T Ekle<T>(VolumeProfile p) where T : VolumeComponent { var c = p.Add<T>(false); c.name = typeof(T).Name; c.hideFlags = HideFlags.HideInInspector | HideFlags.HideInHierarchy; AssetDatabase.AddObjectToAsset(c, p); return c; }

        static VolumeProfile Profil(string yol) { AssetDatabase.DeleteAsset(yol); var p = ScriptableObject.CreateInstance<VolumeProfile>(); AssetDatabase.CreateAsset(p, yol); return p; }

        public void Hacim()
        {
            var p = Profil(SahneKurucu.Uretilen + "/Hacim.asset");
            var poz = Ekle<Exposure>(p); poz.mode.Override(ExposureMode.Fixed); poz.fixedExposure.Override(2.6f);
            var ortam = Ekle<VisualEnvironment>(p); ortam.skyType.Override((int)SkyType.HDRI); ortam.skyAmbientMode.Override(SkyAmbientMode.Dynamic);
            var gok = Ekle<HDRISky>(p); var kup = AssetDatabase.LoadAssetAtPath<Cubemap>("Assets/Dokular/Gokyuzu/Firtina_Gecesi.hdr"); if (kup == null) SahneKurucu.Uyar("Gokyuzu dokusu kup olarak yuklenemedi"); else gok.hdriSky.Override(kup);
            gok.skyIntensityMode.Override(SkyIntensityMode.Multiplier); gok.multiplier.Override(1.5f); gok.rotation.Override(0f);
            var sis = Ekle<Fog>(p); sis.enabled.Override(true); sis.meanFreePath.Override(58f); sis.baseHeight.Override(1f); sis.maximumHeight.Override(34f); sis.enableVolumetricFog.Override(true); sis.albedo.Override(new Color(0.72f, 0.79f, 0.90f)); sis.globalLightProbeDimmer.Override(0.35f); sis.depthExtent.Override(42f); sis.anisotropy.Override(0.35f);
            var dol = Ekle<IndirectLightingController>(p); dol.indirectDiffuseLightingMultiplier.Override(9f); dol.reflectionLightingMultiplier.Override(0.75f);
            var ton = Ekle<Tonemapping>(p); ton.mode.Override(TonemappingMode.ACES);
            var parla = Ekle<Bloom>(p); parla.intensity.Override(0.20f); parla.scatter.Override(0.68f); parla.tint.Override(new Color(1f, 0.94f, 0.86f));
            var renk = Ekle<ColorAdjustments>(p); renk.postExposure.Override(0f); renk.contrast.Override(9f); renk.saturation.Override(-10f);
            var ayr = Ekle<SplitToning>(p); ayr.shadows.Override(new Color(0.40f, 0.48f, 0.56f)); ayr.highlights.Override(new Color(0.56f, 0.50f, 0.42f)); ayr.balance.Override(-18f);
            var golge = Ekle<HDShadowSettings>(p); golge.maxShadowDistance.Override(48f); golge.cascadeShadowSplitCount.Override(3);
            var ao = Ekle<ScreenSpaceAmbientOcclusion>(p); ao.intensity.Override(1.1f); ao.directLightingStrength.Override(0.18f); ao.radius.Override(1.4f);
            var ssr = Ekle<ScreenSpaceReflection>(p); ssr.enabled.Override(true);
            var gi = Ekle<GlobalIllumination>(p); gi.enable.Override(false);
            var tem = Ekle<ContactShadows>(p); tem.enable.Override(true); tem.length.Override(0.12f); tem.maxDistance.Override(14f);
            var kum = Ekle<FilmGrain>(p); kum.type.Override(FilmGrainLookup.Medium4); kum.intensity.Override(0.24f); kum.response.Override(0.72f);
            var kenar = Ekle<Vignette>(p); kenar.intensity.Override(0.27f); kenar.smoothness.Override(0.42f);
            var sap = Ekle<ChromaticAberration>(p); sap.intensity.Override(0.05f);
            Ekle<LensDistortion>(p).intensity.Override(0f); Ekle<DepthOfField>(p).focusMode.Override(DepthOfFieldMode.Off);
            EditorUtility.SetDirty(p);
            var g = new GameObject("Hacim"); g.transform.SetParent(kok, false); hacim = g.AddComponent<Volume>(); hacim.isGlobal = true; hacim.priority = 0f; hacim.sharedProfile = p;

            // Evin icinde gokyuzu isigi cok daha az; yoksa kapali odalar gri gorunur
            var i = Profil(SahneKurucu.Uretilen + "/Hacim_Ic.asset");
            var d2 = Ekle<IndirectLightingController>(i); d2.indirectDiffuseLightingMultiplier.Override(4.2f); d2.reflectionLightingMultiplier.Override(0.20f);
            var s2 = Ekle<Fog>(i); s2.meanFreePath.Override(36f); s2.globalLightProbeDimmer.Override(0.10f); s2.baseHeight.Override(12f); s2.maximumHeight.Override(40f);
            EditorUtility.SetDirty(i);
            KutuHacim("Hacim_Ic", i, new Vector3(11.25f, 4.6f, 8.75f), new Vector3(22.3f, 16.2f, 17.3f), 0.5f, 1f);
            var b = Profil(SahneKurucu.Uretilen + "/Hacim_Bodrum.asset");
            var d3 = Ekle<IndirectLightingController>(b); d3.indirectDiffuseLightingMultiplier.Override(1.8f); d3.reflectionLightingMultiplier.Override(0.08f);
            var s3 = Ekle<Fog>(b); s3.meanFreePath.Override(21f); s3.albedo.Override(new Color(0.76f, 0.80f, 0.74f)); s3.globalLightProbeDimmer.Override(0.04f); s3.baseHeight.Override(12f); s3.maximumHeight.Override(40f);
            EditorUtility.SetDirty(b);
            KutuHacim("Hacim_Bodrum", b, new Vector3(14.2f, -2.05f, 10.4f), new Vector3(16.6f, 2.8f, 14f), 0.6f, 2f);
        }

        void KutuHacim(string ad, VolumeProfile p, Vector3 orta, Vector3 boyut, float gecis, float oncelik)
        {
            var g = new GameObject(ad) { layer = 2 }; g.transform.SetParent(kok, false); g.transform.position = orta;
            var c = g.AddComponent<BoxCollider>(); c.isTrigger = true; c.size = boyut;
            var h = g.AddComponent<Volume>(); h.isGlobal = false; h.blendDistance = gecis; h.priority = oncelik; h.sharedProfile = p;
        }

        // Yere yakin sis: bahcede ve bodrumda
        public void YerSisi()
        {
            Sis("Sis_Bahce", new Vector3(11.2f, -0.55f, -9.9f), new Vector3(51f, 2.3f, 18.4f), 13f, new Color(0.70f, 0.78f, 0.88f), 0.85f);
            Sis("Sis_Bodrum", new Vector3(14.2f, -2.85f, 10.4f), new Vector3(16.2f, 1.1f, 13.8f), 9f, new Color(0.72f, 0.76f, 0.70f), 0.9f);
        }

        void Sis(string ad, Vector3 orta, Vector3 boyut, float yogun, Color renk, float ustGecis)
        {
            var g = new GameObject(ad); g.transform.SetParent(kok, false); g.transform.position = orta; var s = g.AddComponent<LocalVolumetricFog>();
            var a = s.parameters; a.size = boyut; a.meanFreePath = yogun; a.albedo = renk; a.positiveFade = new Vector3(0.12f, ustGecis, 0.12f); a.negativeFade = new Vector3(0.12f, 0f, 0.12f); a.distanceFadeStart = 34f; a.distanceFadeEnd = 42f; s.parameters = a;
        }

        // ------------------------------------------------------------------ her odaya yansima sondasi
        public void Sondalar(OdaV[] odalar)
        {
            var u = new GameObject("Yansimalar").transform; u.SetParent(kok, false);
            foreach (var o in odalar)
            {
                var g = new GameObject("Sonda_" + o.ad); g.transform.SetParent(u, false); var b = o.Boyut; var orta = o.Orta + Vector3.up * b.y * 0.5f; g.transform.position = orta;
                g.AddComponent<ReflectionProbe>(); var h = g.GetComponent<HDAdditionalReflectionData>(); if (h == null) h = g.AddComponent<HDAdditionalReflectionData>();
                h.mode = ProbeSettings.Mode.Realtime; h.realtimeMode = ProbeSettings.RealtimeMode.OnDemand; h.timeSlicing = true; h.importance = o.ad == "CatiArasi" ? 0 : 1;
                var e = h.influenceVolume; e.shape = InfluenceShape.Box; e.boxSize = b + Vector3.one * 0.16f; e.boxBlendDistancePositive = e.boxBlendDistanceNegative = Vector3.one * 0.1f;
                ref var s = ref h.settingsRaw; s.proxySettings.useInfluenceVolumeAsProxyVolume = true; s.proxySettings.capturePositionProxySpace = Vector3.up * (Mathf.Min(1.7f, b.y * 0.5f) - b.y * 0.5f); s.cubeResolution.useOverride = false; s.cubeResolution.level = 0;
                s.cameraSettings.culling.cullingMask = ~((1 << Katman.Oyuncu) | (1 << Katman.Hayalet) | (1 << Katman.SadeceAyna)); s.cameraSettings.volumes.layerMask = ~0; s.cameraSettings.frustum.nearClipPlaneRaw = 0.05f; s.cameraSettings.frustum.farClipPlaneRaw = 40f;
                h.PrepareCulling(); var y = g.AddComponent<Yansima>(); y.sonda = h; y.oda = o.ad; y.ayna = false; y.alan = new Bounds(orta, b); sonda++;
            }
        }

        // ------------------------------------------------------------------ gercek aynalar
        public void Ayna(Kimlik k)
        {
            var mr = k.GetComponentsInChildren<MeshRenderer>(true).FirstOrDefault(r => r.sharedMaterials.Any(m => m != null && m.name.StartsWith("Ayna"))); if (mr == null) { SahneKurucu.Uyar("Ayna yuzeyi yok: " + k.id); return; }
            var o = mr.GetComponent<MeshFilter>().sharedMesh; int alt = System.Array.FindIndex(mr.sharedMaterials, m => m != null && m.name.StartsWith("Ayna")); var b = o.GetSubMesh(Mathf.Min(alt, o.subMeshCount - 1)).bounds;
            var t = mr.transform; var orta = t.TransformPoint(b.center); var boy = Vector3.Scale(b.size, t.lossyScale);
            var g = new GameObject("Ayna_Sonda"); g.transform.SetParent(k.transform.parent, false); g.transform.SetPositionAndRotation(orta, Quaternion.LookRotation(t.up, -t.forward));    // yukari yonu = aynanin baktigi yon
            var p = g.AddComponent<PlanarReflectionProbe>(); p.mode = ProbeSettings.Mode.Realtime; p.realtimeMode = ProbeSettings.RealtimeMode.EveryFrame;
            var e = p.influenceVolume; e.shape = InfluenceShape.Box; e.boxSize = new Vector3(boy.x + 0.04f, 0.10f, boy.y + 0.04f); e.boxBlendDistancePositive = e.boxBlendDistanceNegative = Vector3.zero;
            ref var s = ref p.settingsRaw; s.proxySettings.useInfluenceVolumeAsProxyVolume = false; s.proxySettings.mirrorPositionProxySpace = Vector3.zero; s.proxySettings.mirrorRotationProxySpace = Quaternion.Euler(-90f, 0f, 0f); s.resolutionScalable.useOverride = false; s.resolutionScalable.level = 1;
            s.cameraSettings.culling.cullingMask = ~(1 << Katman.Oyuncu); s.cameraSettings.volumes.layerMask = ~0; s.cameraSettings.frustum.nearClipPlaneRaw = 0.05f; s.cameraSettings.frustum.farClipPlaneRaw = 30f;
            var y = g.AddComponent<Yansima>(); y.sonda = p; y.oda = k.oda; y.ayna = true; p.enabled = false; ayna++;
        }
    }
}
