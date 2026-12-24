using System.Collections;
using UnityEngine;

namespace KaraKonak
{
    // Yagmur, simsek, gok gurultusu ve odaya gore degisen ortam sesi
    public class Hava : MonoBehaviour
    {
        public static Hava I;
        [System.NonSerialized] public bool firtina = true;
        ParticleSystem yagmur; Transform yk; AudioSource cam; AudioReverbZone yanki;
        PencereV[] pencereler = new PencereV[0];
        float sira = 9f, ayGuc = 3f, tara; Light ay; Quaternion ayYon;
        bool caktiriyor;

        void Awake()
        {
            I = this;
            var ev = EvVerisi.I;
            if (ev != null)
            {
                ay = ev.ay; if (ay != null) { ayGuc = ay.intensity; ayYon = ay.transform.rotation; }
                if (ev.pencerelerJson != null) pencereler = JsonUtility.FromJson<PencerelerV>(ev.pencerelerJson.text).pencereler ?? pencereler;
                if (ev.yagmurMalzemesi != null) YagmurKur(ev.yagmurMalzemesi);
            }
        }

        void Start()
        {
            var g = new GameObject("CamSesi"); g.transform.SetParent(transform, false);
            cam = Ses.Dongu("Yagmur_Cam", g.transform, 0.7f, 9f, 1f);
            var y = new GameObject("Yanki"); y.transform.SetParent(transform, false);
            yanki = y.AddComponent<AudioReverbZone>(); yanki.minDistance = 40f; yanki.maxDistance = 60f; yanki.reverbPreset = AudioReverbPreset.Room;
        }

        void YagmurKur(Material m)
        {
            var g = new GameObject("Yagmur"); g.transform.SetParent(transform, false); yk = g.transform;
            yagmur = g.AddComponent<ParticleSystem>(); yagmur.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var a = yagmur.main; a.loop = true; a.startLifetime = 1.0f; a.startSpeed = 0f; a.startSize = new ParticleSystem.MinMaxCurve(0.008f, 0.016f); a.maxParticles = 3200; a.simulationSpace = ParticleSystemSimulationSpace.World; a.gravityModifier = 0f; a.startColor = new Color(0.62f, 0.70f, 0.82f, 0.30f); a.playOnAwake = false;
            var h = yagmur.velocityOverLifetime; h.enabled = true; h.space = ParticleSystemSimulationSpace.World; h.x = new ParticleSystem.MinMaxCurve(-1.7f, -1.1f); h.y = new ParticleSystem.MinMaxCurve(-13.5f, -11f); h.z = new ParticleSystem.MinMaxCurve(0.2f, 0.7f);
            var e = yagmur.emission; e.rateOverTime = 2600f;
            var s = yagmur.shape; s.shapeType = ParticleSystemShapeType.Box; s.scale = new Vector3(17f, 17f, 1f); s.rotation = new Vector3(90f, 0f, 0f);
            var c = yagmur.collision; c.enabled = true; c.type = ParticleSystemCollisionType.World; c.mode = ParticleSystemCollisionMode.Collision3D; c.quality = ParticleSystemCollisionQuality.Medium; c.lifetimeLoss = 1f; c.bounce = 0f; c.dampen = 1f; c.collidesWith = Katman.KatiMaske; c.radiusScale = 0.1f;
            var r = g.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = m; r.renderMode = ParticleSystemRenderMode.Stretch; r.lengthScale = 1f; r.velocityScale = 0.028f; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false;
        }

        PencereV Yakin(Vector3 p, out float uz)
        {
            PencereV en = null; uz = 1e9f;
            foreach (var w in pencereler)
            {
                float d = new Vector3(w.x - p.x, (w.y - p.y) * 1.8f, w.z - p.z).sqrMagnitude;
                if (d < uz) { uz = d; en = w; }
            }
            uz = Mathf.Sqrt(uz);
            return en;
        }

        void Update()
        {
            var o = Oyuncu.I; if (o == null || Oyun.I == null) return;
            var p = o.kamera != null ? o.kamera.transform.position : o.transform.position;
            tara -= Time.deltaTime;
            if (tara <= 0f)
            {
                tara = 0.3f;
                string oda = EvVerisi.I != null ? EvVerisi.I.OdaAdi(p) : "Bahce";
                bool dis = oda == "Bahce", bod = p.y < -0.9f && !dis;
                Ses.Ortam(dis ? "Ortam_Disari" : oda == "GizliOda" ? "Ortam_Gizli" : bod ? "Ortam_Bodrum" : oda == "CatiArasi" || oda == "CatiMerdiven" ? "Ortam_Cati" : "Ortam_Ev");
                // Odanin buyuklugune gore yanki
                if (yanki != null)
                {
                    yanki.transform.position = p;
                    var yp = dis ? AudioReverbPreset.Forest : oda == "GizliOda" ? AudioReverbPreset.Cave : bod ? AudioReverbPreset.StoneCorridor : oda == "Antre" ? AudioReverbPreset.Stoneroom : oda == "Banyo" ? AudioReverbPreset.Bathroom : oda == "ZeminKoridor" || oda == "UstKoridor" || oda == "ServisMerdiven" ? AudioReverbPreset.Hallway : AudioReverbPreset.Livingroom;
                    if (yanki.reverbPreset != yp) yanki.reverbPreset = yp;
                }
                var w = Yakin(p, out float uz);
                if (cam != null && w != null) { cam.transform.parent.position = new Vector3(w.x, w.y, w.z); var d = cam.GetComponent<DonguSes>(); if (d != null) d.guc = dis || !firtina ? 0f : 0.7f; }
                if (yagmur != null)
                {
                    bool gor = firtina && (dis || (w != null && uz < 11f && !bod));
                    if (gor != yagmur.isEmitting) { if (gor) yagmur.Play(); else yagmur.Stop(true, ParticleSystemStopBehavior.StopEmitting); }
                    if (gor)
                    {
                        // Disarida oyuncunun ustunde, iceride en yakin pencerenin onunde yagar
                        var s = yagmur.shape; var e = yagmur.emission;
                        if (dis) { yk.position = p + Vector3.up * 7f; s.scale = new Vector3(17f, 17f, 1f); e.rateOverTime = 2600f; }
                        else { yk.position = new Vector3(w.x - w.nx * 2.6f, w.y + 5.5f, w.z - w.nz * 2.6f); s.scale = new Vector3(Mathf.Abs(w.nx) > 0.5f ? 3.5f : 7f, Mathf.Abs(w.nx) > 0.5f ? 7f : 3.5f, 1f); e.rateOverTime = 650f; }
                    }
                }
                if (ay != null)
                {
                    // Ay isigi yalniz bahcede hesaplanir; evin icinde her pencerenin kendi isigi var
                    ay.enabled = dis || caktiriyor || Oyun.I.durum == Durum.Menu;
                }
            }
            if (!firtina) return;
            sira -= Time.deltaTime;
            if (sira <= 0f) { sira = Random.Range(17f, 46f); Cak(Random.Range(0.45f, 1f), Random.Range(0.5f, 3.2f)); }
        }

        // Simsek: guc 0-1, gecikme = gok gurultusunun gelme suresi
        public void Cak(float guc = 1f, float gecikme = 0.6f)
        {
            sira = Mathf.Max(sira, 11f);
            StartCoroutine(Simsek(guc, gecikme));
        }

        IEnumerator Simsek(float guc, float gecikme)
        {
            caktiriyor = true;
            var o = Oyuncu.I; bool dis = o == null || o.oda == "Bahce" || Oyun.I.durum == Durum.Menu;
            if (ay != null && dis) ay.transform.rotation = Quaternion.Euler(Random.Range(30f, 46f), Random.Range(-38f, 38f), 0f);     // simsek evin onunu aydinlatir
            float[] vurus = guc > 0.7f ? new[] { 1f, 0.25f, 0.8f, 0.1f, 0.5f } : new[] { 0.8f, 0.2f, 0.5f };
            foreach (var v in vurus)
            {
                for (float t = 0f; t < 0.075f; t += Time.deltaTime)
                {
                    float g = v * guc * Random.Range(0.75f, 1f);
                    if (ay != null && dis) { ay.enabled = true; ay.intensity = ayGuc + g * 90f; }
                    if (IsikYoneticisi.I != null) IsikYoneticisi.I.Simsek(g * 15f);
                    if (dis && Efekt.I != null) Efekt.I.Parla(g * 0.7f);
                    yield return null;
                }
            }
            for (float t = 1f; t > 0f; t -= Time.deltaTime * 4.5f)
            {
                if (ay != null && dis) ay.intensity = ayGuc + 0.35f * guc * t * t * 90f;
                if (IsikYoneticisi.I != null) IsikYoneticisi.I.Simsek(0.35f * guc * t * t * 15f);
                yield return null;
            }
            if (ay != null) { ay.intensity = ayGuc; ay.transform.rotation = ayYon; }
            if (IsikYoneticisi.I != null) IsikYoneticisi.I.Simsek(0f);
            caktiriyor = false;
            yield return new WaitForSeconds(gecikme);
            bool bod = o != null && o.transform.position.y < -0.9f && o.oda != "Bahce";
            Ses.Duz(gecikme < 1.4f ? Ses.Sec("Gok", 6) : Ses.Sec("Gok_Uzak", 2), (gecikme < 1.4f ? 0.95f : 0.7f) * guc * (bod ? 0.4f : dis ? 1f : 0.75f));
            if (gecikme < 0.8f && o != null) o.Sars(0.14f * guc);
        }
    }
}
