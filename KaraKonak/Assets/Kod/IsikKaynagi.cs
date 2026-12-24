using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

namespace KaraKonak
{
    public enum IsikTur { Mum, Ampul, Ates, Kor, Pencere, Dis }

    // Evdeki her isik: mum titremesi, ampulun yanip sonmesi, uzaktakileri kapatma
    public class IsikKaynagi : MonoBehaviour
    {
        public IsikTur tur;
        public string oda, esya;
        public float guc = 20f;             // kandela
        public Light isik;
        public Transform[] alevler = new Transform[0];
        public Renderer[] ampuller = new Renderer[0];   // icinde "Ampul" malzemesi olanlar
        public Material acikMalzeme, kapaliMalzeme;

        [System.NonSerialized] public bool yanik = true;       // mum sondu mu / anahtar acik mi
        [System.NonSerialized] public bool elektrik;           // eve elektrik geliyor mu
        [System.NonSerialized] public float carpan = 1f;       // titreme (yonetmen)
        [System.NonSerialized] public float patlama;           // simsek parlamasi
        [System.NonSerialized] public bool bozuk;              // patlamis ampul
        HDAdditionalLightData hd;
        float faz, seviye, onceki = -1f;
        Vector3[] alevBoy = new Vector3[0];
        bool ampulAcik, golgeli, ilk = true;

        public bool Yanmali => yanik && !bozuk && (tur != IsikTur.Ampul || elektrik);

        void Awake()
        {
            hd = isik != null ? isik.GetComponent<HDAdditionalLightData>() : null;
            faz = UnityEngine.Random.value * 100f;
            golgeli = isik != null && isik.shadows != LightShadows.None;
            alevBoy = new Vector3[alevler.Length];
            for (int i = 0; i < alevler.Length; i++) if (alevler[i] != null) alevBoy[i] = alevler[i].localScale;
            if (isik != null) isik.gameObject.SetActive(false);
        }

        public void GolgeYenile() { if (hd != null && golgeli && isik.gameObject.activeSelf) hd.RequestShadowMapRendering(); }

        // IsikYoneticisi cagirir. yakin: bu isik su an hesaplansin mi
        public void Guncelle(float dt, bool yakin)
        {
            bool yan = Yanmali;
            seviye = Mathf.MoveTowards(seviye, yan ? 1f : 0f, dt * (tur == IsikTur.Ampul ? 14f : 3f));
            float t = Time.time + faz, tit = 1f;
            if (tur == IsikTur.Mum) tit = 0.80f + 0.34f * Mathf.PerlinNoise(t * 2.6f, faz) - 0.16f * Mathf.Max(0f, Mathf.PerlinNoise(t * 9f, faz + 5f) - 0.62f) * 4f;
            else if (tur == IsikTur.Ates || tur == IsikTur.Kor) tit = 0.62f + 0.55f * Mathf.PerlinNoise(t * 3.1f, faz) + 0.18f * Mathf.PerlinNoise(t * 11f, faz + 3f);
            float g = guc * seviye * tit * Mathf.Clamp(carpan, 0f, 2f) + patlama;

            if (isik != null)
            {
                bool ac = yakin && g > guc * 0.004f;
                // Neden nesnenin tamami: yalniz isigi kapatsak golgesi bellekte yer tutmaya devam eder
                if (isik.gameObject.activeSelf != ac) isik.gameObject.SetActive(ac);
                if (ac && Mathf.Abs(g - onceki) > guc * 0.004f) { isik.intensity = g; onceki = g; }
            }
            bool a = yan && carpan > 0.25f;
            if (a != ampulAcik || ilk) { ampulAcik = a; ilk = false; AmpulDegistir(a); }
            if (yakin && alevler.Length > 0) AlevSalla(t, tit);
        }

        void AmpulDegistir(bool a)
        {
            foreach (var r in ampuller)
            {
                if (r == null || acikMalzeme == null || kapaliMalzeme == null) continue;
                var m = r.sharedMaterials;
                for (int i = 0; i < m.Length; i++) if (m[i] == acikMalzeme || m[i] == kapaliMalzeme) m[i] = a ? acikMalzeme : kapaliMalzeme;
                r.sharedMaterials = m;
            }
            foreach (var f in alevler) if (f != null) f.gameObject.SetActive(a);
        }

        void AlevSalla(float t, float tit)
        {
            for (int i = 0; i < alevler.Length; i++)
            {
                var f = alevler[i];
                if (f == null || !f.gameObject.activeSelf) continue;
                float p = t * 5f + i * 3.7f, u = 0.82f + 0.42f * Mathf.PerlinNoise(p, i) * tit;
                f.localScale = Vector3.Scale(alevBoy[i], new Vector3(1.05f - 0.12f * u, u, 1.05f - 0.12f * u));
                f.rotation = Quaternion.Euler((Mathf.PerlinNoise(p * 0.7f, 9f + i) - 0.5f) * 22f, 0f, (Mathf.PerlinNoise(3f + i, p * 0.7f) - 0.5f) * 22f);
            }
        }
    }

    // Isiklarin hepsini yonetir. Neden: ayni anda yuz isik hesaplamak yerine yalniz yakindakiler acilir.
    public class IsikYoneticisi : MonoBehaviour
    {
        public static IsikYoneticisi I;
        readonly List<IsikKaynagi> hepsi = new List<IsikKaynagi>();
        readonly Dictionary<string, float> odaTitreme = new Dictionary<string, float>();
        readonly HashSet<IsikKaynagi> yakin = new HashSet<IsikKaynagi>();
        readonly List<(float d, IsikKaynagi k)> sirali = new List<(float, IsikKaynagi)>();
        float tara; public int enCok = 14;
        public float menzil = 19f;
        public Vector3? odak;                          // menude kameranin baktigi yer

        void Awake() { I = this; hepsi.AddRange(FindObjectsByType<IsikKaynagi>(FindObjectsInactive.Include, FindObjectsSortMode.None)); }

        public IReadOnlyList<IsikKaynagi> Hepsi => hepsi;

        public void ElektrikAyarla(bool var, Func<IsikKaynagi, bool> hangileri = null)
        {
            foreach (var k in hepsi) if (k.tur == IsikTur.Ampul) k.elektrik = var && (hangileri == null || hangileri(k));
            Yansima.YenileSonra(0.8f);          // yansimalar yeni isiga gore bir kez daha cizilsin
        }

        // Bir odanin (ya da "" ile butun evin) isiklarini titretir
        public void Titret(string oda, float sure) { odaTitreme[oda ?? ""] = Time.time + sure; }

        public void MumSondur(Vector3 p, float r)
        {
            foreach (var k in hepsi) if (k.tur == IsikTur.Mum && k.yanik && (k.transform.position - p).sqrMagnitude < r * r) k.yanik = false;
        }

        public void MumYak(string oda) { foreach (var k in hepsi) if (k.tur == IsikTur.Mum && k.oda == oda) k.yanik = true; }

        public void GolgeYenile(Vector3 p) { foreach (var k in yakin) if ((k.transform.position - p).sqrMagnitude < 100f) k.GolgeYenile(); }

        public void Simsek(float g)
        {
            if (g > 0f && !simsek) { tara = 0f; dolguVar = DolguYeri(); }       // simsek baslarken yakindaki pencereleri hemen bul
            simsek = g > 0f;
            foreach (var k in hepsi) if (k.tur == IsikTur.Pencere) k.patlama = g * k.guc;
            if (dolgu == null) return;
            bool ac = simsek && dolguVar;
            if (dolgu.gameObject.activeSelf != ac) dolgu.gameObject.SetActive(ac);
            if (ac) dolgu.intensity = 26f * g;
        }
        bool simsek, dolguVar;
        Light dolgu;

        // Simsek odada sekiyormus gibi: oyuncunun odasindaki en yakin pencerenin onunde kisa, golgesiz bir parlama
        bool DolguYeri()
        {
            var o = Oyuncu.I; var ev = EvVerisi.I; if (o == null || ev == null || o.oda == "Bahce") return false;
            var r = ev.Oda(o.oda); if (r == null) return false;
            IsikKaynagi en = null; float enD = 1e9f;
            foreach (var k in hepsi) if (k != null && k.tur == IsikTur.Pencere && k.oda == o.oda) { float d = (k.transform.position - o.transform.position).sqrMagnitude; if (d < enD) { enD = d; en = k; } }
            if (en == null) return false;
            if (dolgu == null)
            {
                var g = new GameObject("SimsekDolgu"); g.transform.SetParent(transform, false); g.SetActive(false);
                var hd = g.AddHDLight(LightType.Point); dolgu = g.GetComponent<Light>();
                dolgu.lightUnit = LightUnit.Candela; dolgu.range = 11f; dolgu.useColorTemperature = false; dolgu.color = new Color(0.62f, 0.75f, 1f);
                hd.EnableShadows(false); hd.affectsVolumetric = false; hd.affectSpecular = false; hd.shapeRadius = 0.3f;
            }
            dolgu.transform.position = Vector3.Lerp(en.transform.position, new Vector3(r.Orta.x, en.transform.position.y, r.Orta.z), 0.25f);
            return true;
        }

        void Update()
        {
            var o = Oyuncu.I;
            Vector3 p = odak ?? (o != null ? o.transform.position + Vector3.up : Vector3.zero);
            tara -= Time.deltaTime;
            if (tara <= 0f)
            {
                tara = 0.22f; yakin.Clear(); sirali.Clear();
                bool disarida = odak == null && (o == null || o.oda == "Bahce") || Oyun.I != null && Oyun.I.durum == Durum.Menu && p.z < -1f;
                foreach (var k in hepsi)
                {
                    if (k == null || (disarida && k.tur == IsikTur.Pencere)) continue;       // disaridan bakinca pencere isigi duvarda leke yapar
                    var d = k.transform.position - p; d.y *= 2.1f;            // ust ve alt kat daha uzak sayilir
                    float u = d.magnitude;
                    if (u < menzil && (k.Yanmali || k.patlama > 0f)) sirali.Add((u * (k.tur == IsikTur.Pencere ? 1.15f : 1f), k));
                }
                sirali.Sort((a, b) => a.d.CompareTo(b.d));
                for (int i = 0; i < sirali.Count && i < enCok; i++) yakin.Add(sirali[i].k);
            }

            float h = 99f; Vector3 hp = default;
            var hy = Hayalet.I;
            if (hy != null && hy.EvdeGeziyor) { hp = hy.transform.position; h = 0f; }
            foreach (var k in hepsi)
            {
                if (k == null) continue;
                float c = 1f;
                if (k.tur == IsikTur.Ampul)
                {
                    bool tit = Titriyor(k.oda) || (h == 0f && (k.transform.position - hp).sqrMagnitude < 42f);
                    if (tit) c = Mathf.PerlinNoise(Time.time * 17f, k.GetInstanceID() * 0.013f) > 0.47f ? UnityEngine.Random.Range(0.7f, 1.1f) : 0.05f;
                }
                else if (k.tur == IsikTur.Mum && h == 0f)
                {
                    float d = (k.transform.position - hp).magnitude;
                    if (d < 5f) c = Mathf.Lerp(0.25f, 1f, d / 5f) * (0.7f + 0.5f * Mathf.PerlinNoise(Time.time * 12f, k.GetInstanceID() * 0.017f));
                }
                k.carpan = c;
                k.Guncelle(Time.deltaTime, yakin.Contains(k));
            }
        }

        bool Titriyor(string oda)
        {
            return (odaTitreme.TryGetValue("", out float a) && a > Time.time) || (oda != null && odaTitreme.TryGetValue(oda, out float b) && b > Time.time);
        }
    }
}
