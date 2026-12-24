using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

namespace KaraKonak
{
    // Goruntu efektleri: korktukca kararan kenarlar, kumlanma, simsek parlamasi, not okurken bulaniklik
    public class Efekt : MonoBehaviour
    {
        public static Efekt I;
        ColorAdjustments renk; Vignette kenar; FilmGrain kum; ChromaticAberration sapma; LensDistortion bukulme; DepthOfField alan; GlobalIllumination gi; Fog sis;
        float darbe, parlama, bulanik; bool bulanikIstek;

        void Awake()
        {
            I = this;
            var ev = EvVerisi.I; if (ev == null || ev.hacim == null) return;
            var p = ev.hacim.profile;                 // kopya: proje dosyasi degismez
            if (p == null) return;
            renk = Al<ColorAdjustments>(p); kenar = Al<Vignette>(p); kum = Al<FilmGrain>(p); sapma = Al<ChromaticAberration>(p); bukulme = Al<LensDistortion>(p); alan = Al<DepthOfField>(p); gi = Al<GlobalIllumination>(p); p.TryGet(out sis);
            alan.focusMode.Override(DepthOfFieldMode.Off);
            alan.nearFocusStart.Override(0f); alan.nearFocusEnd.Override(0f); alan.farFocusStart.Override(0f); alan.farFocusEnd.Override(3f);
        }

        static T Al<T>(VolumeProfile p) where T : VolumeComponent
        {
            if (!p.TryGet(out T c)) c = p.Add<T>(false);
            c.active = true;
            return c;
        }

        public void KaliteUygula()
        {
            int k = Ayarlar.I != null ? Ayarlar.I.kalite : 1;
            if (gi != null) gi.enable.Override(k == 0);
            if (sis != null) sis.enableVolumetricFog.Override(k < 2);
        }

        public void Darbe(float g) { darbe = Mathf.Max(darbe, g); }       // ani korku: renk kaymasi
        public void Parla(float g) { parlama = Mathf.Max(parlama, g); }   // simsek
        public void Bulanik(bool a) { bulanikIstek = a; }

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            var o = Oyuncu.I; float k = o != null ? o.korku : 0f;
            darbe = Mathf.MoveTowards(darbe, 0f, dt * 0.9f); parlama = Mathf.MoveTowards(parlama, 0f, dt * 5f);
            bulanik = Mathf.MoveTowards(bulanik, bulanikIstek ? 1f : 0f, dt * 4f);
            if (renk == null) return;
            renk.postExposure.Override((Ayarlar.I != null ? Ayarlar.I.parlaklik * 1.6f : 0f) + parlama);
            renk.saturation.Override(Mathf.Lerp(-10f, -34f, k));
            kenar.intensity.Override(Mathf.Clamp01(0.27f + 0.15f * k + darbe * 0.15f)); kenar.smoothness.Override(0.42f);
            kum.intensity.Override(Mathf.Clamp01(0.24f + 0.38f * k + darbe * 0.3f)); kum.response.Override(0.72f);
            sapma.intensity.Override(Mathf.Clamp01(0.05f + 0.20f * k + darbe * 0.9f));
            bukulme.intensity.Override(-0.05f * k - 0.30f * darbe * darbe);
            bool b = bulanik > 0.02f;
            var mod = b ? DepthOfFieldMode.Manual : DepthOfFieldMode.Off;
            if (alan.focusMode.value != mod) alan.focusMode.Override(mod);
            if (b) alan.farFocusEnd.Override(Mathf.Lerp(12f, 0.6f, bulanik));
        }
    }
}
