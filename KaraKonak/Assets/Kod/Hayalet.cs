using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace KaraKonak
{
    public enum HayaletDurum { Pasif, Dolas, Arastir, Kovala, Ara, Sersem, Yakala, Sahne }

    // Alkarisi'nin yapay zekasi: dolasir, sesi duyar, gorurse kovalar, kaybederse arar, bazen ortadan kaybolur.
    public class Hayalet : MonoBehaviour
    {
        public static Hayalet I;

        public NavMeshAgent aj;
        public Animator an;
        public Transform model;

        [System.NonSerialized] public HayaletDurum durum = HayaletDurum.Pasif;
        [System.NonSerialized] public bool avda;                // hikaye onu serbest birakti mi
        [System.NonSerialized] public bool emekler;             // cati arasinda emekleyerek gelir
        [System.NonSerialized] public float geriDon = 20f;      // kayipken ne kadar sonra gelecek
        public bool Gorunur { get; private set; }
        public bool EvdeGeziyor => Gorunur && durum != HayaletDurum.Pasif && durum != HayaletDurum.Sahne;
        public Vector3 Kafa => kafa != null ? kafa.position : transform.position + Vector3.up * 1.8f;

        Renderer[] cizerler; SkinnedMeshRenderer beden; int ciglikSekil = -1, gozSekil = -1;
        Transform kafa, boyun;
        AudioSource nefes, mirilti;
        string klip = ""; float klipHiz = 1f;
        Vector3 hedef, sonGorulen, oncekiYer; bool hedefVar;
        float suphe, bekle, sonGorme = -99f, durumBas, araSon, takil, adimYol, hirSure, sokSon = -99f, kapiBekle, gorSure, turSure, bakAgirlik;
        bool gordu, sakliyor;
        readonly NavMeshPathKap yol = new NavMeshPathKap();

        class NavMeshPathKap { NavMeshPath p; public NavMeshPath P => p ??= new NavMeshPath(); }

        public static Hayalet Olustur(EvVerisi ev)
        {
            var g = new GameObject("Hayalet") { layer = Katman.Hayalet };
            var h = g.AddComponent<Hayalet>();
            h.aj = g.AddComponent<NavMeshAgent>();
            h.aj.radius = 0.28f; h.aj.height = 1.8f; h.aj.speed = 1.1f; h.aj.acceleration = 9f; h.aj.angularSpeed = 340f; h.aj.stoppingDistance = 0.25f;
            h.aj.obstacleAvoidanceType = ObstacleAvoidanceType.NoObstacleAvoidance; h.aj.autoTraverseOffMeshLink = true; h.aj.enabled = false;
            if (ev != null && ev.hayaletModeli != null)
            {
                var m = Instantiate(ev.hayaletModeli, g.transform); m.name = "Model"; m.transform.localPosition = Vector3.zero; m.transform.localRotation = Quaternion.identity;
                h.model = m.transform;
                h.an = m.GetComponent<Animator>(); if (h.an == null) h.an = m.AddComponent<Animator>();
                h.an.runtimeAnimatorController = ev.hayaletKontrol; h.an.applyRootMotion = false; h.an.cullingMode = AnimatorCullingMode.AlwaysAnimate;
                foreach (var t in m.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = Katman.Hayalet;
                foreach (var s in m.GetComponentsInChildren<SkinnedMeshRenderer>(true)) { s.updateWhenOffscreen = true; }
            }
            return h;
        }

        void Awake()
        {
            I = this;
            cizerler = GetComponentsInChildren<Renderer>(true);
            foreach (var s in GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                if (s.sharedMesh == null) continue;
                for (int i = 0; i < s.sharedMesh.blendShapeCount; i++)
                {
                    string ad = s.sharedMesh.GetBlendShapeName(i);
                    if (ad.EndsWith("Ciglik")) { beden = s; ciglikSekil = i; }
                    if (ad.EndsWith("GozKisik")) gozSekil = i;
                }
            }
            foreach (var t in GetComponentsInChildren<Transform>(true)) { if (t.name == "kafa") kafa = t; if (t.name == "boyun") boyun = t; }
            if (kafa != null && model != null) model.gameObject.AddComponent<SacFizik>().Kur(kafa);
            Goster(false);
        }

        void Start()
        {
            var g = kafa != null ? kafa : transform;
            nefes = Ses.Dongu("Nefes_Hayalet", g, 0f, 11f, 0.6f);
            mirilti = Ses.Dongu("Mirilti", g, 0f, 17f, 1.2f);
        }

        void SesAyar(AudioSource a, float g) { if (a == null) return; var d = a.GetComponent<DonguSes>(); if (d != null) d.guc = g; }

        public void Goster(bool a)
        {
            Gorunur = a;
            if (cizerler != null) foreach (var r in cizerler) if (r != null) r.enabled = a;
        }

        public void KatmanAyarla(int k) { if (model != null) foreach (var t in model.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = k; }

        public void Anim(string ad, float hiz = 1f, float gecis = 0.28f)
        {
            if (an == null) return;
            if (Mathf.Abs(klipHiz - hiz) > 0.02f) { klipHiz = hiz; an.SetFloat("Hiz", hiz); }
            if (klip == ad) return;
            klip = ad; an.CrossFadeInFixedTime(ad, gecis, 0, ad == "Yakala" || ad == "Sersem" || ad == "Baglan" ? 0f : Random.value * 0.6f);
        }

        // ------------------------------------------------------------------ sahneler (yonetmen kullanir)
        public void Sahne(Vector3 p, float yaw, string anim, float hiz = 1f)
        {
            Durdur(); durum = HayaletDurum.Sahne;
            transform.SetPositionAndRotation(p, Quaternion.Euler(0, yaw, 0)); if (model != null) model.localPosition = Vector3.zero;
            klip = ""; Anim(anim, hiz, 0f); Goster(true);
        }

        public void SahneBitir(float sonra = 18f) { Goster(false); KatmanAyarla(Katman.Hayalet); durum = HayaletDurum.Pasif; geriDon = sonra; Yuz(0f); }

        void Durdur() { if (aj != null && aj.enabled) { if (aj.isOnNavMesh) aj.ResetPath(); aj.enabled = false; } hedefVar = false; suphe = 0f; emekler = false; }

        public void Yuz(float ciglik)
        {
            if (beden != null && ciglikSekil >= 0) beden.SetBlendShapeWeight(ciglikSekil, ciglik * 100f);
        }

        // ------------------------------------------------------------------ avlanma
        float Zor => Oyun.I != null ? Oyun.I.ZorHiz : 1f;

        // Hayaleti bir noktada avlanir halde ortaya cikarir
        public bool Belir(Vector3 p, HayaletDurum d = HayaletDurum.Dolas)
        {
            if (!NavMesh.SamplePosition(p, out var v, 2.5f, NavMesh.AllAreas)) return false;
            transform.position = v.position; aj.enabled = true;
            if (!aj.Warp(v.position)) { aj.enabled = false; return false; }
            aj.isStopped = false; KatmanAyarla(Katman.Hayalet); Goster(true); Yuz(0f); emekler = false;
            suphe = 0f; hedefVar = false; bekle = 0.4f; gordu = false; sonGorme = -99f; turSure = Random.Range(65f, 105f); oncekiYer = v.position; klip = "";
            DurumGec(d);
            return true;
        }

        public void Kaybol(float sure)
        {
            Durdur(); Goster(false); durum = HayaletDurum.Pasif; geriDon = sure; Yuz(0f);
        }

        void DurumGec(HayaletDurum d) { durum = d; durumBas = Time.time; hedefVar = false; kapiBekle = 0f; }

        public void KovalamayaBasla(bool ciglik = true)
        {
            var o = Oyuncu.I; if (o == null || durum == HayaletDurum.Kovala) return;
            sonGorulen = o.transform.position; sonGorme = Time.time; gordu = true;
            DurumGec(HayaletDurum.Kovala); kovaladi = true;
            // Once oldugu yerde titreyip ciglik atar; burnunun dibinde fark edilsen bile kacacak bir anin olur
            atilis = ciglik ? Mathf.Lerp(1.25f, 0.4f, Mathf.InverseLerp(2f, 8f, Vector3.Distance(transform.position, o.transform.position))) / Zor : 0f;
            if (ciglik) { Ses.Nokta(Ses.Sec("Ciglik", 3), Kafa, 1f, 45f, Random.Range(0.92f, 1.06f), false); o.Kork(1f); o.Sars(0.35f); ciglikSon = Time.time; }
        }
        float ciglikSon = -9f, atilis; bool kovaladi, uzaklas;

        // Oyun'dan gelen gurultu: yaricap metre
        public void Duy(Vector3 p, float r)
        {
            if (!avda || !Gorunur || durum == HayaletDurum.Kovala || durum == HayaletDurum.Sersem || durum == HayaletDurum.Yakala || durum == HayaletDurum.Sahne) return;
            var d = p - transform.position; d.y *= 1.7f;
            if (d.magnitude > r * (Oyun.I != null ? Oyun.I.ZorDuyu : 1f)) return;
            sonGorulen = p; bool yeni = durum != HayaletDurum.Arastir;
            DurumGec(HayaletDurum.Arastir); bekle = yeni ? 0.7f : 0f;
            if (yeni && Time.time > hirSure) { hirSure = Time.time + 9f; Ses.Nokta(Ses.Sec("Hirilti", 3), Kafa, 0.8f, 20f); }
        }

        bool OyuncuyuGoruyor(out float uzak)
        {
            var o = Oyuncu.I; uzak = 99f;
            if (o == null || o.Sakli) return false;
            Vector3 g = transform.position + Vector3.up * (emekler ? 0.7f : 1.75f), a = o.transform.position + Vector3.up * (o.egik ? 0.85f : 1.45f);
            uzak = Vector3.Distance(g, a);
            float men = (o.fenerAcik ? 15f : 9.5f) * (o.egik ? 0.58f : 1f) * (Oyun.I != null ? Oyun.I.ZorDuyu : 1f);
            if (durum == HayaletDurum.Kovala) men = 22f;
            if (uzak > men) return false;
            float aci = Vector3.Angle(transform.forward, new Vector3(a.x - g.x, 0, a.z - g.z));
            if (uzak > 1.6f && aci > (durum == HayaletDurum.Kovala ? 105f : 62f)) return false;
            return !Physics.Linecast(g, a, Katman.DuvarMaske, QueryTriggerInteraction.Ignore);
        }

        void Update()
        {
            var o = Oyuncu.I; var oyun = Oyun.I;
            if (o == null || oyun == null) return;
            float dt = Time.deltaTime; if (dt <= 0f) return;

            SesAyar(nefes, Gorunur ? (durum == HayaletDurum.Kovala ? 0.95f : 0.6f) : 0f);
            SesAyar(mirilti, Gorunur && durum == HayaletDurum.Dolas ? 0.62f : 0f);

            if (durum == HayaletDurum.Sahne || durum == HayaletDurum.Yakala) return;
            if (oyun.durum != Durum.Oynaniyor) { if (aj.enabled && aj.isOnNavMesh) aj.isStopped = true; return; }

            if (durum == HayaletDurum.Pasif)
            {
                if (!avda || o.oda == "GizliOda" || o.oda == "NineOdasi" || o.oda == "Bahce") return;
                geriDon -= dt;
                if (geriDon <= 0f) { geriDon = 4f; UzaktaBelir(9f, 24f); }
                return;
            }
            if (!aj.enabled || !aj.isOnNavMesh) { Kaybol(12f); return; }

            // Guvenli yerlere girilirse geri cekilir
            if ((o.oda == "GizliOda" || o.oda == "NineOdasi") && durum != HayaletDurum.Sersem) { Kaybol(oyun.ZorDinlenme * Random.Range(18f, 30f)); return; }

            bool goruyor = OyuncuyuGoruyor(out float uzak);
            if (goruyor) { sonGorme = Time.time; sonGorulen = o.transform.position; }
            if (goruyor && durum != HayaletDurum.Kovala && durum != HayaletDurum.Sersem)
            {
                suphe += dt * Mathf.Lerp(4.5f, 0.75f, Mathf.InverseLerp(2.5f, 12f, uzak));
                if (suphe >= 1f) { suphe = 0f; KovalamayaBasla(); }
            }
            else suphe = Mathf.Max(0f, suphe - dt * 0.35f);

            OyuncuGorunce(o, dt);
            Kapilar(dt);

            switch (durum)
            {
                case HayaletDurum.Dolas: Dolas(o, dt); break;
                case HayaletDurum.Arastir: Arastir(dt); break;
                case HayaletDurum.Kovala: Kovala(o, goruyor, uzak, dt); break;
                case HayaletDurum.Ara: Ara(o, dt); break;
                case HayaletDurum.Sersem: if (Time.time - durumBas > 3.1f) Kaybol(oyun.ZorDinlenme * Random.Range(45f, 65f)); break;
            }
            AdimSesi(dt);
        }

        void Dolas(Oyuncu o, float dt)
        {
            turSure -= dt;
            if (turSure <= 0f && !o.Goruyor(Kafa, 0.5f)) { Kaybol(Oyun.I.ZorDinlenme * Random.Range(24f, 48f)); return; }
            aj.speed = 1.12f * Zor;
            if (bekle > 0f) { bekle -= dt; aj.isStopped = true; Anim(bekle > 0.4f ? "Bak" : "Bekle"); return; }
            if (!hedefVar) { if (!HedefSec(o)) { bekle = 1f; return; } }
            aj.isStopped = kapiBekle > 0f; Anim(kapiBekle > 0f ? "Bekle" : "Yuru", Mathf.Clamp(aj.velocity.magnitude / 0.748f, 0.6f, 2f));
            if (Ulasti(0.6f)) { hedefVar = false; bekle = Random.Range(1.4f, 4.4f); }
            Takilma(dt);
        }

        // Oyuncunun cevresindeki odalari tercih eder ama tam ustune yurumez
        bool HedefSec(Oyuncu o)
        {
            var ev = EvVerisi.I; if (ev == null || ev.odalar.Length == 0) return false;
            OdaV en = null; float enP = -99f;
            foreach (var r in ev.odalar)
            {
                if (r.ad == "GizliOda" || r.ad == "NineOdasi" || r.ad == "CatiMerdiven" || r.ad == "ServisMerdiven") continue;
                if (r.ad == "CatiArasi" && o.oda != "CatiArasi") continue;
                var d = r.Orta - o.transform.position; d.y *= 2.2f;
                float p = d.magnitude * (uzaklas ? 0.16f : -0.13f) + Random.Range(0f, 2.3f) - (r.Icinde(transform.position) ? 1.6f : 0f) - (r.ad == o.oda ? 0.5f : 0f);
                if (p > enP) { enP = p; en = r; }
            }
            for (int i = 0; en != null && i < 6; i++)
            {
                var b = en.Boyut; var p = en.Orta + new Vector3(Random.Range(-0.38f, 0.38f) * b.x, 0.1f, Random.Range(-0.38f, 0.38f) * b.z);
                if (Git(p)) { uzaklas = false; return true; }
            }
            return false;
        }

        bool Git(Vector3 p)
        {
            if (!NavMesh.SamplePosition(p, out var v, 1.6f, NavMesh.AllAreas)) return false;
            if (!aj.CalculatePath(v.position, yol.P) || yol.P.status != NavMeshPathStatus.PathComplete) return false;
            aj.SetPath(yol.P); hedef = v.position; hedefVar = true; takil = 0f;
            return true;
        }

        bool Ulasti(float pay) => hedefVar && !aj.pathPending && (transform.position - hedef).sqrMagnitude < (pay + 0.25f) * (pay + 0.25f);

        void Arastir(float dt)
        {
            aj.speed = 1.85f * Zor;
            if (bekle > 0f) { bekle -= dt; aj.isStopped = true; Anim("Bak"); DonKi(sonGorulen, dt); return; }
            if (!hedefVar && !Git(sonGorulen)) { AramayaGec(); return; }
            aj.isStopped = kapiBekle > 0f; Anim("Yuru", 1.75f);
            if (Ulasti(0.9f) || Time.time - durumBas > 22f) AramayaGec();
            Takilma(dt);
        }

        void AramayaGec() { DurumGec(HayaletDurum.Ara); araSon = Time.time + Random.Range(9f, 15f); bekle = 1.6f; }

        void Kovala(Oyuncu o, bool goruyor, float uzak, float dt)
        {
            if (atilis > 0f)
            {
                atilis -= dt; durumBas = Time.time; aj.isStopped = true; DonKi(o.transform.position, dt * 1.8f);
                Anim(emekler ? "Emekle" : "Bekle", emekler ? 0.4f : 3.2f, 0.12f); Yuz(atilis > 0f ? 1f : 0f);
                if (goruyor) sonGorulen = o.transform.position;
                return;
            }
            float gecen = Time.time - durumBas;
            aj.speed = (emekler ? 1.75f : Mathf.Lerp(2.6f, 3.55f, Mathf.Clamp01(gecen / 2.5f))) * Zor;
            bool sezgi = Time.time - sonGorme < 1.4f;          // koseyi donunce hemen kaybetmez
            if (o.Sakli)
            {
                if (!sakliyor) { sakliyor = true; gordu = Time.time - sonGorme < Oyun.I.ZorDolap && Vector3.Distance(transform.position, o.transform.position) < 9f; }
                if (!gordu) { sonGorulen = o.saklandigi.CikisNokta; if (Vector3.Distance(transform.position, sonGorulen) < 3.5f || gecen > 3f) { sakliyor = false; AramayaGec(); return; } }
                else sonGorulen = o.saklandigi.CikisNokta;
            }
            else { sakliyor = false; if (sezgi) sonGorulen = o.transform.position; }

            gorSure -= dt;
            if (gorSure <= 0f) { gorSure = 0.16f; if (!Git(sonGorulen)) { aj.SetDestination(sonGorulen); hedef = sonGorulen; hedefVar = true; } }
            aj.isStopped = kapiBekle > 0f;
            if (kapiBekle > 0f) Anim("Bekle");
            else if (emekler) Anim("Emekle", Mathf.Clamp(aj.velocity.magnitude / 0.508f, 0.8f, 2.6f), 0.35f);
            else Anim("Kos", Mathf.Clamp(aj.velocity.magnitude / 4.142f, 0.62f, 1.15f), 0.18f);
            if (Time.time - ciglikSon > 7.5f) { ciglikSon = Time.time + Random.Range(0f, 4f); Ses.Nokta(Random.value < 0.35f ? Ses.Sec("Ciglik", 3) : Ses.Sec("Hirilti", 3), Kafa, 0.8f, 30f); }

            float yer = Vector3.Distance(new Vector3(transform.position.x, 0, transform.position.z), new Vector3(o.transform.position.x, 0, o.transform.position.z));
            bool ayniKat = Mathf.Abs(transform.position.y - o.transform.position.y) < 1.1f;
            if (ayniKat && ((goruyor && yer < 1.15f) || (o.Sakli && gordu && Vector3.Distance(transform.position, sonGorulen) < 1.1f))) { Oyun.I.Yakalandi(); return; }
            if (!goruyor && !sezgi && Ulasti(0.8f)) AramayaGec();
            else if (gecen > 40f && !goruyor) Kaybol(Oyun.I.ZorDinlenme * Random.Range(30f, 50f));       // sonsuz kovalamaca olmasin
        }

        void Ara(Oyuncu o, float dt)
        {
            aj.speed = 1.5f * Zor;
            if (Time.time > araSon)
            {
                // Izini kaybetti: cogunlukla cekip gider, kalirsa evin uzak bir yerine yurur. Yoksa dolaptan her ciktiginda ayni kovalamaca baslar
                if (Random.value < (kovaladi ? 0.88f : 0.65f) && !o.Goruyor(Kafa, 0.4f)) Kaybol(Oyun.I.ZorDinlenme * Random.Range(kovaladi ? 32f : 22f, kovaladi ? 55f : 40f));
                else { bekle = 0.5f; turSure = Random.Range(40f, 80f); DurumGec(HayaletDurum.Dolas); uzaklas = true; }
                kovaladi = false; return;
            }
            if (bekle > 0f) { bekle -= dt; aj.isStopped = true; Anim("Bak", 1.15f); return; }
            if (!hedefVar)
            {
                // Bazen saklandigin dolabin onune kadar gelir, dinler ve gider
                bool dolap = o.Sakli && Random.value < 0.35f && Vector3.Distance(o.transform.position, transform.position) < 7f;
                var p = dolap ? o.saklandigi.CikisNokta + (o.saklandigi.CikisNokta - o.saklandigi.IcNokta) * 0.8f : sonGorulen + new Vector3(Random.Range(-4.5f, 4.5f), 0, Random.Range(-4.5f, 4.5f));
                if (!Git(p)) { bekle = 0.4f; return; }
                if (dolap && Time.time > hirSure) { hirSure = Time.time + 10f; Ses.Nokta(Ses.Sec("Hirilti", 3), Kafa, 0.7f, 16f); }
            }
            aj.isStopped = kapiBekle > 0f; Anim("Yuru", 1.5f);
            if (Ulasti(0.6f)) { hedefVar = false; bekle = Random.Range(1.2f, 2.8f); }
            Takilma(dt);
        }

        void Takilma(float dt)
        {
            if (kapiBekle > 0f || aj.isStopped) return;
            takil = aj.velocity.sqrMagnitude < 0.02f ? takil + dt : 0f;
            if (takil > 2.2f) { takil = 0f; hedefVar = false; bekle = 0.3f; }
        }

        void DonKi(Vector3 p, float dt)
        {
            var d = p - transform.position; d.y = 0; if (d.sqrMagnitude < 0.05f) return;
            transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(d), 190f * dt);
        }

        // Onundeki kapali kapilari acar; kovalarken carparak
        void Kapilar(float dt)
        {
            if (kapiBekle > 0f) { kapiBekle -= dt; return; }
            foreach (var k in Kapi.Hepsi)
            {
                if (k == null || !k.AnaKanat || k.kilitli || k.aciklik > 0.6f) continue;
                var d = k.Orta - (transform.position + Vector3.up); if (Mathf.Abs(d.y) > 1.3f) continue; d.y = 0;
                if (d.sqrMagnitude > 1.7f * 1.7f || Vector3.Dot(d.normalized, aj.desiredVelocity.sqrMagnitude > 0.05f ? aj.desiredVelocity.normalized : transform.forward) < 0.35f) continue;
                if (k.acik && k.Hareketli) { kapiBekle = 0.15f; return; }
                bool hizli = durum == HayaletDurum.Kovala;
                k.Ac(hizli ? 0.32f : 1.5f); kapiBekle = hizli ? 0.42f : 1.1f;
                if (hizli) { Ses.Nokta("Kapi_Carp", k.Orta, 0.7f, 26f, 1.2f); if (Oyuncu.I != null) Oyuncu.I.Sars(0.2f); }
                return;
            }
        }

        void AdimSesi(float dt)
        {
            adimYol += (transform.position - oncekiYer).magnitude; oncekiYer = transform.position;
            float boy = durum == HayaletDurum.Kovala ? (emekler ? 0.55f : 1.45f) : 0.78f;
            if (adimYol < boy) return;
            adimYol = 0f; bool hiz = durum == HayaletDurum.Kovala;
            Ses.Nokta(Ses.Sec("Hayalet_Adim", 5), transform.position + Vector3.up * 0.1f, hiz ? 0.95f : 0.5f, hiz ? 24f : 15f, Random.Range(0.9f, 1.08f));
        }

        // Oyuncu onu ekranda ilk gordugunde irkilme
        void OyuncuGorunce(Oyuncu o, float dt)
        {
            if (Time.time - sokSon < 38f || !o.Goruyor(Kafa, 0.80f, 16f)) return;
            sokSon = Time.time; Ses.Duz(Ses.Sec("Vurus", 4), 0.55f); o.Kork(0.9f); o.Sars(0.25f);
        }

        // Oyuncudan uzakta, gorunmeyen bir yerde ortaya cikar
        public bool UzaktaBelir(float enAz, float enCok)
        {
            var o = Oyuncu.I; var ev = EvVerisi.I; if (o == null || ev == null || ev.odalar.Length == 0) return false;
            for (int i = 0; i < 24; i++)
            {
                var r = ev.odalar[Random.Range(0, ev.odalar.Length)];
                if (r.ad == "GizliOda" || r.ad == "NineOdasi" || r.ad == o.oda || r.ad == "CatiArasi") continue;
                var b = r.Boyut; var p = r.Orta + new Vector3(Random.Range(-0.35f, 0.35f) * b.x, 0.1f, Random.Range(-0.35f, 0.35f) * b.z);
                var d = p - o.transform.position; d.y *= 1.6f; float u = d.magnitude;
                if (u < enAz || u > enCok || o.Goruyor(p + Vector3.up * 1.6f, 0.2f)) continue;
                if (!NavMesh.SamplePosition(p, out var v, 1.2f, NavMesh.AllAreas)) continue;
                if (!NavMesh.SamplePosition(o.transform.position, out var ov, 1.5f, NavMesh.AllAreas) || !NavMesh.CalculatePath(v.position, ov.position, NavMesh.AllAreas, yol.P) || yol.P.status != NavMeshPathStatus.PathComplete) continue;
                return Belir(v.position);
            }
            return false;
        }

        public void Sersemlet()
        {
            if (aj.enabled && aj.isOnNavMesh) { aj.isStopped = true; aj.ResetPath(); }
            DurumGec(HayaletDurum.Sersem); Yuz(0.8f); klip = ""; Anim("Sersem", 1f, 0.08f);
            Ses.Nokta("Ciglik_2", Kafa, 1f, 40f, 0.85f, false);
        }

        // Oyuncuyu yakaladigi an: yuz yuze gelir
        public void YakalaSahnesi()
        {
            var o = Oyuncu.I; Durdur(); durum = HayaletDurum.Yakala;
            var on = o.transform.position - transform.position; on.y = 0; if (on.sqrMagnitude < 0.01f) on = -o.transform.forward; on.Normalize();
            var p = o.transform.position - on * 0.92f; p.y = o.transform.position.y;
            transform.SetPositionAndRotation(p, Quaternion.LookRotation(on)); if (model != null) model.localPosition = Vector3.zero;
            Goster(true); Yuz(1f); klip = ""; Anim("Yakala", 1.1f, 0.05f);
        }

        void LateUpdate()
        {
            if (!Gorunur) return;
            // Model merdivende havada kalmasin
            if (model != null && aj.enabled && durum != HayaletDurum.Sahne)
            {
                float y = 0f;
                if (Physics.Raycast(transform.position + Vector3.up * 0.7f, Vector3.down, out var v, 1.5f, Katman.KatiMaske, QueryTriggerInteraction.Ignore)) y = Mathf.Clamp(v.point.y - transform.position.y, -0.35f, 0.3f);
                var l = model.localPosition; l.y = Mathf.Lerp(l.y, y, 1f - Mathf.Exp(-12f * Time.deltaTime)); model.localPosition = l;
            }
            // Basini oyuncuya cevirir
            var o = Oyuncu.I; if (kafa == null || o == null) return;
            var h = o.Goz - kafa.position; float u = h.magnitude;
            bool bak = u < 11f && u > 0.3f && klip != "Yakala" && klip != "Sersem" && klip != "Baglan" && klip != "Cokmus" && Vector3.Angle(transform.forward, h) < 95f;
            bakAgirlik = Mathf.MoveTowards(bakAgirlik, bak ? 0.85f : 0f, Time.deltaTime * 1.1f);
            if (bakAgirlik <= 0.01f) return;
            var fark = Quaternion.FromToRotation(transform.forward, h.normalized);
            fark.ToAngleAxis(out float a, out Vector3 eks); if (a > 180f) { a = 360f - a; eks = -eks; }
            if (float.IsNaN(eks.x) || eks.sqrMagnitude < 0.01f) return;
            var don = Quaternion.AngleAxis(Mathf.Min(a, 68f) * bakAgirlik * 0.5f, eks);
            if (boyun != null) boyun.rotation = don * boyun.rotation;
            kafa.rotation = don * kafa.rotation;
        }
    }

    // Sac kemiklerini yay gibi sallar; animasyondan sonra calisir
    public class SacFizik : MonoBehaviour
    {
        class Zincir { public Transform[] k; public Vector3[] uc, hiz; public Quaternion[] ilk; public float[] boy; public Vector3[] eks; }
        readonly List<Zincir> z = new List<Zincir>();

        public void Kur(Transform kafa)
        {
            z.Clear();
            foreach (Transform c in kafa)
            {
                if (!c.name.StartsWith("sac_")) continue;
                var L = new List<Transform>(); var t = c;
                while (t != null) { L.Add(t); Transform s = null; foreach (Transform a in t) if (a.name.StartsWith("sac_")) { s = a; break; } t = s; }
                var n = L.Count; var q = new Zincir { k = L.ToArray(), uc = new Vector3[n], hiz = new Vector3[n], ilk = new Quaternion[n], boy = new float[n], eks = new Vector3[n] };
                for (int i = 0; i < n; i++)
                {
                    q.ilk[i] = L[i].localRotation;
                    var l = i + 1 < n ? L[i + 1].localPosition : (i > 0 ? L[i].localPosition : Vector3.up * 0.15f);
                    q.boy[i] = Mathf.Max(0.03f, l.magnitude); q.eks[i] = l.normalized; q.uc[i] = L[i].TransformPoint(l);
                }
                z.Add(q);
            }
        }

        void LateUpdate()
        {
            float dt = Mathf.Min(Time.deltaTime, 0.033f); if (dt <= 0f) return;
            foreach (var q in z)
                for (int i = 0; i < q.k.Length; i++)
                {
                    var t = q.k[i]; if (t == null) continue;
                    t.localRotation = q.ilk[i];
                    var hedef = t.TransformPoint(q.eks[i] * q.boy[i]);
                    float sert = Mathf.Lerp(95f, 34f, i / 3f);
                    if ((q.uc[i] - hedef).sqrMagnitude > 1f) { q.uc[i] = hedef; q.hiz[i] = Vector3.zero; }      // isinlanma
                    q.hiz[i] += ((hedef - q.uc[i]) * sert + Vector3.down * 2.4f) * dt; q.hiz[i] *= Mathf.Exp(-5.5f * dt); q.uc[i] += q.hiz[i] * dt;
                    var d = q.uc[i] - t.position; if (d.sqrMagnitude < 1e-6f) continue;
                    q.uc[i] = t.position + d.normalized * q.boy[i];
                    t.rotation = Quaternion.FromToRotation(t.TransformDirection(q.eks[i]), d) * t.rotation;
                }
        }
    }
}
