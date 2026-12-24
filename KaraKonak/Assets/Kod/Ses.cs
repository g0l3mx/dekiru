using System.Collections.Generic;
using UnityEngine;

namespace KaraKonak
{
    // Ses yoneticisi: noktasal sesler, donguler, ortam ve muzik gecisleri. Dosyalar: Assets/Resources/Sesler
    public class Ses : MonoBehaviour
    {
        public static Ses I;
        static readonly Dictionary<string, AudioClip> klipler = new Dictionary<string, AudioClip>();
        static readonly Dictionary<string, int> son = new Dictionary<string, int>();
        readonly List<AudioSource> havuz = new List<AudioSource>();
        AudioSource duz, ortamA, ortamB, gerilim, kovalama, muzik;
        string ortamAdi;
        bool ortamAda;
        public float gerilimHedef, kovalamaHedef, ortamCarpan = 1f, muzikHedef = 0.6f;

        void Awake()
        {
            I = this;
            klipler.Clear();
            duz = Kaynak("Duz", 0f, false);
            ortamA = Kaynak("OrtamA", 0f, true); ortamB = Kaynak("OrtamB", 0f, true);
            gerilim = Kaynak("Gerilim", 0f, true); kovalama = Kaynak("Kovalama", 0f, true); muzik = Kaynak("Muzik", 0f, true);
            foreach (var a in new[] { ortamA, ortamB, gerilim, kovalama, muzik }) { a.volume = 0f; a.reverbZoneMix = 0f; a.priority = 10; }
            duz.reverbZoneMix = 0f; duz.priority = 20;
            gerilim.clip = Klip("Gerilim"); kovalama.clip = Klip("Kovalama");
        }

        AudioSource Kaynak(string ad, float uzam, bool dongu)
        {
            var g = new GameObject("Ses_" + ad); g.transform.SetParent(transform, false);
            var a = g.AddComponent<AudioSource>();
            a.playOnAwake = false; a.loop = dongu; a.spatialBlend = uzam; a.dopplerLevel = 0f;
            a.rolloffMode = AudioRolloffMode.Linear;
            return a;
        }

        public static AudioClip Klip(string ad)
        {
            if (string.IsNullOrEmpty(ad)) return null;
            if (!klipler.TryGetValue(ad, out var k))
            {
                k = Resources.Load<AudioClip>("Sesler/" + ad);
                if (k == null) Debug.LogWarning("Ses bulunamadi: " + ad);
                klipler[ad] = k;
            }
            return k;
        }

        // Ayni sesi arka arkaya tekrarlamadan "ad_1..ad_n" icinden secer
        public static string Sec(string ad, int n)
        {
            son.TryGetValue(ad, out int s);
            int i = Random.Range(1, n + 1);
            if (i == s && n > 1) i = i % n + 1;
            son[ad] = i;
            return ad + "_" + i;
        }

        static bool ArkadaMi(Vector3 p)
        {
            var o = Oyuncu.I;
            if (o == null || o.kamera == null) return false;
            var k = o.kamera.transform.position;
            return (k - p).sqrMagnitude > 1f && Physics.Linecast(k, Vector3.MoveTowards(p, k, 0.35f), Katman.DuvarMaske, QueryTriggerInteraction.Ignore);
        }

        public static AudioSource Nokta(string ad, Vector3 p, float guc = 1f, float menzil = 16f, float perde = 1f, bool duvarBogar = true)
        {
            var k = Klip(ad);
            if (I == null || k == null) return null;
            AudioSource a = null;
            foreach (var h in I.havuz) if (h != null && !h.isPlaying) { a = h; break; }
            if (a == null)
            {
                if (I.havuz.Count > 36) return null;
                a = I.Kaynak("Nokta" + I.havuz.Count, 1f, false);
                a.gameObject.AddComponent<AudioLowPassFilter>().cutoffFrequency = 22000f;
                I.havuz.Add(a);
            }
            bool arka = duvarBogar && ArkadaMi(p);
            a.transform.position = p; a.clip = k; a.pitch = perde; a.minDistance = Mathf.Max(0.8f, menzil * 0.09f); a.maxDistance = menzil;
            a.volume = Mathf.Clamp01(guc * (arka ? 0.6f : 1f));
            a.GetComponent<AudioLowPassFilter>().cutoffFrequency = arka ? 1300f : 22000f;
            a.Play();
            return a;
        }

        public static void Duz(string ad, float guc = 1f)
        {
            var k = Klip(ad);
            if (I != null && k != null) I.duz.PlayOneShot(k, guc);
        }

        // Bir nesneye bagli donen ses (soba, saat, hayaletin nefesi...)
        public static AudioSource Dongu(string ad, Transform ebeveyn, float guc, float menzil, float enAz = 0.8f)
        {
            var k = Klip(ad);
            if (I == null || k == null || ebeveyn == null) return null;
            var a = I.Kaynak("Dongu_" + ad, 1f, true);
            a.transform.SetParent(ebeveyn, false); a.transform.localPosition = Vector3.zero;
            a.gameObject.AddComponent<AudioLowPassFilter>().cutoffFrequency = 22000f;
            a.gameObject.AddComponent<DonguSes>().Kur(a, guc);
            a.clip = k; a.volume = 0f; a.minDistance = enAz; a.maxDistance = menzil;
            a.time = Random.Range(0f, k.length * 0.9f);
            a.Play();
            return a;
        }

        public static void Ortam(string ad)
        {
            if (I == null || I.ortamAdi == ad) return;
            I.ortamAdi = ad; I.ortamAda = !I.ortamAda;
            var a = I.ortamAda ? I.ortamA : I.ortamB;
            a.clip = Klip(ad);
            if (a.clip != null) { a.time = Random.Range(0f, a.clip.length * 0.8f); a.Play(); }
        }

        public static void Muzik(string ad, bool dongu = true)
        {
            if (I == null) return;
            var k = string.IsNullOrEmpty(ad) ? null : Klip(ad);
            I.muzikHedef = k == null ? 0f : 0.75f;
            if (k != null && I.muzik.clip != k) { I.muzik.clip = k; I.muzik.loop = dongu; I.muzik.volume = 0f; I.muzik.time = 0f; I.muzik.Play(); }
        }

        void Update()
        {
            float d = Time.unscaledDeltaTime;
            Git(ortamA, ortamAda ? 0.85f * ortamCarpan : 0f, d * 0.5f);
            Git(ortamB, !ortamAda ? 0.85f * ortamCarpan : 0f, d * 0.5f);
            Git(gerilim, gerilimHedef * 0.75f, d * (gerilimHedef > gerilim.volume ? 0.35f : 0.12f));
            Git(kovalama, kovalamaHedef * 0.8f, d * (kovalamaHedef > kovalama.volume ? 1.6f : 0.28f));
            Git(muzik, muzikHedef, d * 0.45f);
        }

        static void Git(AudioSource a, float hedef, float adim)
        {
            if (a.clip == null) return;
            a.volume = Mathf.MoveTowards(a.volume, hedef, adim);
            if (a.volume > 0.001f && !a.isPlaying) a.Play();
            else if (a.volume <= 0.001f && hedef <= 0f && a.isPlaying) a.Stop();
        }

        public static void HepsiniSustur()
        {
            if (I == null) return;
            foreach (var h in I.havuz) if (h != null) h.Stop();
            I.gerilimHedef = I.kovalamaHedef = 0f;
        }
    }

    // Donen sesleri duvar arkasindayken bogar
    public class DonguSes : MonoBehaviour
    {
        AudioSource a; AudioLowPassFilter f; float sure, kesim = 22000f, carpan = 1f;
        public float guc = 1f;

        public void Kur(AudioSource kaynak, float g) { a = kaynak; f = GetComponent<AudioLowPassFilter>(); guc = g; sure = Random.value * 0.3f; }

        void Update()
        {
            if (a == null) return;
            sure -= Time.deltaTime;
            var o = Oyuncu.I;
            if (sure <= 0f && o != null && o.kamera != null)
            {
                sure = 0.25f;
                var k = o.kamera.transform.position; var p = transform.position;
                bool uzak = (k - p).sqrMagnitude > a.maxDistance * a.maxDistance * 1.1f;
                bool arka = !uzak && (k - p).sqrMagnitude > 1f && Physics.Linecast(k, Vector3.MoveTowards(p, k, 0.45f), Katman.DuvarMaske, QueryTriggerInteraction.Ignore);
                kesim = arka ? 1100f : 22000f; carpan = arka ? 0.5f : 1f;
            }
            a.volume = Mathf.MoveTowards(a.volume, guc * carpan, Time.deltaTime * 1.2f);
            if (f != null) f.cutoffFrequency = Mathf.MoveTowards(f.cutoffFrequency, kesim, Time.deltaTime * 30000f);
        }
    }
}
