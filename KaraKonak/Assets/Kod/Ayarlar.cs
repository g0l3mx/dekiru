using UnityEngine;
using UnityEngine.Rendering;

namespace KaraKonak
{
    // Oyuncunun ayarlari + goruntu kalitesi. PlayerPrefs ile bilgisayarda saklanir.
    public class Ayarlar : MonoBehaviour
    {
        public static Ayarlar I;

        public float hassasiyet = 1f, parlaklik = 0f, ses = 0.9f;
        public int kalite = 1;                    // 0 yuksek, 1 orta, 2 dusuk (Project Settings > Quality sirasi)
        public bool altyazi = true, tersY = false, tamEkran = true;
        public static readonly string[] KaliteAdi = { "Yüksek", "Orta", "Düşük" };

        // Isigin duvardan sekmesi (ekran uzayi GI) yalniz yuksek kalitede acik
        public bool EkranGI => kalite == 0;

        static float yuzde = 100f;                // dinamik cozunurluk
        float olcSure, olcTop; int olcSayi;
        readonly FrameTiming[] kare = new FrameTiming[1];

        void Awake()
        {
            I = this;
            hassasiyet = PlayerPrefs.GetFloat("kk_hassasiyet", 1f);
            parlaklik = PlayerPrefs.GetFloat("kk_parlaklik", 0f);
            ses = PlayerPrefs.GetFloat("kk_ses", 0.9f);
            altyazi = PlayerPrefs.GetInt("kk_altyazi", 1) == 1;
            tersY = PlayerPrefs.GetInt("kk_tersy", 0) == 1;
            tamEkran = PlayerPrefs.GetInt("kk_tamekran", 1) == 1;
            kalite = PlayerPrefs.GetInt("kk_kalite", -1);
            if (kalite < 0) kalite = OtoKalite();
            // Kare hizi dusunce cozunurlugu gecici olarak azaltir, boylece oyun takilmaz
            DynamicResolutionHandler.SetDynamicResScaler(() => yuzde, DynamicResScalePolicyType.ReturnsPercentage);
            Uygula();
        }

        static int OtoKalite()
        {
            int mb = SystemInfo.graphicsMemorySize; string ad = (SystemInfo.graphicsDeviceName ?? "").ToLowerInvariant();
            if (ad.Contains("apple")) return ad.Contains("max") || ad.Contains("ultra") ? 0 : ad.Contains("pro") || !(ad.EndsWith("m1") || ad.EndsWith("m2")) ? 1 : 2;
            if (ad.Contains("intel") && !ad.Contains("arc")) return 2;
            bool yeni = ad.Contains("rtx") || ad.Contains("rx 6") || ad.Contains("rx 7") || ad.Contains("rx 9");
            return yeni && mb >= 7500 ? 0 : mb >= 3800 ? 1 : 2;
        }

        public void Uygula()
        {
            kalite = Mathf.Clamp(kalite, 0, Mathf.Max(0, QualitySettings.names.Length - 1));
            if (QualitySettings.GetQualityLevel() != kalite) QualitySettings.SetQualityLevel(kalite, true);
            QualitySettings.vSyncCount = 1;
            AudioListener.volume = ses;
            yuzde = 100f;
            if (!Application.isEditor)
            {
                var c = Screen.currentResolution;
                if (tamEkran && Screen.fullScreenMode == FullScreenMode.Windowed) Screen.SetResolution(c.width, c.height, FullScreenMode.FullScreenWindow);
                else if (!tamEkran && Screen.fullScreenMode != FullScreenMode.Windowed) Screen.SetResolution(Mathf.RoundToInt(c.width * 0.75f), Mathf.RoundToInt(c.height * 0.75f), FullScreenMode.Windowed);
            }
            if (Efekt.I != null) Efekt.I.KaliteUygula();
            if (IsikYoneticisi.I != null) IsikYoneticisi.I.enCok = kalite == 0 ? 18 : kalite == 1 ? 14 : 10;
        }

        public void Kaydet()
        {
            PlayerPrefs.SetFloat("kk_hassasiyet", hassasiyet); PlayerPrefs.SetFloat("kk_parlaklik", parlaklik); PlayerPrefs.SetFloat("kk_ses", ses);
            PlayerPrefs.SetInt("kk_altyazi", altyazi ? 1 : 0); PlayerPrefs.SetInt("kk_tersy", tersY ? 1 : 0); PlayerPrefs.SetInt("kk_tamekran", tamEkran ? 1 : 0); PlayerPrefs.SetInt("kk_kalite", kalite);
            PlayerPrefs.Save();
        }

        void Update()
        {
            FrameTimingManager.CaptureFrameTimings();
            float ms = Time.unscaledDeltaTime * 1000f;
            if (FrameTimingManager.GetLatestTimings(1, kare) > 0 && kare[0].gpuFrameTime > 0.5) ms = (float)kare[0].gpuFrameTime;
            olcTop += Mathf.Min(ms, 80f); olcSayi++; olcSure += Time.unscaledDeltaTime;
            if (olcSure < 0.35f) return;
            float ort = olcTop / Mathf.Max(1, olcSayi), hedef = kalite == 2 ? 18.5f : 16.8f;
            olcSure = olcTop = 0f; olcSayi = 0;
            if (ort > hedef * 1.05f) yuzde -= Mathf.Clamp((ort / hedef - 1f) * 22f, 1f, 8f);
            else if (ort < hedef * 0.88f) yuzde += 1.5f;
            yuzde = Mathf.Clamp(yuzde, 50f, 100f);
        }
    }
}
