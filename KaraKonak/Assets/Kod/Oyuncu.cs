using System.Collections;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

namespace KaraKonak
{
    // Birinci sahis oyuncu: yurume, egilme, bakma, el feneri, saklanma
    public class Oyuncu : MonoBehaviour
    {
        public static Oyuncu I;

        [Header("Parcalar (sahne kurucu baglar)")]
        public CharacterController cc;
        public Transform bas;                 // kafa: yukari/asagi bakis ve sallanma
        public Camera kamera;
        public Transform fenerKok;            // eldeki fener (gecikmeli doner)
        public Light fenerIsik, yansimaIsik;  // yansima: isigin duvardan sekmesini taklit eden zayif isik

        [Header("Hareket (m/sn)")]
        public float yurume = 2.05f, kosma = 3.95f, egilme = 1.15f;
        public float boyAyakta = 1.76f, boyEgik = 1.08f;
        // Unity basamak payini boyun ustune ekler; carpisma kapsulu bu yuzden goz hizasindan kisa. Yoksa 2 m'lik kapilarda takilirsin.
        const float KafaPayi = 0.20f;
        float tavanPay;

        [System.NonSerialized] public bool kilitli;          // sahne/konusma sirasinda hareket yok
        [System.NonSerialized] public bool bakisKilitli;
        [System.NonSerialized] public bool fenerVar, fenerAcik;
        [System.NonSerialized] public float pil = 1f, dayanma = 1f, korku;
        [System.NonSerialized] public int yedekPil, civi;
        [System.NonSerialized] public bool egik, kosuyor, hareketli;
        [System.NonSerialized] public float fenerBozuk;      // > 0: fener calismiyor (korkutma)
        [System.NonSerialized] public string oda = "Bahce";
        [System.NonSerialized] public SaklanmaYeri saklandigi;
        [System.NonSerialized] public float saklanmaAni;
        public bool Sakli => saklandigi != null;

        float yaw, pitch, dikeyHiz, adimYol, sallan, sarsinti, nefes, fenerGuc = 1900f, odaSure, yorgun;
        Vector3 hizYatay; Vector2 fenerGecikme;
        bool solAdim, egilKilit;
        Etkilesim aktif; float basili;
        HDAdditionalLightData fenerHD;
        AudioSource nefesSes, kalpSes; float kalpSure;
        readonly RaycastHit[] vurus = new RaycastHit[8];

        // Hem sahne kurucu (Editor) hem oyun, oyuncuyu bu fonksiyonla olusturur
        public static Oyuncu Olustur(EvVerisi ev)
        {
            var g = new GameObject("Oyuncu") { layer = Katman.Oyuncu, tag = "Player" };
            var o = g.AddComponent<Oyuncu>();
            o.cc = g.AddComponent<CharacterController>();
            o.cc.height = o.boyAyakta - KafaPayi; o.cc.center = Vector3.up * (o.cc.height * 0.5f); o.cc.radius = 0.27f; o.cc.stepOffset = 0.25f; o.cc.slopeLimit = 55f; o.cc.skinWidth = 0.04f; o.cc.minMoveDistance = 0f;

            o.bas = new GameObject("Bas").transform; o.bas.SetParent(g.transform, false); o.bas.localPosition = Vector3.up * (o.boyAyakta - 0.12f);
            var k = new GameObject("Kamera") { tag = "MainCamera" }; k.transform.SetParent(o.bas, false);
            o.kamera = k.AddComponent<Camera>();
            o.kamera.fieldOfView = 62f; o.kamera.nearClipPlane = 0.04f; o.kamera.farClipPlane = 160f;
            o.kamera.cullingMask = ~(1 << Katman.SadeceAyna);        // bu katmani yalniz ayna gorur
            o.kamera.allowDynamicResolution = true;
            var hk = k.AddComponent<HDAdditionalCameraData>();
            hk.antialiasing = HDAdditionalCameraData.AntialiasingMode.TemporalAntialiasing;
            hk.allowDynamicResolution = true; hk.volumeLayerMask = ~0; hk.dithering = true;
            k.AddComponent<AudioListener>();

            // El feneri: gorunen model + spot isik
            o.fenerKok = new GameObject("Fener").transform; o.fenerKok.SetParent(o.bas, false); o.fenerKok.localPosition = Vector3.zero;
            if (ev != null && ev.fenerModeli != null)
            {
                var m = Instantiate(ev.fenerModeli, o.fenerKok); m.name = "Model"; m.transform.localPosition = new Vector3(0.20f, -0.19f, 0.36f); m.transform.localRotation = Quaternion.Euler(-4f, 176f, 0f);
                foreach (var r in m.GetComponentsInChildren<Renderer>()) { r.shadowCastingMode = ShadowCastingMode.Off; r.gameObject.layer = Katman.Oyuncu; }
                foreach (var c in m.GetComponentsInChildren<Collider>()) DestroyImmediate(c);
            }
            var fg = new GameObject("Isik"); fg.transform.SetParent(o.fenerKok, false); fg.transform.localPosition = new Vector3(0.16f, -0.13f, 0.12f);
            var fh = fg.AddHDLight(LightType.Spot); o.fenerIsik = fg.GetComponent<Light>();
            o.fenerIsik.lightUnit = LightUnit.Candela; o.fenerIsik.intensity = 900f; o.fenerIsik.range = 32f; o.fenerIsik.spotAngle = 58f; o.fenerIsik.innerSpotAngle = 20f;
            o.fenerIsik.useColorTemperature = false; o.fenerIsik.color = new Color(1f, 0.90f, 0.74f);
            o.fenerIsik.cullingMask = ~(1 << Katman.Oyuncu);
            fh.EnableShadows(true); fh.SetShadowResolutionOverride(true); fh.SetShadowResolution(1024); fh.shapeRadius = 0.02f; fh.volumetricDimmer = 0.55f; fh.shadowNearPlane = 0.12f;
            if (ev != null && ev.fenerCerezi != null) fh.SetCookie(ev.fenerCerezi);

            var yg = new GameObject("Yansima"); yg.transform.SetParent(o.fenerKok, false);
            var yh = yg.AddHDLight(LightType.Point); o.yansimaIsik = yg.GetComponent<Light>();
            o.yansimaIsik.lightUnit = LightUnit.Candela; o.yansimaIsik.intensity = 3f; o.yansimaIsik.range = 5f; o.yansimaIsik.useColorTemperature = false; o.yansimaIsik.color = new Color(1f, 0.86f, 0.68f);
            yh.EnableShadows(false); yh.affectSpecular = false; yh.affectsVolumetric = false; yh.shapeRadius = 0.3f;
            return o;
        }

        void Awake()
        {
            I = this;
            fenerHD = fenerIsik != null ? fenerIsik.GetComponent<HDAdditionalLightData>() : null;
            if (fenerIsik != null) fenerGuc = fenerIsik.intensity;
            FenerGoster(false);
            yaw = transform.eulerAngles.y;
        }

        void Start()
        {
            nefesSes = Yan("Nefes_Yorgun"); kalpSes = Yan(null);
        }

        AudioSource Yan(string ad)
        {
            var g = new GameObject("Ses"); g.transform.SetParent(bas, false);
            var a = g.AddComponent<AudioSource>(); a.spatialBlend = 0f; a.reverbZoneMix = 0f; a.playOnAwake = false; a.loop = ad != null; a.volume = 0f;
            if (ad != null) { a.clip = Ses.Klip(ad); if (a.clip != null) a.Play(); }
            return a;
        }

        public Vector3 Goz => kamera.transform.position;
        public Vector3 Bakis => kamera.transform.forward;
        // Hedef ekranda mi ve arada duvar yok mu
        public bool Goruyor(Vector3 p, float aci = 0.62f, float uzak = 40f)
        {
            var d = p - Goz; float m = d.magnitude;
            if (m > uzak || Vector3.Dot(Bakis, d / Mathf.Max(m, 0.01f)) < aci) return false;
            return !Physics.Linecast(Goz, p - d.normalized * 0.25f, Katman.DuvarMaske, QueryTriggerInteraction.Ignore);
        }

        public void Isinla(Vector3 p, float y)
        {
            cc.enabled = false; transform.position = p; yaw = y; pitch = 0f; transform.rotation = Quaternion.Euler(0, y, 0); hizYatay = Vector3.zero; dikeyHiz = 0f; cc.enabled = true; Kapi.CarpismaYenile();
            bas.localRotation = Quaternion.identity;
        }

        public float Yaw => yaw;
        public void Sars(float g) { sarsinti = Mathf.Max(sarsinti, g); }

        void Update()
        {
            var oyun = Oyun.I;
            if (oyun == null) return;
            float dt = Time.deltaTime;
            bool oynar = oyun.durum == Durum.Oynaniyor;
            if (dt <= 0f || oyun.durum == Durum.Menu) return;

            odaSure -= dt;
            if (odaSure <= 0f && EvVerisi.I != null) { odaSure = 0.15f; oda = EvVerisi.I.OdaAdi(transform.position + Vector3.up * 0.5f); }

            if (oynar && !bakisKilitli) Bak();
            if (saklandigi != null) { hareketli = kosuyor = false; if (oynar && !kilitli && Girdi.Etkiles && Time.time > saklanmaAni + 0.7f) SaklanmaktanCik(); }
            else Yuru(oynar && !kilitli, dt);

            FenerGuncelle(oynar && !kilitli, dt);
            BasGuncelle(dt);
            EtkilesimGuncelle(oynar && !kilitli && saklandigi == null, dt);
            KorkuGuncelle(dt);
        }

        void Bak()
        {
            var a = Ayarlar.I;
            var d = Girdi.Bakis(a != null ? a.hassasiyet : 1f);
            yaw += d.x; pitch = Mathf.Clamp(pitch - d.y * (a != null && a.tersY ? -1f : 1f), -84f, 84f);
            if (saklandigi != null)
            {
                float m = saklandigi.transform.eulerAngles.y + saklandigi.bakisAci;
                yaw = m + Mathf.Clamp(Mathf.DeltaAngle(m, yaw), -48f, 48f); pitch = Mathf.Clamp(pitch, -28f, 28f);
            }
            transform.rotation = Quaternion.Euler(0f, yaw, 0f);
        }

        void Yuru(bool oynar, float dt)
        {
            if (cc == null || !cc.enabled) return;
            var g = oynar ? Girdi.Hareket : Vector2.zero;
            if (oynar && Girdi.EgilDegistir) egilKilit = !egilKilit;
            bool istek = oynar && (egilKilit || Girdi.EgilBasili);
            if (!istek && egik && Physics.SphereCast(transform.position + Vector3.up * 0.4f, 0.22f, Vector3.up, out _, boyAyakta - 0.55f, Katman.DuvarMaske, QueryTriggerInteraction.Ignore)) istek = true; // tepesi alcak
            egik = istek;

            hareketli = g.sqrMagnitude > 0.02f;
            kosuyor = hareketli && !egik && oynar && Girdi.Kos && g.y > 0.1f && yorgun <= 0f && dayanma > 0.02f;
            yorgun -= dt;
            if (kosuyor) { dayanma -= dt / 7.5f; if (dayanma <= 0.02f) yorgun = 2.6f; if (egilKilit) egilKilit = false; }
            else dayanma += dt / (hareketli ? 11f : 6.5f);
            dayanma = Mathf.Clamp01(dayanma);

            float h = egik ? egilme : kosuyor ? kosma : yurume;
            var ist = (transform.right * g.x + transform.forward * g.y) * h;
            hizYatay = Vector3.MoveTowards(hizYatay, ist, dt * (ist.sqrMagnitude > hizYatay.sqrMagnitude ? 13f : 17f));
            dikeyHiz = cc.isGrounded ? -3.2f : dikeyHiz - 14f * dt;
            var once = transform.position;
            cc.Move((hizYatay + Vector3.up * dikeyHiz) * dt);
            if (transform.position.y < -14f) Isinla(new Vector3(11.25f, 0.2f, 3f), yaw);      // guvenlik: haritadan dusme

            float boy = Mathf.MoveTowards(cc.height, (egik ? boyEgik : boyAyakta) - KafaPayi, dt * 3.2f);
            cc.height = boy; cc.center = Vector3.up * (boy * 0.5f);

            var fark = transform.position - once; fark.y = 0f;
            float yol = Mathf.Min(fark.magnitude, 0.3f);
            adimYol += yol; sallan += yol;
            float adimBoy = egik ? 0.62f : kosuyor ? 1.28f : 0.80f;
            if (adimYol > adimBoy && cc.isGrounded) { adimYol = 0f; Adim(); }
        }

        // Unity, kapsul bir seye degince cagirir. Mankenler itilebilir
        void OnControllerColliderHit(ControllerColliderHit h) { if (h.moveDirection.y > -0.5f && Oyun.I != null && Oyun.I.yonetmen != null) Oyun.I.yonetmen.Itildi(h.collider, h.moveDirection); }

        static readonly System.Collections.Generic.Dictionary<string, int> adimSayi = new System.Collections.Generic.Dictionary<string, int>
        { ["Tahta"] = 8, ["Hali"] = 6, ["Tas"] = 7, ["Karo"] = 6, ["Cim"] = 6 };

        void Adim()
        {
            solAdim = !solAdim;
            string z = EvVerisi.I != null ? EvVerisi.I.Zemin(transform.position, oda) : "Tahta";
            float g = egik ? 0.14f : kosuyor ? 0.75f : 0.40f;
            Ses.Nokta(Ses.Sec("Adim_" + z, adimSayi[z]), transform.position + transform.right * (solAdim ? -0.12f : 0.12f), g, 12f, Random.Range(0.93f, 1.05f), false);
            if (oda != "Bahce") Oyun.I.Gurultu(transform.position, egik ? 0.9f : (kosuyor ? 11f : 4.2f) * (z == "Hali" ? 0.6f : 1f));
        }

        void BasGuncelle(float dt)
        {
            float yuk = (saklandigi != null ? saklandigi.gozYuksek : cc.height + KafaPayi) - 0.12f;
            // Alcak tavanin altinda (merdiven alti, kiris) bas kendiliginden egilir; yoksa kamera tavanin icine girer
            float egme = saklandigi == null && Physics.SphereCast(transform.position + Vector3.up * 0.55f, 0.13f, Vector3.up, out var tavan, yuk - 0.55f, Katman.DuvarMaske, QueryTriggerInteraction.Ignore) ? Mathf.Min(yuk - 0.55f - tavan.distance, 0.4f) : 0f;
            tavanPay = Mathf.MoveTowards(tavanPay, egme, dt * (egme > tavanPay ? 4f : 0.8f)); yuk -= tavanPay;
            float gen = saklandigi != null ? 0f : egik ? 0.012f : kosuyor ? 0.042f : 0.022f;
            float faz = sallan * (kosuyor ? 4.6f : 6.6f);
            float hiz01 = Mathf.Clamp01(hizYatay.magnitude / 2f);
            nefes += dt * Mathf.Lerp(1.4f, 3.2f, Mathf.Max(korku, 1f - dayanma));
            var hd = new Vector3(Mathf.Cos(faz * 0.5f) * gen * 0.7f * hiz01, Mathf.Sin(faz) * gen * hiz01 + Mathf.Sin(nefes) * 0.004f, 0f);
            bas.localPosition = Vector3.Lerp(bas.localPosition, new Vector3(hd.x, yuk + hd.y, 0f), 1f - Mathf.Exp(-16f * dt));
            sarsinti = Mathf.MoveTowards(sarsinti, 0f, dt * (sarsinti > 0.5f ? 0.9f : 0.55f));
            float t = Time.time * 21f, s = sarsinti * sarsinti * 7.5f + korku * 0.10f;
            var sar = new Vector3((Mathf.PerlinNoise(t, 1f) - 0.5f) * s, (Mathf.PerlinNoise(2f, t) - 0.5f) * s, (Mathf.PerlinNoise(t, 5f) - 0.5f) * s * 1.3f + Mathf.Cos(faz * 0.5f) * gen * 14f * hiz01);
            bas.localRotation = Quaternion.Euler(pitch, 0f, 0f) * Quaternion.Euler(sar);
        }

        // ------------------------------------------------------------------ fener
        public void FenerGoster(bool a)
        {
            fenerAcik = a && fenerVar;
            if (fenerKok != null) { var m = fenerKok.Find("Model"); if (m != null) m.gameObject.SetActive(fenerVar); }
            if (fenerIsik != null) fenerIsik.enabled = fenerAcik;
            if (yansimaIsik != null) yansimaIsik.enabled = fenerAcik;
        }

        void FenerGuncelle(bool oynar, float dt)
        {
            if (fenerIsik == null) return;
            if (oynar && fenerVar && Girdi.Fener)
            {
                if (!fenerAcik && pil <= 0f && !PilDegistir()) { Ses.Duz("Fener_Bitti", 0.7f); Arayuz.Mesaj("Pil bitti. Evde pil aramalısın."); }
                else { FenerGoster(!fenerAcik); Ses.Duz("Fener_Tik", 0.6f); if (oda != "Bahce") Oyun.I.Gurultu(transform.position, 1.6f); }
            }
            if (oynar && fenerVar && Girdi.PilTak && pil < 0.9f) { if (!PilDegistir()) Arayuz.Mesaj("Yedek pilin yok."); }

            // Fener elde biraz gecikerek doner; bu, agirlik hissi verir
            var g = Girdi.Bakis(1f);
            fenerGecikme = Vector2.Lerp(fenerGecikme, oynar ? new Vector2(Mathf.Clamp(-g.x * 1.6f, -7f, 7f), Mathf.Clamp(g.y * 1.6f, -7f, 7f)) : Vector2.zero, 1f - Mathf.Exp(-7f * dt));
            float yur = Mathf.Clamp01(hizYatay.magnitude / 2f);
            fenerKok.localRotation = Quaternion.Euler(fenerGecikme.y + Mathf.Sin(sallan * 6.6f) * 0.55f * yur, fenerGecikme.x + Mathf.Cos(sallan * 3.3f) * 0.75f * yur, 0f);

            if (!fenerAcik) return;
            float omur = Oyun.I != null ? Oyun.I.PilOmru : 300f;
            pil = Mathf.Max(0f, pil - dt / omur);
            if (pil <= 0f && !PilDegistir()) { FenerGoster(false); Ses.Duz("Fener_Bitti", 0.8f); Arayuz.Mesaj("Fenerin pili bitti."); return; }

            fenerBozuk = Mathf.Max(0f, fenerBozuk - dt);
            float c = Mathf.Lerp(0.42f, 1f, Mathf.Clamp01(pil / 0.18f));
            if (pil < 0.14f && Mathf.PerlinNoise(Time.time * 9f, 3f) > 0.66f) c *= 0.35f;
            var hy = Hayalet.I;
            if (hy != null && hy.Gorunur)      // o yaklastikca fener tekler
            {
                float d = Vector3.Distance(hy.transform.position, transform.position);
                if (d < 7f && Mathf.PerlinNoise(Time.time * 13f, 7f) > Mathf.Lerp(0.45f, 0.78f, d / 7f)) c *= Random.Range(0.12f, 0.6f);
            }
            if (fenerBozuk > 0f) c *= fenerBozuk > 0.5f ? 0f : (Random.value > 0.5f ? 0.7f : 0.03f);

            // Yakin duvarda goz kamastirmasin: mesafeye gore kisilir
            float uz = 12f;
            if (Physics.Raycast(Goz, fenerIsik.transform.forward, out var v, 14f, Katman.BakisMaske | (1 << Katman.Hayalet), QueryTriggerInteraction.Ignore)) uz = v.distance;
            if (hy != null && hy.Gorunur) { var hk = hy.Kafa - Goz; if (hk.magnitude < uz && Vector3.Angle(hk, fenerIsik.transform.forward) < 24f) uz = hk.magnitude; }
            float k = Mathf.Lerp(0.13f, 1f, Mathf.InverseLerp(0.5f, 6.5f, uz));
            float hedef = fenerGuc * c * k;
            fenerIsik.intensity = Mathf.Lerp(fenerIsik.intensity, hedef, 1f - Mathf.Exp(-(c < 0.9f ? 60f : 9f) * dt));
            if (yansimaIsik != null)
            {
                bool gi = Ayarlar.I != null && Ayarlar.I.EkranGI;      // yuksek kalitede gercek yansima hesaplanir
                yansimaIsik.enabled = !gi && uz < 11f;
                yansimaIsik.transform.position = Goz + fenerIsik.transform.forward * Mathf.Max(0.3f, uz - 0.55f);
                yansimaIsik.intensity = fenerIsik.intensity * 0.0042f * Mathf.Clamp01(1.3f - uz / 11f) * (1f + uz * 0.18f);
            }
        }

        bool PilDegistir()
        {
            if (yedekPil <= 0) return false;
            yedekPil--; pil = 1f; Ses.Duz("Pil_Tak", 0.8f); Arayuz.Mesaj("Pil değiştirildi. Yedek: " + yedekPil);
            return true;
        }

        // ------------------------------------------------------------------ etkilesim
        void EtkilesimGuncelle(bool oynar, float dt)
        {
            Etkilesim e = null;
            if (oynar)
            {
                e = Ara(0f);
                if (e == null) e = Ara(0.11f);
            }
            bool yeni = e != aktif;
            if (yeni) { if (aktif != null) aktif.dolan = 0f; aktif = e; basili = 0f; }
            if (Arayuz.I != null) Arayuz.I.Ipucu(aktif != null ? aktif.Ipucu : null, aktif != null && aktif.basiliSure > 0f ? basili / aktif.basiliSure : 0f, aktif != null && aktif.basiliSure > 0f);
            if (aktif == null || yeni) return;       // notu kapatan E, ayni karede notu yeniden acmasin
            if (aktif.basiliSure > 0f)
            {
                basili = Girdi.EtkilesBasili ? basili + dt : Mathf.Max(0f, basili - dt * 3f);
                aktif.dolan = basili / aktif.basiliSure;
                if (basili >= aktif.basiliSure) { basili = 0f; aktif.dolan = 0f; aktif.Etkiles(); }
            }
            else if (Girdi.Etkiles) aktif.Etkiles();
        }

        Etkilesim Ara(float yaricap)
        {
            int n = yaricap <= 0f
                ? Physics.RaycastNonAlloc(Goz, Bakis, vurus, 3f, Katman.BakisMaske, QueryTriggerInteraction.Collide)
                : Physics.SphereCastNonAlloc(Goz, yaricap, Bakis, vurus, 3f, Katman.BakisMaske, QueryTriggerInteraction.Collide);
            Etkilesim en = null; float enD = 99f, duvar = 99f;
            for (int i = 0; i < n; i++)
            {
                var c = vurus[i].collider; float d = vurus[i].distance;
                if (c == null) continue;
                var e = c.GetComponentInParent<Etkilesim>();
                if (e != null && e.Ipucu != null) { if (d < e.menzil && d < enD) { en = e; enD = d; } }
                else if (!c.isTrigger && d < duvar) duvar = d;
            }
            return en != null && enD <= duvar + 0.30f ? en : null;      // duvarin arkasindaki esyaya uzanamaz
        }

        // ------------------------------------------------------------------ saklanma
        public void Saklan(SaklanmaYeri s)
        {
            if (saklandigi != null || kilitli) return;
            saklandigi = s; saklanmaAni = Time.time; cc.enabled = false; hizYatay = Vector3.zero; egilKilit = false;
            transform.position = s.IcNokta; yaw = s.transform.eulerAngles.y + s.bakisAci; pitch = 0f; transform.rotation = Quaternion.Euler(0, yaw, 0);
            Ses.Nokta("Dolap_Ac", s.IcNokta + Vector3.up, 0.6f, 9f, 1f, false);
            if (fenerAcik) FenerGoster(false);
            if (Oyun.I != null) Oyun.I.Gurultu(transform.position, 2f);
            if (Arayuz.I != null) Arayuz.I.Saklandi(true, s.aralikli);
        }

        public void SaklanmaktanCik()
        {
            if (saklandigi == null) return;
            var s = saklandigi; saklandigi = null;
            Isinla(s.CikisNokta, yaw);
            Ses.Nokta("Dolap_Kapat", transform.position + Vector3.up, 0.6f, 9f, 1f, false);
            if (Oyun.I != null) Oyun.I.Gurultu(transform.position, 2.4f);
            if (Arayuz.I != null) Arayuz.I.Saklandi(false, false);
        }

        // ------------------------------------------------------------------ korku (kalp, nefes)
        void KorkuGuncelle(float dt)
        {
            float h = 0f; var hy = Hayalet.I;
            if (hy != null && hy.EvdeGeziyor)
            {
                float d = Vector3.Distance(hy.transform.position, transform.position);
                h = Mathf.Clamp01(1f - (d - 2f) / 11f) * (hy.durum == HayaletDurum.Kovala ? 1f : 0.65f);
                if (hy.durum == HayaletDurum.Kovala) h = Mathf.Max(h, 0.7f);
            }
            korku = Mathf.MoveTowards(korku, Mathf.Max(h, ekKorku), dt * (h > korku ? 1.5f : 0.16f));
            ekKorku = Mathf.MoveTowards(ekKorku, 0f, dt * 0.12f);
            if (nefesSes != null) nefesSes.volume = Mathf.MoveTowards(nefesSes.volume, saklandigi != null ? 0.10f * korku : Mathf.Clamp01(0.95f - dayanma * 1.5f) * 0.55f + korku * 0.22f, dt * 0.6f);
            kalpSure -= dt;
            if (korku > 0.12f && kalpSure <= 0f && kalpSes != null) { kalpSure = Mathf.Lerp(1.05f, 0.46f, korku); var k = Ses.Klip("Kalp"); if (k != null) { kalpSes.volume = 1f; kalpSes.PlayOneShot(k, Mathf.Lerp(0.22f, 0.95f, korku)); } }
        }
        float ekKorku;
        public void Kork(float g) { ekKorku = Mathf.Max(ekKorku, g); }

        // ------------------------------------------------------------------ yonetmen icin yardimcilar
        // Bakisi yumusakca bir noktaya cevirir (telefon, hayaletle yuz yuze...)
        public IEnumerator BakZorla(Vector3 hedef, float sure, bool birak = true)
        {
            bakisKilitli = true;
            float y0 = yaw, p0 = pitch;
            for (float t = 0f; t < 1f; t += Time.deltaTime / Mathf.Max(0.05f, sure))
            {
                BakisYaz(hedef, y0, p0, Mathf.SmoothStep(0f, 1f, t));
                yield return null;
            }
            BakisYaz(hedef, y0, p0, 1f);
            if (birak) bakisKilitli = false;
        }

        void BakisYaz(Vector3 hedef, float y0, float p0, float t)
        {
            var d = hedef - Goz; if (d.sqrMagnitude < 0.0001f) return;
            float y1 = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, p1 = -Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg;
            yaw = Mathf.LerpAngle(y0, y1, t); pitch = Mathf.Lerp(p0, Mathf.Clamp(p1, -84f, 84f), t);
            transform.rotation = Quaternion.Euler(0f, yaw, 0f);
        }

        public void BakHemen(Vector3 hedef) => BakisYaz(hedef, yaw, pitch, 1f);
    }

    // Dolap ya da merdiven alti: icine girince hayalet seni goremez (gozunun onunde girmediysen)
    public class SaklanmaYeri : MonoBehaviour
    {
        public Vector3 ic, cikis; public float bakisAci, gozYuksek = 1.6f; public bool aralikli = true;
        public Vector3 IcNokta => transform.TransformPoint(ic);
        public Vector3 CikisNokta => transform.TransformPoint(cikis);
    }
}
