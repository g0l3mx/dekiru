using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace KaraKonak
{
    // Bir kapi kanadi. Cift kanatli kapilarda iki kanat ayni "ad"i tasir ve birlikte calisir.
    // Nesnenin merkezi mentesededir; bu yuzden yalniz y ekseninde dondurmek yeter.
    public class Kapi : MonoBehaviour
    {
        public string ad, kilit, stil;
        public float acikAci = 95f, en = 0.9f, boy = 2.1f;
        public Vector3 yon = Vector3.right;                 // menteseden kolun oldugu tarafa

        [System.NonSerialized] public bool kilitli, acik, bozuk;
        [System.NonSerialized] public float aciklik;       // 0 kapali, 1 acik
        float hedef, hiz = 1.4f;
        Quaternion kapaliDonus;
        Collider govde;
        Kapi es;                                           // diger kanat
        bool anaKanat = true, carpacak, sesliKapan;
        NavMeshObstacle engel;
        float gicirti;

        static readonly List<Kapi> hepsi = new List<Kapi>();
        public static IReadOnlyList<Kapi> Hepsi => hepsi;
        public Vector3 Orta => transform.position + yon * (es != null ? en : en * 0.5f) + Vector3.up * (boy * 0.5f);
        public bool AnaKanat => anaKanat;
        public bool Kapali => aciklik < 0.02f;
        public bool Hareketli => !Mathf.Approximately(aciklik, hedef);

        void Awake()
        {
            hepsi.RemoveAll(k => k == null);
            kapaliDonus = transform.localRotation;
            govde = GetComponentInChildren<Collider>();
            foreach (var k in hepsi) if (k.ad == ad && k.es == null) { es = k; k.es = this; anaKanat = false; break; }
            hepsi.Add(this);
            kilitli = !string.IsNullOrEmpty(kilit);
        }

        void Start()
        {
            // Kilitli kapi yapay zekaya duvar gibi gorunsun: yol bulma bu engeli dolasir
            var g = new GameObject("Engel"); g.transform.SetParent(transform, false);
            g.transform.localPosition = transform.InverseTransformVector(yon * (en * 0.5f)) + Vector3.up * (boy * 0.5f);
            engel = g.AddComponent<NavMeshObstacle>();
            engel.shape = NavMeshObstacleShape.Box; engel.size = new Vector3(Mathf.Abs(yon.x) > 0.5f ? en : 0.3f, boy, Mathf.Abs(yon.x) > 0.5f ? 0.3f : en);
            engel.carving = true; engel.enabled = kilitli;
            Etkilesim.Kur(gameObject, Yazi, Kullan);
        }

        void OnDestroy() => hepsi.Remove(this);

        public static Kapi Bul(string ad)
        {
            foreach (var k in hepsi) if (k.ad == ad && k.anaKanat) return k;
            return null;
        }

        string Yazi()
        {
            if (bozuk || (kilitli && kilit == "gizli")) return null;     // gizli kapi, acilana dek duvar gibi
            if (kilitli) return KilitYazisi();
            return acik ? "Kapıyı kapat" : "Kapıyı aç";
        }

        string KilitYazisi()
        {
            var o = Oyun.I;
            if (kilit == "bodrum" || kilit == "nine" || kilit == "cati") return o != null && o.Var("anahtar_" + kilit) ? "Kilidi aç" : "Kilitli kapı";
            return "Kapıyı aç";
        }

        void Kullan()
        {
            if (kilitli) { KilitDene(); return; }
            if (acik) Kapat(); else Ac();
            if (Oyun.I != null) Oyun.I.Gurultu(transform.position, 4.5f);
        }

        void KilitDene()
        {
            var o = Oyun.I;
            if (o == null) return;
            if ((kilit == "bodrum" || kilit == "nine" || kilit == "cati") && o.Var("anahtar_" + kilit))
            {
                Ses.Nokta("Kilit_Ac", Kol, 1f, 14f);
                KilidiAc();
                Oyun.I.Bayrak("kilit_" + kilit);
                if (kilit == "cati") o.Sil("anahtar_cati");
                Ac(1.6f);
                return;
            }
            Ses.Nokta(Ses.Sec("Kapi_Kilitli", 3), Kol, 0.9f, 14f);
            if (Oyuncu.I != null) Oyuncu.I.Sars(0.12f);
            o.Gurultu(transform.position, 5f);
            if (o.yonetmen != null) o.yonetmen.KilitliKapi(kilit);
        }

        public Vector3 Kol => transform.position + transform.rotation * Quaternion.Inverse(kapaliDonus) * (yon * (en * 0.88f)) + Vector3.up;

        public void Kilitle() { kilitli = true; if (engel != null) engel.enabled = true; if (es != null && anaKanat) es.Kilitle2(true); }
        public void KilidiAc() { kilitli = false; if (engel != null) engel.enabled = false; if (es != null) es.Kilitle2(false); }
        void Kilitle2(bool k) { kilitli = k; if (engel != null) engel.enabled = k; }

        public void Ac(float sure = 1.0f, float oran = 1f, bool ses = true)
        {
            Ayarla(oran, sure); acik = true;
            if (es != null) { es.Ayarla(oran, sure); es.acik = true; }
            if (ses && Time.time > gicirti)
            {
                gicirti = Time.time + 0.4f;
                Ses.Nokta(stil == "tahta" ? "Kapi_Ac_3" : Ses.Sec("Kapi_Ac", 4), Kol, sure > 2f ? 0.95f : 0.7f, 15f, sure > 2f ? 0.8f : Random.Range(0.94f, 1.06f));
            }
        }

        public void Kapat(float sure = 0.75f, bool ses = true)
        {
            Ayarla(0f, sure); acik = false; sesliKapan = ses;
            if (es != null) { es.Ayarla(0f, sure); es.acik = false; es.sesliKapan = false; }
        }

        // Korkutma: kapiyi hizla carpar
        public void Carp()
        {
            Kapat(0.13f, false); carpacak = true;
        }

        void Ayarla(float h, float sure) { hedef = Mathf.Clamp01(h); hiz = Mathf.Abs(hedef - aciklik) / Mathf.Max(0.05f, sure); if (hiz < 0.05f) hiz = 0.5f; }

        // Kayittan yuklerken: ses ve hareket olmadan
        public void Hemen(bool ac, float oran = 1f) { acik = ac; hedef = aciklik = ac ? oran : 0f; Uygula(); if (es != null && anaKanat) es.Hemen(ac, oran); }

        void Update()
        {
            if (!Hareketli) return;
            float eski = aciklik;
            aciklik = Mathf.MoveTowards(aciklik, hedef, hiz * Time.deltaTime);
            Uygula();
            if (hedef <= 0f && aciklik <= 0f && eski > 0f)
            {
                if (carpacak)
                {
                    carpacak = false;
                    Ses.Nokta("Kapi_Carp", Orta, 1f, 38f, 1f, false);
                    if (Oyuncu.I != null) Oyuncu.I.Sars(Mathf.Clamp01(1.3f - Vector3.Distance(Oyuncu.I.transform.position, transform.position) / 9f) * 0.9f);
                }
                else if (sesliKapan) Ses.Nokta(Ses.Sec("Kapi_Kapat", 2), Kol, 0.75f, 15f, Random.Range(0.95f, 1.05f));
            }
            if (!Hareketli && Oyun.I != null) Oyun.I.IsikGolgeYenile(transform.position);
        }

        void Uygula()
        {
            float t = aciklik * aciklik * (3f - 2f * aciklik);
            transform.localRotation = Quaternion.Euler(0f, acikAci * t, 0f) * kapaliDonus;
            CarpismaAyarla();
        }

        // Acilan kanat oyuncuyu sikistirmasin: yalniz tam kapaliyken kati
        void CarpismaAyarla() { if (govde != null && Oyuncu.I != null && Oyuncu.I.cc != null) Physics.IgnoreCollision(govde, Oyuncu.I.cc, aciklik > 0.03f); }

        // Oyuncunun kapsulu kapatilip acilinca (dolap, isinlanma) Unity bu ayari unutur; o zaman bastan kurulur
        public static void CarpismaYenile() { foreach (var k in hepsi) if (k != null) k.CarpismaAyarla(); }
    }
}
