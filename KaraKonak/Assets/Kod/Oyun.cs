using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;
using UnityEngine.SceneManagement;

namespace KaraKonak
{
    public enum Durum { Menu, Oynaniyor, Okuma, Kasa, Secim, Canta, Duraklat, Sahne, Son }

    // Kaydedilen her sey: olan olaylar (bayrak), cantadakiler, konum
    [Serializable]
    public class Kayit
    {
        public List<string> bayraklar = new List<string>();
        public List<string> canta = new List<string>();
        public float x = 11.25f, y = -1.4f, z = -15f, yaw, pil = 1f, sure;
        public int yedekPil, civi, zorluk = 1, olum;
        public int tohum;                           // evin bu oyundaki hali (Degisim.cs)
        public bool fener;
    }

    // Oyunun kalbi: durum, kayit, olum, baslangic. Sahnede bu bilesen tek basina yeter; eksikleri kendi kurar.
    [DefaultExecutionOrder(-50)]
    public class Oyun : MonoBehaviour
    {
        public static Oyun I;
        [NonSerialized] public Durum durum = Durum.Menu;
        [NonSerialized] public Yonetmen yonetmen;
        [NonSerialized] public Kayit k = new Kayit();
        static string baslangic;                    // sahne yeniden yuklenince ne yapilacak: "yeni" ya da "devam"
        static int baslangicZorluk = 1;
        const string Anahtar = "KaraKonak_Kayit";
        float menuSure, menuKarart; int menuAci = -1;
        Durum onceki = Durum.Oynaniyor;
        bool oluyor;

        // ------------------------------------------------------------------ kurulum
        void Awake()
        {
            I = this; Time.timeScale = 1f;
            var ev = EvVerisi.I != null ? EvVerisi.I : FindFirstObjectByType<EvVerisi>(FindObjectsInactive.Include);
            if (ev != null) { EvVerisi.I = ev; ev.Yukle(); }
            Ekle<Ses>(); Ekle<Efekt>(); Ekle<IsikYoneticisi>();
            if (FindFirstObjectByType<Oyuncu>(FindObjectsInactive.Include) == null) { var o = Oyuncu.Olustur(ev); o.transform.position = new Vector3(11.25f, 0.5f, -15f); }
            if (FindFirstObjectByType<Hayalet>(FindObjectsInactive.Include) == null) Hayalet.Olustur(ev);
            Ekle<Ayarlar>(); Ekle<Hava>(); Ekle<Arayuz>();
            yonetmen = Ekle<Yonetmen>();
        }

        T Ekle<T>() where T : Component { var c = GetComponent<T>(); return c != null ? c : gameObject.AddComponent<T>(); }

        void Start()
        {
            YuruyusAgi();
            string b = baslangic; baslangic = null;
            try { yonetmen.Kur(); } catch (Exception e) { Debug.LogException(e); }
            if (b == "yeni") StartCoroutine(YeniOyun(baslangicZorluk));
            else if (b == "devam" && KayitVar) StartCoroutine(DevamEt());
            else MenuyeGec();
        }

        // Yapay zekanin yuruyecegi alan. Kurucu hazirladiysa onu kullanir, yoksa burada hesaplar.
        void YuruyusAgi()
        {
            if (NavMesh.SamplePosition(new Vector3(11.25f, 0f, 4f), out _, 1.5f, NavMesh.AllAreas)) return;
            var ev = EvVerisi.I;
            if (ev != null && ev.yuruyusAgi != null) NavMesh.AddNavMeshData(ev.yuruyusAgi);
            if (NavMesh.SamplePosition(new Vector3(11.25f, 0f, 4f), out _, 1.5f, NavMesh.AllAreas)) return;
            var veri = YolAgi.Olustur();
            if (veri != null) NavMesh.AddNavMeshData(veri);
        }

        // ------------------------------------------------------------------ bayrak ve canta
        public bool Oldu(string b) => k.bayraklar.Contains(b);
        public void Bayrak(string b) { if (!k.bayraklar.Contains(b)) { k.bayraklar.Add(b); if (yonetmen != null) yonetmen.GorevGuncelle(); } }
        public bool Var(string e) => k.canta.Contains(e);
        public void Al(string e) { if (!k.canta.Contains(e)) k.canta.Add(e); if (yonetmen != null) yonetmen.GorevGuncelle(); }
        public void Sil(string e) { k.canta.Remove(e); if (yonetmen != null) yonetmen.GorevGuncelle(); }

        // ------------------------------------------------------------------ zorluk: 0 kolay, 1 normal, 2 kabus
        public float ZorHiz => k.zorluk == 0 ? 0.86f : k.zorluk == 2 ? 1.13f : 1f;
        public float ZorDuyu => k.zorluk == 0 ? 0.72f : k.zorluk == 2 ? 1.25f : 1f;
        // Dolaba girerken seni son kac saniye icinde gorduyse cekip cikarir; oncesinde koseyi donduysen kurtulursun
        public float ZorDolap => k.zorluk == 0 ? 0.12f : k.zorluk == 2 ? 0.8f : 0.35f;
        public float ZorDinlenme => k.zorluk == 0 ? 1.6f : k.zorluk == 2 ? 0.6f : 1f;
        public float PilOmru => k.zorluk == 0 ? 460f : k.zorluk == 2 ? 230f : 330f;

        public void Gurultu(Vector3 p, float r) { if (Hayalet.I != null) Hayalet.I.Duy(p, r); }

        float golgeSon = -9f;
        public void IsikGolgeYenile(Vector3 p) { if (Time.time - golgeSon < 0.05f) return; golgeSon = Time.time; if (IsikYoneticisi.I != null) IsikYoneticisi.I.GolgeYenile(p); }

        // ------------------------------------------------------------------ kayit
        public static bool KayitVar => PlayerPrefs.HasKey(Anahtar);

        public void Kaydet()
        {
            var o = Oyuncu.I; if (o == null || durum == Durum.Son) return;
            if (!o.Sakli) { var p = o.transform.position; k.x = p.x; k.y = p.y; k.z = p.z; k.yaw = o.Yaw; }
            k.pil = o.pil; k.yedekPil = o.yedekPil; k.civi = o.civi; k.fener = o.fenerVar;
            PlayerPrefs.SetString(Anahtar, JsonUtility.ToJson(k)); PlayerPrefs.Save();
        }

        public static void KayitSil() { PlayerPrefs.DeleteKey(Anahtar); PlayerPrefs.Save(); }

        // ------------------------------------------------------------------ baslangic
        public void YeniBaslat(int zorluk) { baslangic = "yeni"; baslangicZorluk = zorluk; SahneYukle(); }
        public void DevamBaslat() { baslangic = "devam"; SahneYukle(); }
        public void MenuyeDon() { baslangic = null; SahneYukle(); }

        void SahneYukle()
        {
            Time.timeScale = 1f; AudioListener.pause = false;
            var s = SceneManager.GetActiveScene();
            if (s.buildIndex >= 0) SceneManager.LoadScene(s.buildIndex);
            else SceneManager.LoadScene(s.name);
        }

        IEnumerator YeniOyun(int zorluk)
        {
            k = new Kayit { zorluk = zorluk, tohum = UnityEngine.Random.Range(1, 1000000) }; KayitSil();
            var o = Oyuncu.I;
            Zemine(ref k.y, k.x, k.z);
            o.Isinla(new Vector3(k.x, k.y, k.z), 0f);
            durum = Durum.Sahne; Imlec(false); Arayuz.I.Karart(1f, 0f); Arayuz.I.HudGoster(false);
            yonetmen.DunyaUygula();
            Ses.I.ortamCarpan = 0.35f;
            yield return new WaitForSecondsRealtime(0.8f);
            yield return Arayuz.I.YaziDizisi(Metinler.Giris, 3.7f, true);
            Ses.I.ortamCarpan = 1f;
            if (Hava.I != null) Hava.I.Cak(1f, 0.9f);
            OyunaGec();
            Arayuz.I.Karart(0f, 2.6f);
            yonetmen.GorevGuncelle(true);
            yield return new WaitForSeconds(2.2f);
            Arayuz.Mesaj("W A S D ile yürü, fare ile bak");
        }

        IEnumerator DevamEt()
        {
            k = JsonUtility.FromJson<Kayit>(PlayerPrefs.GetString(Anahtar)) ?? new Kayit();
            var o = Oyuncu.I;
            o.fenerVar = k.fener; o.pil = k.pil; o.yedekPil = k.yedekPil; o.civi = k.civi;
            Zemine(ref k.y, k.x, k.z);
            o.Isinla(new Vector3(k.x, k.y + 0.03f, k.z), k.yaw);
            Imlec(false); Arayuz.I.Karart(1f, 0f);
            yonetmen.DunyaUygula();
            yield return new WaitForSecondsRealtime(0.5f);
            OyunaGec();
            o.FenerGoster(k.fener);
            Arayuz.I.Karart(0f, 1.6f);
            yonetmen.GorevGuncelle(true);
        }

        static void Zemine(ref float y, float x, float z)
        {
            if (Physics.Raycast(new Vector3(x, y + 1.2f, z), Vector3.down, out var v, 6f, Katman.KatiMaske, QueryTriggerInteraction.Ignore)) y = v.point.y;
        }

        void OyunaGec()
        {
            var o = Oyuncu.I; o.kamera.transform.localPosition = Vector3.zero; o.kamera.transform.localRotation = Quaternion.identity;
            durum = Durum.Oynaniyor; Imlec(false); Arayuz.I.HudGoster(true); Arayuz.I.MenuGoster(false);
            if (IsikYoneticisi.I != null) IsikYoneticisi.I.odak = null;
            Ses.Muzik(null);
        }

        public void Imlec(bool goster) { Cursor.lockState = goster ? CursorLockMode.None : CursorLockMode.Locked; Cursor.visible = goster; }

        // ------------------------------------------------------------------ menu: evin icinde gezinen kamera
        static readonly (Vector3 k, Vector3 b, Vector3 kay)[] menuAcilari =
        {
            (new Vector3(5.2f, 0.4f, -15.5f), new Vector3(11.6f, 4.3f, 0f), new Vector3(0.22f, 0.02f, 0.10f)),
            (new Vector3(8.6f, 1.5f, 1.3f), new Vector3(12.6f, 3.0f, 8.0f), new Vector3(0.10f, 0.03f, 0.02f)),
            (new Vector3(1.0f, 5.5f, 10.1f), new Vector3(12f, 5.1f, 10.1f), new Vector3(0.16f, 0f, 0f)),
            (new Vector3(17.4f, 5.25f, 1.7f), new Vector3(20.9f, 4.75f, 1.5f), new Vector3(0.05f, 0f, 0.01f)),
            (new Vector3(17.2f, 1.45f, 7.6f), new Vector3(20.6f, 1.2f, 1.6f), new Vector3(0.05f, 0.01f, -0.06f)),
        };

        void MenuyeGec()
        {
            durum = Durum.Menu; Imlec(true); Arayuz.I.Karart(1f, 0f); Arayuz.I.HudGoster(false); Arayuz.I.MenuGoster(true);
            yonetmen.DunyaUygula(); Ses.Muzik("Menu_Muzik"); menuAci = -1; menuSure = 0f; menuKarart = 0f;
        }

        void MenuKamera()
        {
            var o = Oyuncu.I; if (o == null || o.kamera == null) return;
            float dt = Time.unscaledDeltaTime;
            menuSure -= dt;
            if (menuSure < 1.1f && menuKarart == 0f && menuAci >= 0) { menuKarart = 1f; Arayuz.I.Karart(1f, 1f); }
            if (menuSure <= 0f) { menuAci = (menuAci + 1) % menuAcilari.Length; menuSure = 13f; menuKarart = 0f; Arayuz.I.Karart(0f, 1.8f); }
            var a = menuAcilari[menuAci]; float t = 13f - menuSure;
            var p = a.k + a.kay * t;
            o.kamera.transform.position = p;
            o.kamera.transform.rotation = Quaternion.LookRotation(a.b - p) * Quaternion.Euler(Mathf.Sin(Time.unscaledTime * 0.5f) * 0.4f, Mathf.Cos(Time.unscaledTime * 0.37f) * 0.5f, 0f);
            if (IsikYoneticisi.I != null) IsikYoneticisi.I.odak = p + (a.b - p).normalized * 4f;
        }

        // ------------------------------------------------------------------ her kare
        void Update()
        {
            if (durum == Durum.Menu) { MenuKamera(); return; }
            if (durum == Durum.Oynaniyor)
            {
                k.sure += Time.deltaTime;
                if (Girdi.Duraklat) { DuraklatAc(); return; }
                if (Girdi.Canta) { Arayuz.I.CantaAc(true); durum = Durum.Canta; return; }
                MuzikGuncelle();
            }
            else if (durum == Durum.Duraklat) { if (Girdi.Duraklat) DuraklatKapat(); }
            else if (durum == Durum.Canta) { if (Girdi.Canta || Girdi.Duraklat || Girdi.Vazgec) { Arayuz.I.CantaAc(false); durum = Durum.Oynaniyor; } }
        }

        void MuzikGuncelle()
        {
            var h = Hayalet.I; if (h == null || Ses.I == null) return;
            bool kov = h.Gorunur && h.durum == HayaletDurum.Kovala;
            float ger = 0f;
            if (h.EvdeGeziyor && Oyuncu.I != null) ger = Mathf.Clamp01(1.15f - Vector3.Distance(h.transform.position, Oyuncu.I.transform.position) / 17f);
            Ses.I.kovalamaHedef = kov ? 1f : 0f;
            Ses.I.gerilimHedef = kov ? 0f : Mathf.Max(ger, yonetmen != null ? yonetmen.gerilim : 0f);
        }

        public void DuraklatAc() { onceki = durum; durum = Durum.Duraklat; Time.timeScale = 0f; AudioListener.pause = true; Imlec(true); Arayuz.I.DuraklatGoster(true); }
        public void DuraklatKapat() { durum = onceki; Time.timeScale = 1f; AudioListener.pause = false; Imlec(false); Arayuz.I.DuraklatGoster(false); }

        // ------------------------------------------------------------------ yakalanma
        public void Yakalandi()
        {
            var o = Oyuncu.I; var h = Hayalet.I;
            if (oluyor || durum != Durum.Oynaniyor || o == null || h == null) return;
            if (o.Sakli) o.SaklanmaktanCik();
            if (o.civi > 0) { StartCoroutine(CiviIleKurtul()); return; }
            StartCoroutine(Olum());
        }

        IEnumerator CiviIleKurtul()
        {
            var o = Oyuncu.I; var h = Hayalet.I;
            oluyor = true; o.kilitli = true; o.civi--;
            h.YakalaSahnesi(); Ses.Duz("Yakala", 0.9f); o.Sars(0.9f); if (Efekt.I != null) Efekt.I.Darbe(0.9f);
            StartCoroutine(o.BakZorla(h.Kafa, 0.12f));
            yield return new WaitForSeconds(0.55f);
            Ses.Duz("Civi_Kirildi", 1f); h.Sersemlet(); o.kilitli = false; o.Sars(0.6f);
            Arayuz.Mesaj("Demir çivi onu durdurdu ama kırıldı. KAÇ!  (Kalan: " + o.civi + ")", 5f);
            o.dayanma = 1f; oluyor = false;
        }

        IEnumerator Olum()
        {
            var o = Oyuncu.I; var h = Hayalet.I;
            oluyor = true; durum = Durum.Sahne; o.kilitli = true; o.bakisKilitli = true; k.olum++;
            Ses.HepsiniSustur(); Ses.I.gerilimHedef = Ses.I.kovalamaHedef = 0f;
            h.YakalaSahnesi();
            StartCoroutine(o.BakZorla(h.Kafa, 0.13f, false));
            Ses.Duz("Yakala", 1f); Ses.Duz("Irkilme_2", 0.8f); o.Sars(1f); if (Efekt.I != null) Efekt.I.Darbe(1f);
            for (float t = 0f; t < 1.75f; t += Time.deltaTime)
            {
                if (t > 0.16f) o.BakHemen(h.Kafa);
                if (t > 0.5f && Time.frameCount % 5 == 0) o.Sars(0.75f);
                yield return null;
            }
            Arayuz.I.Karart(1f, 0.05f); Ses.Duz("Cinlama", 0.6f);
            yield return new WaitForSeconds(0.9f);
            h.SahneBitir(ZorDinlenme * 34f);
            yield return Arayuz.I.OlumYazisi(Metinler.OlumSozleri[UnityEngine.Random.Range(0, Metinler.OlumSozleri.Length)]);
            // Son kayit noktasina don; hikaye geri gitmez
            o.dayanma = 1f; o.korku = 0f; o.pil = Mathf.Max(o.pil, 0.35f);
            Zemine(ref k.y, k.x, k.z);
            var yer = new Vector3(k.x, k.y + 0.03f, k.z); yonetmen.GuvenliYer(ref yer);
            o.Isinla(yer, k.yaw);
            o.bakisKilitli = false; o.kilitli = false; o.FenerGoster(o.fenerVar);
            durum = Durum.Oynaniyor; oluyor = false; Imlec(false);
            Arayuz.I.Karart(0f, 1.8f); yonetmen.GorevGuncelle(true);
        }
    }

    // Yuruyus agini (NavMesh) hem kurucu hem oyun buradan uretir
    public static class YolAgi
    {
        public static NavMeshData Olustur()
        {
            var kaynak = new List<NavMeshBuildSource>(); var isaret = new List<NavMeshBuildMarkup>();
            var dis = GameObject.Find("DisCarpisma");        // cati ve bahce: hayalet orada yurumez
            if (dis != null) isaret.Add(new NavMeshBuildMarkup { root = dis.transform, ignoreFromBuild = true });
            var kutu = new Bounds(new Vector3(11.25f, 3.5f, 8.75f), new Vector3(23.4f, 18f, 18.4f));
            NavMeshBuilder.CollectSources(kutu, Katman.KatiMaske, NavMeshCollectGeometry.PhysicsColliders, 0, isaret, kaynak);
            if (kaynak.Count == 0) return null;
            var a = NavMesh.GetSettingsByID(0);
            a.agentRadius = 0.27f; a.agentHeight = 1.75f; a.agentClimb = 0.34f; a.agentSlope = 50f; a.minRegionArea = 0.6f;
            a.overrideVoxelSize = true; a.voxelSize = 0.075f; a.overrideTileSize = true; a.tileSize = 160;
            return NavMeshBuilder.BuildNavMeshData(a, kaynak, kutu, Vector3.zero, Quaternion.identity);
        }
    }
}
