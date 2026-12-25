using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

namespace KaraKonak.Kurucu
{
    // Projeyi ilk actiginda evi bastan sona kurar: malzemeler, 745 esya, kapilar, isiklar, hayalet, yurume alani.
    // Neden kodla: sahneyi elle dizmek gerekmez; "Kara Konak > Sahneyi yeniden kur" ile her zaman sifirdan yapilir.
    [InitializeOnLoad]
    public static class SahneKurucu
    {
        public const string SahneYolu = "Assets/Sahneler/KaraKonak.unity", Uretilen = "Assets/Uretilen";
        const string Veriler = "Assets/Veri/", Modeller = "Assets/Modeller/";

        // ------------------------------------------------------------------ kendiliginden baslama
        static double sakin = -1;

        static SahneKurucu()
        {
            if (Application.isBatchMode || AssetDatabase.IsAssetImportWorkerProcess()) return;
            EditorApplication.update += Bekle;
        }

        static void Bekle()
        {
            // Unity dosyalari ice aktarmayi ve derlemeyi bitirene kadar bekle
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode) { sakin = -1; return; }
            if (sakin < 0) sakin = EditorApplication.timeSinceStartup;
            if (EditorApplication.timeSinceStartup - sakin < 1.5) return;
            EditorApplication.update -= Bekle;
            if (SessionState.GetBool("kk_acilis", false)) return;
            SessionState.SetBool("kk_acilis", true);
            var acik = SceneManager.GetActiveScene(); bool bos = string.IsNullOrEmpty(acik.path) && !acik.isDirty;
            if (!File.Exists(SahneYolu)) { if (bos || EditorUtility.DisplayDialog("Kara Konak", "Oyunun sahnesi henuz kurulmamis. Simdi kurayim mi?", "Kur", "Sonra")) Kur(true); }
            else if (bos) EditorSceneManager.OpenScene(SahneYolu);
        }

        [MenuItem("Kara Konak/Oyunu ac ve baslat", priority = 0)]
        static void Baslat()
        {
            if (EditorApplication.isPlaying) return;
            if (!File.Exists(SahneYolu)) { if (!Kur(false)) return; }
            else if (SceneManager.GetActiveScene().path != SahneYolu) { if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return; EditorSceneManager.OpenScene(SahneYolu); }
            EditorApplication.EnterPlaymode();
        }

        [MenuItem("Kara Konak/Sahneyi yeniden kur", priority = 20)]
        static void Yeniden() { if (!EditorApplication.isPlaying) Kur(true); }

        [MenuItem("Kara Konak/Kayitli oyunu sil", priority = 21)]
        static void KayitSil() { PlayerPrefs.DeleteAll(); PlayerPrefs.Save(); Debug.Log("Kara Konak: kayit ve ayarlar silindi."); }

        // ------------------------------------------------------------------ rapor
        static readonly List<string> uyarilar = new List<string>(), hatalar = new List<string>();
        public static void Uyar(string s) { if (!uyarilar.Contains(s)) uyarilar.Add(s); }

        static bool Adim(float oran, string ad, Action is_)
        {
            if (!Application.isBatchMode) EditorUtility.DisplayProgressBar("Kara Konak kuruluyor", ad, oran);
            try { is_(); return true; }
            catch (Exception e) { hatalar.Add(ad + ": " + e.Message); Debug.LogException(e); return false; }
        }

        // ------------------------------------------------------------------ veri
        public class Veri
        {
            public YerlesimV yer; public KapiV[] kapilar; public PencereV[] pencereler; public MalzemeV[] malzemeler; public TextAsset yerlesimT, kapilarT, pencerelerT;
            readonly Dictionary<string, ModelV> modeller = new Dictionary<string, ModelV>();
            public ModelV Model(string ad) => modeller.TryGetValue(ad, out var m) ? m : null;

            public static Veri Oku()
            {
                var v = new Veri(); TextAsset T(string ad) { var t = AssetDatabase.LoadAssetAtPath<TextAsset>(Veriler + ad + ".json"); if (t == null) throw new Exception(ad + ".json bulunamadi"); return t; }
                v.yerlesimT = T("yerlesim"); v.kapilarT = T("kapilar"); v.pencerelerT = T("pencereler");
                v.yer = JsonUtility.FromJson<YerlesimV>(v.yerlesimT.text); v.kapilar = JsonUtility.FromJson<KapilarV>(v.kapilarT.text).kapilar; v.pencereler = JsonUtility.FromJson<PencerelerV>(v.pencerelerT.text).pencereler;
                v.malzemeler = JsonUtility.FromJson<MalzemelerV>(T("malzemeler").text).malzemeler; foreach (var m in v.yer.modeller) v.modeller[m.ad] = m;
                return v;
            }
        }

        public static void KlasorAc(string yol)
        {
            if (AssetDatabase.IsValidFolder(yol)) return;
            string ust = Path.GetDirectoryName(yol).Replace('\\', '/'); KlasorAc(ust); AssetDatabase.CreateFolder(ust, Path.GetFileName(yol));
        }

        static readonly Dictionary<string, GameObject> modelBellek = new Dictionary<string, GameObject>();
        static GameObject ModelBul(string klasor, string ad)
        {
            string yol = Modeller + klasor + "/" + ad + ".fbx"; if (modelBellek.TryGetValue(yol, out var g)) return g;
            g = AssetDatabase.LoadAssetAtPath<GameObject>(yol); if (g == null) Uyar("Model yok: " + yol); modelBellek[yol] = g; return g;
        }

        static GameObject Kopya(GameObject model, Transform ust, string ad)
        {
            var g = Object.Instantiate(model, ust); g.name = ad; g.transform.localPosition = Vector3.zero; g.transform.localRotation = Quaternion.identity;
            foreach (var a in g.GetComponentsInChildren<Animator>(true)) Object.DestroyImmediate(a);
            return g;
        }

        static void Sabit(GameObject g, bool perde)
        {
            var b = StaticEditorFlags.OccludeeStatic | StaticEditorFlags.ReflectionProbeStatic | (perde ? StaticEditorFlags.OccluderStatic : 0);
            foreach (var t in g.GetComponentsInChildren<Transform>(true)) GameObjectUtility.SetStaticEditorFlags(t.gameObject, b);
        }

        static Transform Grup(string ad, Transform ust = null) { var g = new GameObject(ad); if (ust != null) g.transform.SetParent(ust, false); return g.transform; }

        // ================================================================== KURULUM
        static Veri v; static MalzemeKurucu mal; static IsikKurucu isik; static Transform ev, dis, esyaKok, kapiKok; static EvVerisi veri;
        static readonly Dictionary<string, Kimlik> kimlikler = new Dictionary<string, Kimlik>();

        public static bool Kur(bool pencere)
        {
            if (!(GraphicsSettings.currentRenderPipeline is HDRenderPipelineAsset)) { EditorUtility.DisplayDialog("Kara Konak", "HDRP ayari yuklenemedi. Unity'yi kapatip projeyi yeniden ac. Sorun surerse Console penceresindeki ilk kirmizi satiri bana gonder.", "Tamam"); return false; }
            if (!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return false;
            uyarilar.Clear(); hatalar.Clear(); modelBellek.Clear(); kimlikler.Clear(); v = null; mal = null; isik = null; veri = null; double bas = EditorApplication.timeSinceStartup; bool tamam = false;
            try
            {
                var sahne = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                KlasorAc("Assets/Sahneler"); KlasorAc(Uretilen);
                if (!Adim(0.02f, "Veriler okunuyor", () => v = Veri.Oku())) return false;
                Adim(0.03f, "Olcu denetimi", OlcuDenetle);
                if (!Adim(0.04f, "Malzemeler", Malzemeler)) return false;
                Adim(0.30f, "Ev", Ev); Adim(0.36f, "Bahce", Bahce); Adim(0.40f, "Halilar", Halilar);
                Adim(0.42f, "Esyalar", Esyalar); Adim(0.60f, "Gorev esyalari", Ekler); Adim(0.62f, "Kapilar", Kapilar); Adim(0.65f, "Lekeler ve catlaklar", Cikartmalar);
                Adim(0.68f, "Isiklar", () => { isik.AtesVeKor(v.yer.isiklar); isik.Pencereler(v.pencereler); isik.Ay(); });
                Adim(0.72f, "Sis ve gokyuzu", () => { isik.Hacim(); isik.YerSisi(); });
                Adim(0.75f, "Yansimalar", () => { isik.Sondalar(v.yer.odalar); foreach (var k in kimlikler.Values.Where(k => k.model == "Ayna_Buyuk").ToArray()) isik.Ayna(k); });
                Adim(0.78f, "Hayalet ve oyuncu", Karakterler);
                Adim(0.83f, "Hayaletin yurume alani", YurumeAlani);
                Adim(0.86f, "Kaydediliyor", () => { AssetDatabase.SaveAssets(); EditorSceneManager.MarkSceneDirty(sahne); if (!EditorSceneManager.SaveScene(sahne, SahneYolu)) throw new Exception("sahne kaydedilemedi"); EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(SahneYolu, true) }; });
                Adim(0.88f, "Gorunmeyen odalari cizmeme hesabi (bir-iki dakika surebilir)", Perdeleme);
                Adim(0.97f, "Son denetim", Denetle);
                tamam = hatalar.Count == 0;
            }
            finally { EditorUtility.ClearProgressBar(); }
            Rapor(pencere, tamam, EditorApplication.timeSinceStartup - bas);
            return tamam;
        }

        static void Rapor(bool pencere, bool tamam, double sure)
        {
            string s = $"Kara Konak kuruldu ({sure:0} sn): {kimlikler.Count} esya, {v?.kapilar?.Length} kapi kanadi, {mal?.Sayi} malzeme, {isik?.lamba} lamba, {isik?.mum} mum, {isik?.pencere} pencere isigi, {isik?.sonda} yansima sondasi, {isik?.ayna} ayna.";
            if (uyarilar.Count > 0) s += "\nUyarilar:\n - " + string.Join("\n - ", uyarilar.Take(40));
            if (hatalar.Count > 0) s += "\nHATALAR:\n - " + string.Join("\n - ", hatalar);
            if (tamam) Debug.Log(s); else Debug.LogError(s);
            if (!pencere || Application.isBatchMode) return;
            if (tamam) { if (EditorUtility.DisplayDialog("Kara Konak hazir", "Ev kuruldu.\n\nIlk acilista bazi yuzeyler bir sure mavi (camgobegi) gorunebilir: Unity golgelendiricileri hazirliyor, kendiliginden duzelir.", "Oyunu baslat", "Once bakayim")) EditorApplication.delayCall += () => EditorApplication.EnterPlaymode(); }
            else EditorUtility.DisplayDialog("Kara Konak", "Kurulum eksik kaldi:\n\n" + string.Join("\n", hatalar.Take(6)) + "\n\nBu yaziyi ya da Console penceresindeki kirmizi satirlari bana gonder.", "Tamam");
        }

        // ------------------------------------------------------------------ modeller dogru olcu ve yonde mi?
        static void OlcuDenetle()
        {
            var m = ModelBul("Ev", "Olcu"); if (m == null) return; var g = Kopya(m, null, "Olcu");
            try
            {
                var n = new List<Vector3>(); foreach (var f in g.GetComponentsInChildren<MeshFilter>()) foreach (var p in f.sharedMesh.vertices) n.Add(f.transform.TransformPoint(p));
                foreach (var h in new[] { Vector3.zero, Vector3.right, Vector3.forward * 2f, Vector3.up * 3f }) if (!n.Any(p => (p - h).sqrMagnitude < 0.0004f)) throw new Exception("model ekseni beklenenden farkli: " + string.Join(" ", n.Take(6).Select(p => p.ToString("0.00"))));
            }
            finally { Object.DestroyImmediate(g); }
        }

        static void Malzemeler()
        {
            mal = new MalzemeKurucu();
            AssetDatabase.StartAssetEditing();      // 250 dosyayi tek seferde yazmak icin
            try { mal.HepsiniYap(v.malzemeler, o => { if (!Application.isBatchMode) EditorUtility.DisplayProgressBar("Kara Konak kuruluyor", "Malzemeler", 0.04f + 0.24f * o); }); }
            finally { AssetDatabase.StopAssetEditing(); }
            AssetDatabase.SaveAssets();
            ev = Grup("Ev"); isik = new IsikKurucu(v, mal, Grup("Isik ve hava"));
        }

        // ------------------------------------------------------------------ duvarlar, zeminler, cati
        static void Ev()
        {
            var g = Kopya(ModelBul("Ev", "Ev"), ev, "Govde"); mal.Tak(g); Sabit(g, true);
            dis = Grup("DisCarpisma", ev);
            foreach (var r in g.GetComponentsInChildren<MeshRenderer>())
            {
                if (r.name == "Camlar") { r.shadowCastingMode = ShadowCastingMode.Off; GameObjectUtility.SetStaticEditorFlags(r.gameObject, StaticEditorFlags.OccludeeStatic); continue; }
                if (r.name == "Dis_Sundurma") Degistir(r, "Z_TahtaKaba", "Z_TahtaKaba_Islak");
                // Sundurma, dis duvar ve cati: oyuncu bassin, yagmur gecmesin
                if (r.name == "Dis_Sundurma" || r.name == "Dis_Duvar" || r.name == "Dis_Cati") Katilas(r.name, r.GetComponent<MeshFilter>().sharedMesh, r.transform, dis);
            }
            var c = ModelBul("Ev", "EvCarpisma"); foreach (var f in c.GetComponentsInChildren<MeshFilter>()) Katilas("EvCarpisma", f.sharedMesh, f.transform, ev);
        }

        static void Degistir(MeshRenderer r, string eski, string yeni) { var d = r.sharedMaterials; for (int i = 0; i < d.Length; i++) if (d[i] != null && d[i].name == eski) { var m = mal.Bul(yeni); if (m != null) d[i] = m; } r.sharedMaterials = d; }

        static void Katilas(string ad, Mesh m, Transform t, Transform ust)
        {
            var g = new GameObject(ad); g.transform.SetParent(ust, false); g.transform.SetPositionAndRotation(t.position, t.rotation); g.transform.localScale = t.lossyScale;
            g.AddComponent<MeshCollider>().sharedMesh = m; GameObjectUtility.SetStaticEditorFlags(g, 0);
        }

        static void Bahce()
        {
            var u = Grup("Bahce"); var g = Kopya(ModelBul("Ev", "Bahce"), u, "Zemin"); mal.Tak(g, ad => ad == "Z_Tas" ? "Z_Tas_Islak" : ad == "B_Cim" ? "B_Cim_Islak" : ad); Sabit(g, false);
            foreach (var f in g.GetComponentsInChildren<MeshFilter>()) Katilas(f.name, f.sharedMesh, f.transform, dis);
            // Citin onunde gorunmez sinir
            void Duvar(Vector3 o, Vector3 b) { var d = new GameObject("Sinir"); d.transform.SetParent(dis, false); d.transform.position = o; d.AddComponent<BoxCollider>().size = b; }
            Duvar(new Vector3(-14.2f, 3f, 5.3f), new Vector3(0.4f, 12f, 50f)); Duvar(new Vector3(36.6f, 3f, 5.3f), new Vector3(0.4f, 12f, 50f)); Duvar(new Vector3(11.2f, 3f, -18.5f), new Vector3(52f, 12f, 0.4f)); Duvar(new Vector3(11.2f, 3f, 29.2f), new Vector3(52f, 12f, 0.4f));
        }

        static void Halilar()
        {
            var g = Kopya(ModelBul("Ev", "Halilar"), ev, "Halilar"); mal.Tak(g); Sabit(g, false);
            foreach (var r in g.GetComponentsInChildren<MeshRenderer>()) r.shadowCastingMode = ShadowCastingMode.Off;
        }

        // ------------------------------------------------------------------ esyalar
        // Oyuncunun E ile kullandiklari (turu bos olsa da)
        static readonly HashSet<string> kullanilan = new HashSet<string> { "besik", "saat_antre", "ocak", "kuvet", "kazan", "pano", "tablo_kasa", "kasa", "muzik_kutusu", "gramofon", "telefon", "fener", "sunak", "sac_yuvasi", "bebek_kurdele", "gunluk", "piyano", "palto_antre", "fici_tebesir" };
        static readonly HashSet<string> kullanilmayanTur = new HashSet<string> { "", "ortulu", "manken", "nine", "at", "top" };

        static void Esyalar()
        {
            esyaKok = Grup("Esyalar"); var odalar = new Dictionary<string, Transform>(); int n = 0;
            foreach (var e in v.yer.esyalar)
            {
                if (++n % 60 == 0 && !Application.isBatchMode) EditorUtility.DisplayProgressBar("Kara Konak kuruluyor", "Esyalar " + n + " / " + v.yer.esyalar.Length, 0.42f + 0.18f * n / v.yer.esyalar.Length);
                var model = ModelBul(e.klasor, e.model); if (model == null) continue;
                if (!odalar.TryGetValue(e.oda, out var u)) odalar[e.oda] = u = Grup(e.oda, esyaKok);
                var g = new GameObject(e.id); g.transform.SetParent(u, false); g.transform.SetPositionAndRotation(new Vector3(e.x, e.y, e.z), new Quaternion(e.qx, e.qy, e.qz, e.qw).normalized); g.transform.localScale = new Vector3(e.sx, e.sy, e.sz);
                mal.Tak(Kopya(model, g.transform, "Model"));
                var k = g.AddComponent<Kimlik>(); k.id = e.id; k.model = e.model; k.oda = e.oda; k.tur = e.tur; k.yanik = e.yanik == 1; k.elektrik = e.elektrik == 1; k.sakla = e.sakla == 1; k.gizli = e.gizli == 1; k.merkez = new Vector3(e.mx, e.my, e.mz); k.boyut = new Vector3(e.bx, e.by, e.bz);
                kimlikler[e.id] = k;
                if (e.golge == 0) foreach (var r in g.GetComponentsInChildren<Renderer>()) r.shadowCastingMode = ShadowCastingMode.Off;
                bool etk = !kullanilmayanTur.Contains(e.tur) || e.sakla == 1 || (e.elektrik == 1 && e.model.StartsWith("Lamba_")) || kullanilan.Contains(e.id);
                if (e.carp == 1 && (e.model.StartsWith("Manken") || e.model == "Ortulu_Figur")) { var c = g.AddComponent<CapsuleCollider>(); c.center = k.merkez; c.height = k.boyut.y; c.radius = e.model == "Ortulu_Figur" ? 0.34f : 0.23f; }     // doner ve itilir: kosesiz
                else if (e.carp == 1) { var c = g.AddComponent<BoxCollider>(); c.center = k.merkez; c.size = k.boyut; }
                else if (e.carp == 2) { var c = g.AddComponent<CapsuleCollider>(); c.radius = 0.28f / Mathf.Max(0.2f, e.sx); c.height = 5f; c.center = Vector3.up * 2f; }
                else if (etk) Tetik(k, 0.15f);
                if (e.elektrik == 0 && e.yanik == 0 && !etk && Durgun(e)) Sabit(g, false);
                isik.Esya(e, k);
                if (e.gizli == 1) g.SetActive(false);
            }
        }

        // Yerinden oynayabilen esyalar sabit isaretlenmez
        static bool Durgun(EsyaV e) => !e.model.StartsWith("Bebek") && !e.model.StartsWith("Manken") && !e.model.StartsWith("Sandalye") && !e.id.StartsWith("nine") && !e.id.StartsWith("ortulu") && e.tur != "at" && e.tur != "top" && e.tur != "nine" && !e.model.StartsWith("Saat_Ayakli");

        static void Tetik(Kimlik k, float enAz)
        {
            var c = k.gameObject.AddComponent<BoxCollider>(); c.isTrigger = true; var o = k.transform.lossyScale; c.center = k.merkez;
            c.size = new Vector3(Mathf.Max(k.boyut.x, enAz / o.x), Mathf.Max(k.boyut.y, enAz / o.y), Mathf.Max(k.boyut.z, enAz / o.z)); k.gameObject.layer = Katman.Etkilesim;
        }

        // Yerlesim dosyasinda olmayan, baska esyanin ustunde duran gorev parcalari
        static void Ekler()
        {
            Kimlik Ek(string id, string model, string ustId, Vector3 yer, Vector3 aci, bool acik, float tetik)
            {
                var m = ModelBul("Esya", model); if (m == null || !kimlikler.TryGetValue(ustId, out var ust)) { Uyar("Gorev esyasi yerlestirilemedi: " + id); return null; }
                var g = new GameObject(id); g.transform.SetParent(ust.transform, false); g.transform.localPosition = yer; g.transform.localRotation = Quaternion.Euler(aci); mal.Tak(Kopya(m, g.transform, "Model"));
                var k = g.AddComponent<Kimlik>(); k.id = id; k.model = model; k.oda = ust.oda; k.tur = "gorev"; var b = Sinir(g); k.merkez = b.center; k.boyut = b.size; kimlikler[id] = k;
                if (tetik > 0f) Tetik(k, tetik);
                g.SetActive(acik); return k;
            }
            Ek("anahtar_nine", "Anahtar_Nine", "kasa", new Vector3(0.02f, -0.170f, 0.11f), new Vector3(0f, 24f, 0f), true, 0.20f);
            Ek("cuvaldiz", "Cuvaldiz", "manken_1", new Vector3(0.02f, 1.372f, -0.182f), new Vector3(-82f, 0f, 62f), true, 0.30f);
            Ek("kurdele_bebek", "Kurdele", "bebek_kurdele", new Vector3(0f, 0.186f, -0.088f), new Vector3(-74f, 0f, 0f), true, 0f);
            Ek("sac_tutami", "Sac_Tutami", "sac_yuvasi", new Vector3(0.05f, 0.045f, 0.10f), new Vector3(0f, 38f, 0f), true, 0f);
            Ek("sunak_cuvaldiz", "Cuvaldiz", "sunak", new Vector3(-0.35f, 0.886f, -0.12f), new Vector3(0f, 80f, 0f), false, 0f);
            Ek("sunak_kurdele", "Kurdele", "sunak", new Vector3(0f, 0.884f, -0.10f), new Vector3(0f, 12f, 0f), false, 0f);
            Ek("sunak_sac", "Sac_Tutami", "sunak", new Vector3(0.36f, 0.886f, 0.02f), new Vector3(0f, -20f, 0f), false, 0f);
        }

        // Nesnenin kendi eksenlerinde sinir kutusu
        static Bounds Sinir(GameObject g)
        {
            bool ilk = true; var b = new Bounds(); var t = g.transform;
            foreach (var f in g.GetComponentsInChildren<MeshFilter>(true))
            {
                var o = f.sharedMesh.bounds;
                for (int i = 0; i < 8; i++) { var p = t.InverseTransformPoint(f.transform.TransformPoint(o.center + Vector3.Scale(o.extents, new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1)))); if (ilk) { b = new Bounds(p, Vector3.zero); ilk = false; } else b.Encapsulate(p); }
            }
            return b;
        }

        // ------------------------------------------------------------------ kapilar
        static void Kapilar()
        {
            kapiKok = Grup("Kapilar"); var m = ModelBul("Ev", "Kapilar"); var parca = m.GetComponentsInChildren<Transform>(true).Where(t => t.name.StartsWith("Kapi_")).ToDictionary(t => t.name, t => t.gameObject);
            foreach (var d in v.kapilar)
            {
                if (!parca.TryGetValue(d.nesne, out var p)) { Uyar("Kapi modeli yok: " + d.nesne); continue; }
                var g = new GameObject(d.nesne) { layer = Katman.Kapi }; g.transform.SetParent(kapiKok, false); g.transform.position = new Vector3(d.x, d.y, d.z);
                var o = Kopya(p, g.transform, "Kanat"); mal.Tak(o); foreach (var t in o.GetComponentsInChildren<Transform>()) t.gameObject.layer = Katman.Kapi;
                var b = Sinir(g); var c = g.AddComponent<BoxCollider>(); bool enX = Mathf.Abs(d.ux) > 0.5f;
                // Carpisma kutusu yalniz kanat kadar; kol ve suslemeler takilmasin
                c.center = new Vector3(d.ux * d.en * 0.5f, d.boy * 0.5f, d.uz * d.en * 0.5f) + (enX ? new Vector3(0f, 0f, 0f) : Vector3.zero); c.size = enX ? new Vector3(d.en, d.boy, 0.07f) : new Vector3(0.07f, d.boy, d.en);
                if (Mathf.Abs(b.center.x - c.center.x) > 0.25f || Mathf.Abs(b.center.z - c.center.z) > 0.25f) Uyar("Kapi kutusu modele uymuyor: " + d.nesne + " " + b.center.ToString("0.00"));
                var k = g.AddComponent<Kapi>(); k.ad = d.ad; k.kilit = d.kilit; k.stil = d.stil; k.acikAci = d.aci; k.en = d.en; k.boy = d.boy; k.yon = new Vector3(d.ux, 0f, d.uz);
            }
        }

        // ------------------------------------------------------------------ duvarlardaki izler
        static void Cikartmalar()
        {
            var u = Grup("Izler");
            foreach (var c in v.yer.cikartmalar)
            {
                var n = new Vector3(c.nx, c.ny, c.nz).normalized; var g = new GameObject(c.ad); g.transform.SetParent(u, false); g.transform.position = new Vector3(c.x, c.y, c.z) + n * 0.12f;
                var yukari = Mathf.Abs(n.y) > 0.9f ? Vector3.forward : Vector3.up; g.transform.rotation = Quaternion.LookRotation(-n, yukari) * Quaternion.Euler(0f, 0f, c.don);
                var p = g.AddComponent<DecalProjector>(); p.material = mal.Cikartma(c.ad); p.size = new Vector3(c.en, c.boy, 0.24f); p.pivot = new Vector3(0f, 0f, 0.12f); p.fadeFactor = Mathf.Clamp01(c.guc); p.drawDistance = 14f; p.fadeScale = 0.85f;
            }
        }

        // ------------------------------------------------------------------ oyuncu, hayalet ve oyunun kendisi
        static void Karakterler()
        {
            var g = new GameObject("EvVerisi"); veri = g.AddComponent<EvVerisi>(); veri.yerlesimJson = v.yerlesimT; veri.kapilarJson = v.kapilarT; veri.pencerelerJson = v.pencerelerT;
            veri.ampulKapali = mal.ampulKapali; veri.ampulAcik = mal.ampulAcik; veri.yagmurMalzemesi = mal.yagmur; veri.korMalzemesi = mal.kor; veri.tebesir = mal.Bul("Tebesir"); veri.fenerCerezi = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Dokular/Fener_Cerezi.png"); veri.hacim = isik.hacim; veri.ay = isik.ay;
            veri.fenerModeli = Kalip("El_Feneri", ModelBul("Esya", "El_Feneri"), false); veri.hayaletModeli = Kalip("Hayalet", ModelBul("Karakter", "Hayalet"), true); veri.hayaletKontrol = Hareketler();
            var o = Oyuncu.Olustur(veri); o.transform.position = new Vector3(11.25f, -1.35f, -15f); Hayalet.Olustur(veri).transform.position = new Vector3(11.25f, -30f, 0f);
            new GameObject("Oyun").AddComponent<Oyun>();
        }

        static GameObject Kalip(string ad, GameObject model, bool canli)
        {
            var g = Object.Instantiate(model); g.name = ad; mal.Tak(g); if (!canli) foreach (var a in g.GetComponentsInChildren<Animator>(true)) Object.DestroyImmediate(a);
            var p = PrefabUtility.SaveAsPrefabAsset(g, Uretilen + "/" + ad + ".prefab"); Object.DestroyImmediate(g); return p;
        }

        static RuntimeAnimatorController Hareketler()
        {
            string yol = Uretilen + "/Hayalet.controller"; AssetDatabase.DeleteAsset(yol); var c = AnimatorController.CreateAnimatorControllerAtPath(yol);
            c.AddParameter(new AnimatorControllerParameter { name = "Hiz", type = AnimatorControllerParameterType.Float, defaultFloat = 1f });
            var m = c.layers[0].stateMachine; var klipler = AssetDatabase.LoadAllAssetsAtPath(Modeller + "Karakter/Hayalet.fbx").OfType<AnimationClip>().Where(k => !k.name.StartsWith("__preview")).ToArray();
            foreach (var k in klipler) { int i = k.name.LastIndexOf('|'); var s = m.AddState(i >= 0 ? k.name.Substring(i + 1) : k.name); s.motion = k; s.speedParameterActive = true; s.speedParameter = "Hiz"; if (s.name == "Bekle") m.defaultState = s; }
            foreach (var ad in new[] { "Yuru", "Ara", "Kos", "Kos2", "Emekle", "Bekle", "Bak", "Suzul", "Cokmus", "Sersem", "Yakala", "Baglan" }) if (!m.states.Any(s => s.state.name == ad)) Uyar("Hayaletin hareketi yok: " + ad);
            EditorUtility.SetDirty(c); return c;
        }

        static void YurumeAlani()
        {
            Physics.SyncTransforms(); var a = YolAgi.Olustur(); if (a == null) throw new Exception("yurume alani hesaplanamadi");
            string yol = Uretilen + "/YuruyusAgi.asset"; AssetDatabase.DeleteAsset(yol); a.name = "YuruyusAgi"; AssetDatabase.CreateAsset(a, yol); veri.yuruyusAgi = a; EditorUtility.SetDirty(veri);
        }

        static void Perdeleme()
        {
            // Duvarin arkasindaki odalari cizmemek oyunu cok hizlandirir. Basarisiz olursa oyun yine calisir.
            try
            {
                StaticOcclusionCulling.smallestOccluder = 1.4f; StaticOcclusionCulling.smallestHole = 0.12f; StaticOcclusionCulling.backfaceThreshold = 100f;
                if (!StaticOcclusionCulling.Compute()) { Uyar("Perdeleme hesabi yapilamadi (oyunu etkilemez)"); return; }
                EditorSceneManager.SaveScene(SceneManager.GetActiveScene(), SahneYolu);
            }
            catch (Exception e) { Uyar("Perdeleme atlandi: " + e.Message); }
        }

        static void Denetle()
        {
            foreach (var s in mal.eksikMalzeme.Take(12)) Uyar("Malzeme bulunamadi: " + s); foreach (var s in mal.eksikDoku.Take(12)) Uyar("Doku bulunamadi: " + s);
            foreach (var id in new[] { "fener", "anahtar_bodrum", "pano", "sigorta", "gramofon", "not_kasa", "tablo_kasa", "kasa", "anahtar_nine", "telefon", "gunluk", "cuvaldiz", "bebek_kurdele", "sac_yuvasi", "kuvet", "besik", "piyano", "palto_antre", "ocak", "saat_antre", "fici_tebesir", "manken_1", "manken_2", "manken_3", "sunak", "nine_a", "nine_b" }) if (!kimlikler.ContainsKey(id)) hatalar.Add("Gorev esyasi eksik: " + id);
            if (kimlikler.Count < v.yer.esyalar.Length) hatalar.Add("Bazi esyalar yerlestirilemedi: " + kimlikler.Count + " / " + v.yer.esyalar.Length);
            var gor = SceneView.lastActiveSceneView; if (gor != null) { gor.LookAt(new Vector3(11.25f, 2.5f, -2f), Quaternion.Euler(6f, 0f, 0f), 13f); gor.Repaint(); }
        }
    }
}
