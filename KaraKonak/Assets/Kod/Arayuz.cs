using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

namespace KaraKonak
{
    // Butun ekran yazilari ve menuler. Hepsi kodla kuruluyor; sahnede elle ayarlanacak bir sey yok.
    public class Arayuz : MonoBehaviour
    {
        public static Arayuz I;

        static readonly Color Kemik = new Color(0.86f, 0.82f, 0.74f), Soluk = new Color(0.62f, 0.58f, 0.52f), Kan = new Color(0.62f, 0.10f, 0.08f), Murekkep = new Color(0.13f, 0.10f, 0.09f);
        Font fBaslik, fMetin, fEgik;
        RectTransform kok;

        // ekran parcalari
        CanvasGroup hud, gorevG, mesajG, altyaziG, notG, kasaG, secimG, cantaG, menuG, duraklatG, dolapG, pilG, dayanmaG;
        RawImage karartma, korku, isaret; Image halkaDolu; Text ipucuYazi, ipucuTus; RectTransform ipucuKok;
        Text gorevBaslik, gorevYazi, mesajYazi, altyaziYazi, ortaYazi, ortaAlt, civiYazi;
        Image[] pilKutu; RectTransform dayanmaDolu;
        float kararHedef, kararHiz = 1f, gorevSure, mesajSure, altyaziSure, pilSure, ipucuAlfa;
        string sonIpucu;

        void Awake()
        {
            I = this;
            fBaslik = Yukle("Baslik"); fMetin = Yukle("Metin"); fEgik = Yukle("MetinEgik");
            Kur();
        }

        static Font Yukle(string ad)
        {
            var f = Resources.Load<Font>("Yazi/" + ad);
            return f != null ? f : Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
        }

        // ================================================================== kurulum yardimcilari
        static readonly Vector2 Orta = new Vector2(0.5f, 0.5f), Ust = new Vector2(0.5f, 1f), Alt = new Vector2(0.5f, 0f), SolUst = new Vector2(0f, 1f), SagAlt = new Vector2(1f, 0f), Sol = new Vector2(0f, 0.5f);

        static RectTransform Kutu(Transform e, string ad, Vector2 capa, Vector2 konum, Vector2 boyut, Vector2? eksen = null)
        {
            var g = new GameObject(ad, typeof(RectTransform)); var r = (RectTransform)g.transform; r.SetParent(e, false);
            r.anchorMin = r.anchorMax = capa; r.pivot = eksen ?? capa; r.anchoredPosition = konum; r.sizeDelta = boyut;
            return r;
        }

        static RectTransform Tam(Transform e, string ad)
        {
            var r = Kutu(e, ad, Orta, Vector2.zero, Vector2.zero); r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one; r.offsetMin = r.offsetMax = Vector2.zero;
            return r;
        }

        static CanvasGroup Grup(RectTransform r, float alfa = 0f, bool tikla = false) { var g = r.gameObject.AddComponent<CanvasGroup>(); g.alpha = alfa; g.interactable = g.blocksRaycasts = tikla; return g; }

        static Text Yaz(Transform e, string ad, Font f, int boy, Color c, TextAnchor hiza, Vector2 capa, Vector2 konum, Vector2 boyut, string yazi = "", Vector2? eksen = null, bool golge = true)
        {
            var r = Kutu(e, ad, capa, konum, boyut, eksen); var t = r.gameObject.AddComponent<Text>();
            t.font = f; t.fontSize = boy; t.color = c; t.alignment = hiza; t.text = yazi; t.raycastTarget = false; t.supportRichText = true;
            t.horizontalOverflow = HorizontalWrapMode.Wrap; t.verticalOverflow = VerticalWrapMode.Overflow;
            if (golge) { var s = r.gameObject.AddComponent<Shadow>(); s.effectColor = new Color(0, 0, 0, 0.85f); s.effectDistance = new Vector2(1.6f, -1.6f); }
            return t;
        }

        static RawImage Resim(Transform e, string ad, string doku, Color c, Vector2 capa, Vector2 konum, Vector2 boyut, Vector2? eksen = null)
        {
            var r = Kutu(e, ad, capa, konum, boyut, eksen); return ResimEkle(r, doku, c);
        }

        static RawImage ResimEkle(RectTransform r, string doku, Color c)
        {
            var i = r.gameObject.AddComponent<RawImage>(); i.raycastTarget = false; i.color = c;
            i.texture = string.IsNullOrEmpty(doku) ? Texture2D.whiteTexture : Resources.Load<Texture2D>("Arayuz/" + doku);
            return i;
        }

        static Image Duz(Transform e, string ad, Color c, Vector2 capa, Vector2 konum, Vector2 boyut, Vector2? eksen = null)
        {
            var r = Kutu(e, ad, capa, konum, boyut, eksen); var i = r.gameObject.AddComponent<Image>(); i.color = c; i.raycastTarget = false;
            return i;
        }

        Dugme Buton(Transform e, string yazi, int boy, Vector2 capa, Vector2 konum, Vector2 boyut, Action is_, TextAnchor hiza = TextAnchor.MiddleLeft, Font f = null)
        {
            var r = Kutu(e, "Dugme_" + yazi, capa, konum, boyut); var b = r.gameObject.AddComponent<Dugme>();
            var arka = ResimEkle(Tam(r, "Arka"), "Serit", new Color(Kan.r, Kan.g, Kan.b, 0f)); arka.raycastTarget = true;
            var t = Yaz(r, "Yazi", f ?? fBaslik, boy, Kemik, hiza, Orta, Vector2.zero, Vector2.zero, yazi);
            t.rectTransform.anchorMin = Vector2.zero; t.rectTransform.anchorMax = Vector2.one; t.rectTransform.offsetMin = new Vector2(hiza == TextAnchor.MiddleLeft ? 14 : 0, 0); t.rectTransform.offsetMax = Vector2.zero;
            b.Kur(t, arka, is_);
            return b;
        }

        void Kur()
        {
            var g = new GameObject("Arayuz", typeof(RectTransform)); g.transform.SetParent(transform, false);
            var c = g.AddComponent<Canvas>(); c.renderMode = RenderMode.ScreenSpaceOverlay; c.sortingOrder = 10;
            var s = g.AddComponent<CanvasScaler>(); s.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; s.referenceResolution = new Vector2(1920, 1080); s.matchWidthOrHeight = 0.5f;
            g.AddComponent<GraphicRaycaster>(); kok = (RectTransform)g.transform;
            if (EventSystem.current == null && FindFirstObjectByType<EventSystem>() == null)
            {
                var e = new GameObject("OlaySistemi"); e.transform.SetParent(transform, false); e.AddComponent<EventSystem>();
                var m = e.AddComponent<InputSystemUIInputModule>(); m.AssignDefaultActions();
            }

            korku = ResimEkle(Tam(kok, "Korku"), "Vinyet", new Color(0.10f, 0.0f, 0.0f, 0f));
            dolapG = Grup(Tam(kok, "Dolap")); ResimEkle((RectTransform)dolapG.transform, "Dolap_Araligi", Color.white);
            HudKur(); NotKur(); KasaKur(); SecimKur();
            karartma = ResimEkle(Tam(kok, "Karartma"), null, new Color(0, 0, 0, 1));
            ortaYazi = Yaz(kok, "OrtaYazi", fBaslik, 46, Kemik, TextAnchor.MiddleCenter, Orta, new Vector2(0, 10), new Vector2(1300, 700)); ortaYazi.lineSpacing = 1.15f; Alfa(ortaYazi, 0);
            ortaAlt = Yaz(kok, "OrtaAlt", fEgik, 26, Soluk, TextAnchor.MiddleCenter, Alt, new Vector2(0, 70), new Vector2(1200, 40)); Alfa(ortaAlt, 0);
            CantaKur(); MenuKur(); DuraklatKur();
        }

        static void Alfa(Graphic g, float a) { var c = g.color; c.a = a; g.color = c; }

        // ================================================================== oyun ici gostergeler
        void HudKur()
        {
            hud = Grup(Tam(kok, "Hud")); var h = hud.transform;
            isaret = Resim(h, "Isaret", "Nokta", new Color(1, 1, 1, 0.35f), Orta, Vector2.zero, new Vector2(9, 9));
            var hd = Kutu(h, "Halka", Orta, Vector2.zero, new Vector2(46, 46)); halkaDolu = hd.gameObject.AddComponent<Image>();
            var ht = Resources.Load<Texture2D>("Arayuz/Halka"); if (ht != null) halkaDolu.sprite = Sprite.Create(ht, new Rect(0, 0, ht.width, ht.height), Orta);
            halkaDolu.type = Image.Type.Filled; halkaDolu.fillMethod = Image.FillMethod.Radial360; halkaDolu.fillOrigin = 2; halkaDolu.color = Kemik; halkaDolu.raycastTarget = false; halkaDolu.fillAmount = 0;

            ipucuKok = Kutu(h, "Ipucu", Orta, new Vector2(0, -62), new Vector2(600, 40));
            var tk = Duz(ipucuKok, "Tus", new Color(0.86f, 0.82f, 0.74f, 0.92f), Sol, Vector2.zero, new Vector2(34, 34), Sol);
            ipucuTus = Yaz(tk.transform, "E", fMetin, 23, new Color(0.08f, 0.07f, 0.06f), TextAnchor.MiddleCenter, Orta, new Vector2(0, 1), new Vector2(34, 34), "E", null, false); ipucuTus.fontStyle = FontStyle.Bold;
            ipucuYazi = Yaz(ipucuKok, "Yazi", fMetin, 28, Kemik, TextAnchor.MiddleLeft, Sol, new Vector2(46, 1), new Vector2(700, 40), "", Sol);

            var gk = Kutu(h, "Gorev", SolUst, new Vector2(46, -46), new Vector2(760, 200)); gorevG = Grup(gk);
            Resim(gk, "Serit", "Serit", new Color(0, 0, 0, 0.62f), SolUst, new Vector2(-46, 26), new Vector2(820, 170));
            gorevBaslik = Yaz(gk, "Baslik", fBaslik, 27, new Color(0.78f, 0.26f, 0.20f), TextAnchor.UpperLeft, SolUst, Vector2.zero, new Vector2(700, 34), "Görev");
            gorevYazi = Yaz(gk, "Yazi", fMetin, 27, Kemik, TextAnchor.UpperLeft, SolUst, new Vector2(0, -36), new Vector2(720, 150)); gorevYazi.lineSpacing = 0.92f;

            mesajG = Grup(Kutu(h, "Mesaj", Alt, new Vector2(0, 250), new Vector2(1200, 50)));
            Resim(mesajG.transform, "Serit", "Serit", new Color(0, 0, 0, 0.6f), Orta, Vector2.zero, new Vector2(1100, 74));
            mesajYazi = Yaz(mesajG.transform, "Yazi", fMetin, 28, Kemik, TextAnchor.MiddleCenter, Orta, Vector2.zero, new Vector2(1150, 80));

            pilG = Grup(Kutu(h, "Pil", SagAlt, new Vector2(-52, 48), new Vector2(120, 40)));
            pilKutu = new Image[4];
            Duz(pilG.transform, "Cerceve", new Color(0.86f, 0.82f, 0.74f, 0.75f), SagAlt, new Vector2(-6, 0), new Vector2(74, 30)); Duz(pilG.transform, "Uc", new Color(0.86f, 0.82f, 0.74f, 0.75f), SagAlt, new Vector2(0, 9), new Vector2(5, 12));
            Duz(pilG.transform, "Ic", new Color(0.04f, 0.04f, 0.04f, 0.95f), SagAlt, new Vector2(-8, 2), new Vector2(70, 26));
            for (int i = 0; i < 4; i++) pilKutu[i] = Duz(pilG.transform, "P" + i, Kemik, SagAlt, new Vector2(-61 + i * 17, 5), new Vector2(14, 20));
            civiYazi = Yaz(pilG.transform, "Civi", fMetin, 23, Soluk, TextAnchor.LowerRight, SagAlt, new Vector2(-92, -2), new Vector2(420, 34));

            dayanmaG = Grup(Kutu(h, "Dayanma", Alt, new Vector2(0, 58), new Vector2(300, 4)));
            Duz(dayanmaG.transform, "Zemin", new Color(0, 0, 0, 0.5f), Orta, Vector2.zero, new Vector2(302, 6));
            dayanmaDolu = Duz(dayanmaG.transform, "Dolu", new Color(0.86f, 0.82f, 0.74f, 0.85f), Orta, Vector2.zero, new Vector2(300, 3)).rectTransform;

            altyaziG = Grup(Kutu(kok, "Altyazi", Alt, new Vector2(0, 128), new Vector2(1300, 110)));
            altyaziYazi = Yaz(altyaziG.transform, "Yazi", fEgik, 34, new Color(0.93f, 0.90f, 0.84f), TextAnchor.LowerCenter, Alt, Vector2.zero, new Vector2(1300, 110));
            var o = altyaziYazi.gameObject.AddComponent<Outline>(); o.effectColor = new Color(0, 0, 0, 0.75f); o.effectDistance = new Vector2(1.5f, 1.5f);
        }

        public void HudGoster(bool a) { hud.alpha = a ? 1f : 0f; }

        public void Ipucu(string yazi, float dolu, bool basili)
        {
            bool var = !string.IsNullOrEmpty(yazi) && Oyun.I.durum == Durum.Oynaniyor;
            ipucuAlfa = Mathf.MoveTowards(ipucuAlfa, var ? 1f : 0f, Time.unscaledDeltaTime * 9f);
            if (var && yazi != sonIpucu)
            {
                sonIpucu = yazi; ipucuYazi.text = yazi;
                float g = 46f + Mathf.Min(660f, ipucuYazi.preferredWidth); ipucuKok.sizeDelta = new Vector2(g, 40f);
            }
            foreach (var r in ipucuKok.GetComponentsInChildren<Graphic>()) { float en = r == ipucuYazi || r == ipucuTus ? 1f : 0.92f; Alfa(r, ipucuAlfa * en); }
            float b = Mathf.Lerp(9f, 15f, ipucuAlfa); isaret.rectTransform.sizeDelta = new Vector2(b, b); Alfa(isaret, Mathf.Lerp(0.30f, 0.85f, ipucuAlfa));
            halkaDolu.fillAmount = basili ? dolu : 0f;
        }

        public static void Mesaj(string s, float sure = 3.6f) { if (I == null) return; I.mesajYazi.text = s; I.mesajSure = sure; }

        // Konusma ve fisilti yazisi (ayarlardan kapatilabilir)
        public static void Altyazi(string s, float sure = 3f) { if (I == null || (Ayarlar.I != null && !Ayarlar.I.altyazi)) return; I.altyaziYazi.text = s; I.altyaziSure = sure; }

        string sonGorev;
        public void Gorev(string s, bool goster)
        {
            if (string.IsNullOrEmpty(s)) return;
            bool yeni = s != sonGorev; sonGorev = s; gorevYazi.text = s;
            if (yeni || goster) { gorevSure = 8.5f; if (yeni && Oyun.I.durum == Durum.Oynaniyor) Ses.Duz("Gorev", 0.45f); }
        }

        public void PilGoster() => pilSure = 4f;

        public void Saklandi(bool a, bool aralik) { dolapHedef = a && aralik ? 1f : 0f; if (a) Mesaj("E  ile çık", 2.6f); }
        float dolapHedef;

        public void Karart(float hedef, float sure) { kararHedef = hedef; if (sure <= 0.001f) { Alfa(karartma, hedef); kararHiz = 1f; } else kararHiz = 1f / sure; }

        void Update()
        {
            float d = Time.unscaledDeltaTime;
            Alfa(karartma, Mathf.MoveTowards(karartma.color.a, kararHedef, d * kararHiz));
            dolapG.alpha = Mathf.MoveTowards(dolapG.alpha, dolapHedef, d * 3f);
            var o = Oyuncu.I; var oy = Oyun.I;
            if (o == null || oy == null) return;
            bool oyna = oy.durum == Durum.Oynaniyor;

            if (oyna) { gorevSure -= d; mesajSure -= d; }
            altyaziSure -= Time.deltaTime;
            gorevG.alpha = Mathf.MoveTowards(gorevG.alpha, gorevSure > 0f && oyna ? 1f : 0f, d * 1.6f);
            mesajG.alpha = Mathf.MoveTowards(mesajG.alpha, mesajSure > 0f && oyna ? 1f : 0f, d * 3f);
            altyaziG.alpha = Mathf.MoveTowards(altyaziG.alpha, altyaziSure > 0f ? 1f : 0f, d * 4f);

            pilSure -= d; if (o.fenerAcik && o.pil < 0.22f) pilSure = Mathf.Max(pilSure, 0.5f);
            pilG.alpha = Mathf.MoveTowards(pilG.alpha, o.fenerVar && (pilSure > 0f) ? 1f : 0f, d * 2.4f);
            if (Girdi.Fener) pilSure = 4f;
            for (int i = 0; i < 4; i++) { bool v = o.pil > i * 0.25f + 0.02f; pilKutu[i].color = !v ? new Color(1, 1, 1, 0.05f) : o.pil < 0.22f ? new Color(0.8f, 0.2f, 0.14f) : Kemik; }
            civiYazi.text = (o.yedekPil > 0 ? "yedek pil ×" + o.yedekPil : "") + (o.civi > 0 ? (o.yedekPil > 0 ? "     " : "") + "çivi ×" + o.civi : "");

            dayanmaG.alpha = Mathf.MoveTowards(dayanmaG.alpha, o.dayanma < 0.97f && oyna ? 1f : 0f, d * 3f);
            dayanmaDolu.sizeDelta = new Vector2(300f * o.dayanma, 3f);
            float nab = 0.5f + 0.5f * Mathf.Sin(Time.unscaledTime * Mathf.Lerp(5f, 11f, o.korku));
            Alfa(korku, oy.durum == Durum.Menu ? 0f : Mathf.Clamp01(o.korku * 0.75f - 0.1f) * (0.65f + 0.35f * nab));

            if (oy.durum == Durum.Okuma) NotGuncelle();
            else if (oy.durum == Durum.Kasa) KasaGuncelle();
            else if (oy.durum == Durum.Secim) SecimGuncelle();
            Gecis(notG, oy.durum == Durum.Okuma, d); Gecis(kasaG, oy.durum == Durum.Kasa, d); Gecis(secimG, oy.durum == Durum.Secim, d); Gecis(cantaG, oy.durum == Durum.Canta, d);
        }

        static void Gecis(CanvasGroup g, bool a, float d) { g.alpha = Mathf.MoveTowards(g.alpha, a ? 1f : 0f, d * 6f); g.interactable = g.blocksRaycasts = a; }

        // ================================================================== siyah ekran yazilari
        public IEnumerator YaziDizisi(string[] satirlar, float sure, bool gecilir)
        {
            ortaAlt.text = "Boşluk: geç";
            foreach (var s in satirlar)
            {
                ortaYazi.text = s; ortaYazi.font = s.StartsWith("“") ? Yukle("ElYazisi") : fBaslik; ortaYazi.fontSize = s.StartsWith("“") ? 58 : 48;
                float bek = sure * Mathf.Clamp(0.65f + s.Length / 75f, 0.8f, 1.7f); bool gec = false;
                for (float t = 0f; t < bek && !gec; t += Time.unscaledDeltaTime)
                {
                    Alfa(ortaYazi, Mathf.Clamp01(Mathf.Min(t / 0.9f, (bek - t) / 0.7f)));
                    Alfa(ortaAlt, gecilir ? Mathf.MoveTowards(ortaAlt.color.a, 0.5f, Time.unscaledDeltaTime * 0.4f) : 0f);
                    if (gecilir && t > 0.25f && (Girdi.Gec || Girdi.Etkiles)) gec = true;
                    yield return null;
                }
                Alfa(ortaYazi, 0f);
                yield return new WaitForSecondsRealtime(gec ? 0.08f : 0.25f);
            }
            Alfa(ortaAlt, 0f);
        }

        public IEnumerator OlumYazisi(string ipucu)
        {
            ortaYazi.font = fBaslik; ortaYazi.fontSize = 60; ortaYazi.text = "Seni buldu."; ortaAlt.text = ipucu;
            for (float t = 0f; t < 4.6f; t += Time.unscaledDeltaTime)
            {
                Alfa(ortaYazi, Mathf.Clamp01(Mathf.Min(t / 0.8f, (4.6f - t) / 0.6f))); Alfa(ortaAlt, Mathf.Clamp01(Mathf.Min((t - 0.7f) / 0.8f, (4.6f - t) / 0.6f)));
                if (t > 1.4f && (Girdi.Gec || Girdi.Etkiles)) t = Mathf.Max(t, 4f);
                yield return null;
            }
            Alfa(ortaYazi, 0f); Alfa(ortaAlt, 0f);
        }

        public IEnumerator SonYazisi(string baslik, string[] satirlar)
        {
            HudGoster(false);
            yield return new WaitForSecondsRealtime(1.2f);
            yield return YaziDizisi(satirlar, 5.2f, true);
            ortaYazi.font = fBaslik; ortaYazi.fontSize = 104; ortaYazi.text = baslik;
            for (float t = 0f; t < 5f; t += Time.unscaledDeltaTime) { Alfa(ortaYazi, Mathf.Clamp01(Mathf.Min(t / 1.6f, (5f - t) / 1f))); yield return null; }
            ortaYazi.font = fMetin; ortaYazi.fontSize = 27; ortaYazi.lineSpacing = 1.3f; ortaYazi.text = Metinler.Emegi; ortaAlt.text = "Boşluk: ana menü"; Alfa(ortaYazi, 0f);
            for (float t = 0f; t < 40f; t += Time.unscaledDeltaTime)
            {
                Alfa(ortaYazi, Mathf.Clamp01(t / 1.4f)); Alfa(ortaAlt, Mathf.Clamp01(t - 1.5f) * 0.7f);
                if (t > 1.5f && (Girdi.Gec || Girdi.Etkiles || Girdi.Duraklat)) break;
                yield return null;
            }
            Alfa(ortaYazi, 0f); Alfa(ortaAlt, 0f);
        }

        // ================================================================== not okuma
        RawImage notKagit; Text notYazi, notAlt, notBaslik; NotV acikNot; int notSayfa; Action notKapaninca; float notAni;

        void NotKur()
        {
            var t = Tam(kok, "Not"); notG = Grup(t); ResimEkle(t, null, new Color(0, 0, 0, 0.55f));
            notKagit = Resim(t, "Kagit", "Kagit_Mektup", Color.white, Orta, new Vector2(0, 26), new Vector2(690, 946));
            notYazi = Yaz(notKagit.transform, "Yazi", fMetin, 32, Murekkep, TextAnchor.UpperLeft, SolUst, Vector2.zero, new Vector2(500, 800), "", null, false);
            notBaslik = Yaz(t, "Baslik", fEgik, 26, Soluk, TextAnchor.MiddleCenter, Alt, new Vector2(0, 62), new Vector2(1200, 34));
            notAlt = Yaz(t, "Alt", fMetin, 24, Kemik, TextAnchor.MiddleCenter, Alt, new Vector2(0, 26), new Vector2(1200, 34));
        }

        public void NotAc(string id, Action kapaninca = null)
        {
            if (!Metinler.Notlar.TryGetValue(id, out acikNot)) { kapaninca?.Invoke(); return; }
            notKapaninca = kapaninca; notSayfa = 0; notAni = Time.unscaledTime; Oyun.I.durum = Durum.Okuma; Ses.Duz("Kagit_1", 0.8f);
            if (Efekt.I != null) Efekt.I.Bulanik(true);
            NotCiz();
        }

        void NotCiz()
        {
            var n = acikNot; const float o = 0.802f;       // doku pikselinden ekran birimine
            var d = Resources.Load<Texture2D>("Arayuz/" + n.kagit); if (d != null) { notKagit.texture = d; }
            float w = (d != null ? KagitBoy(n.kagit).x : 860f) * o, h = (d != null ? KagitBoy(n.kagit).y : 1180f) * o;
            notKagit.rectTransform.sizeDelta = new Vector2(w, h);
            var f = Yukle(n.yazi); int boy = Mathf.RoundToInt(n.boyut * o); notYazi.font = f; notYazi.fontSize = boy;
            notYazi.color = n.yazi == "ElYazisi" ? new Color(0.10f, 0.10f, 0.20f) : n.yazi == "Cocuk" ? new Color(0.22f, 0.10f, 0.10f) : Murekkep;
            string s = Oyun.I.yonetmen.deg.Doldur(n.sayfalar[Mathf.Clamp(notSayfa, 0, n.sayfalar.Length - 1)]);
            if (n.kagit == "Kagit_Gazete" && s.IndexOf('\n') > 0 && s.IndexOf('\n') < 45) { int i = s.IndexOf('\n'); s = "<size=" + Mathf.RoundToInt(boy * 1.5f) + ">" + s.Substring(0, i) + "</size>" + s.Substring(i); }
            // Cizgili kagitlarda yazi satirlara otursun
            float cizgi = n.kagit == "Kagit_El" ? 46f * o : n.kagit == "Kagit_Gunluk" ? 44f * o : 0f, ust = 105f * o, dogal = f.lineHeight * (boy / (float)Mathf.Max(1, f.fontSize));
            if (cizgi > 0f && dogal > 1f) { notYazi.lineSpacing = cizgi / dogal; float ilk = f.ascent * (boy / (float)Mathf.Max(1, f.fontSize)); ust = 130f * o - ilk * 0.98f; while (ust < 40f) ust += cizgi; }
            else notYazi.lineSpacing = n.yazi == "Daktilo" ? 1.12f : 1.0f;
            notYazi.rectTransform.anchoredPosition = new Vector2(98f * o, -ust); notYazi.rectTransform.sizeDelta = new Vector2(w - 180f * o, h - ust - 60f * o);
            notYazi.text = s; notBaslik.text = n.baslik;
            notAlt.text = n.sayfalar.Length > 1 ? $"{notSayfa + 1} / {n.sayfalar.Length}          E  {(notSayfa + 1 < n.sayfalar.Length ? "sayfayı çevir" : "kapat")}" : "E  kapat";
        }

        static Vector2 KagitBoy(string k) => k == "Kagit_El" ? new Vector2(820, 1100) : k == "Kagit_Daktilo" ? new Vector2(840, 1160) : k == "Kagit_Gazete" ? new Vector2(900, 1160) : k == "Kagit_Gunluk" ? new Vector2(880, 1160) : new Vector2(860, 1180);

        void NotGuncelle()
        {
            if (acikNot == null || Time.unscaledTime - notAni < 0.25f) return;
            if (Girdi.Yatay < 0 && notSayfa > 0) { notSayfa--; Ses.Duz("Kagit_2", 0.7f); NotCiz(); return; }
            bool ileri = Girdi.Etkiles || Girdi.Gec || Girdi.Yatay > 0;
            if (ileri && notSayfa + 1 < acikNot.sayfalar.Length) { notSayfa++; notAni = Time.unscaledTime; Ses.Duz("Kagit_2", 0.8f); NotCiz(); return; }
            if ((ileri && Girdi.Yatay == 0) || Girdi.Vazgec || Girdi.Duraklat) NotKapat();
        }

        void NotKapat()
        {
            acikNot = null; Oyun.I.durum = Durum.Oynaniyor; Oyun.I.Imlec(false); Ses.Duz("Kagit_2", 0.6f); if (Efekt.I != null) Efekt.I.Bulanik(false);
            var k = notKapaninca; notKapaninca = null; k?.Invoke();
        }

        // ================================================================== kasa
        readonly int[] sifre = new int[4]; readonly Text[] rakamlar = new Text[4]; Image[] rakamArka = new Image[4]; int rakamSec; Text kasaMesaj; Func<string, bool> kasaDene; float kasaSalla;

        void KasaKur()
        {
            var t = Tam(kok, "Kasa"); kasaG = Grup(t); ResimEkle(t, null, new Color(0, 0, 0, 0.62f));
            Yaz(t, "Baslik", fBaslik, 52, Kemik, TextAnchor.MiddleCenter, Orta, new Vector2(0, 230), new Vector2(900, 70), "Dört haneli şifre");
            for (int i = 0; i < 4; i++)
            {
                int n = i; float x = (i - 1.5f) * 168f;
                rakamArka[i] = Duz(t, "R" + i, new Color(0.10f, 0.095f, 0.09f, 0.98f), Orta, new Vector2(x, 20), new Vector2(140, 190));
                Duz(rakamArka[i].transform, "Ust", new Color(1f, 0.85f, 0.6f, 0.16f), Ust, Vector2.zero, new Vector2(140, 3)); Duz(rakamArka[i].transform, "Alt", new Color(0, 0, 0, 0.7f), Alt, Vector2.zero, new Vector2(140, 5));
                rakamlar[i] = Yaz(rakamArka[i].transform, "Yazi", fBaslik, 132, Kemik, TextAnchor.MiddleCenter, Orta, new Vector2(0, 4), new Vector2(140, 190), "0");
                Buton(t, "+", 46, Orta, new Vector2(x, 146), new Vector2(90, 48), () => { rakamSec = n; Cevir(1); }, TextAnchor.MiddleCenter, fMetin); Buton(t, "−", 46, Orta, new Vector2(x, -106), new Vector2(90, 48), () => { rakamSec = n; Cevir(-1); }, TextAnchor.MiddleCenter, fMetin);
            }
            Buton(t, "Dene", 40, Orta, new Vector2(-120, -200), new Vector2(200, 62), KasaDene, TextAnchor.MiddleCenter); Buton(t, "Vazgeç", 40, Orta, new Vector2(120, -200), new Vector2(200, 62), KasaKapat, TextAnchor.MiddleCenter);
            kasaMesaj = Yaz(t, "Mesaj", fEgik, 27, Soluk, TextAnchor.MiddleCenter, Orta, new Vector2(0, -276), new Vector2(1100, 40));
        }

        public void KasaAc(Func<string, bool> dene)
        {
            kasaDene = dene; rakamSec = 0; notAni = Time.unscaledTime; Oyun.I.durum = Durum.Kasa; Oyun.I.Imlec(true); kasaMesaj.text = "Rakamları yaz ya da ok tuşlarıyla çevir.  E: dene   Q: vazgeç";
        }

        void Cevir(int y) { sifre[rakamSec] = (sifre[rakamSec] + y + 10) % 10; Ses.Duz("Kasa_Cevir", 0.7f); }

        void KasaGuncelle()
        {
            kasaSalla = Mathf.MoveTowards(kasaSalla, 0f, Time.unscaledDeltaTime * 2f);
            for (int i = 0; i < 4; i++)
            {
                rakamlar[i].text = sifre[i].ToString(); rakamlar[i].color = i == rakamSec ? new Color(0.98f, 0.84f, 0.60f) : Soluk;
                rakamArka[i].rectTransform.anchoredPosition = new Vector2((i - 1.5f) * 168f + Mathf.Sin(Time.unscaledTime * 60f) * kasaSalla * 9f, 20f);
            }
            if (Time.unscaledTime - notAni < 0.2f) return;
            int r = Girdi.Rakam(); if (r >= 0) { sifre[rakamSec] = r; Ses.Duz("Kasa_Cevir", 0.7f); rakamSec = Mathf.Min(3, rakamSec + 1); }
            if (Girdi.Yatay != 0) { rakamSec = (rakamSec + Girdi.Yatay + 4) % 4; Ses.Duz("Arayuz_Gec", 0.4f); }
            if (Girdi.Dikey != 0) Cevir(Girdi.Dikey);
            if (Girdi.Vazgec || Girdi.Duraklat) KasaKapat();
            else if (Girdi.Gec || EKlavye) KasaDene();
        }

        // Kasada sol tik dugmelere ait; bu yuzden yalniz klavyedeki E sayilir
        static bool EKlavye => UnityEngine.InputSystem.Keyboard.current != null && UnityEngine.InputSystem.Keyboard.current.eKey.wasPressedThisFrame;

        void KasaDene()
        {
            if (Oyun.I.durum != Durum.Kasa) return;
            string s = $"{sifre[0]}{sifre[1]}{sifre[2]}{sifre[3]}";
            if (kasaDene != null && kasaDene(s)) { KasaKapat(); return; }
            Ses.Duz("Kasa_Hata", 0.9f); kasaSalla = 1f; rakamSec = 0; kasaMesaj.text = "Açılmadı.";
        }

        void KasaKapat() { if (Oyun.I.durum != Durum.Kasa) return; Oyun.I.durum = Durum.Oynaniyor; Oyun.I.Imlec(false); }

        // ================================================================== son secim
        Action secimE, secimQ; Text secimA, secimB;

        void SecimKur()
        {
            var t = Tam(kok, "Secim"); secimG = Grup(t); ResimEkle(t, "Vinyet", new Color(0, 0, 0, 0.9f));
            secimA = Kart(t, new Vector2(-330, -300), () => SecimYap(true)); secimB = Kart(t, new Vector2(330, -300), () => SecimYap(false));
        }

        Text Kart(Transform e, Vector2 p, Action a)
        {
            Resim(e, "Serit", "Serit", new Color(0, 0, 0, 0.8f), Orta, p, new Vector2(660, 190));
            var b = Buton(e, "Kart", 42, Orta, p, new Vector2(600, 150), a, TextAnchor.MiddleCenter); b.yazi.lineSpacing = 1.05f;
            return b.yazi;
        }

        public void SecimAc(string a, string b, Action ae, Action bq)
        {
            secimA.text = a; secimB.text = b; secimE = ae; secimQ = bq; notAni = Time.unscaledTime; Oyun.I.durum = Durum.Secim; Oyun.I.Imlec(true);
        }

        void SecimGuncelle()
        {
            if (Time.unscaledTime - notAni < 0.6f) return;
            if (EKlavye) SecimYap(true); else if (Girdi.Vazgec) SecimYap(false);
        }

        void SecimYap(bool ilk)
        {
            if (Oyun.I.durum != Durum.Secim) return;
            Oyun.I.durum = Durum.Sahne; Oyun.I.Imlec(false); var a = ilk ? secimE : secimQ; secimE = secimQ = null; a?.Invoke();
        }

        // ================================================================== canta (Tab)
        Text cantaEsya, cantaGorev; RectTransform cantaNotlar;

        void CantaKur()
        {
            var t = Tam(kok, "Canta"); cantaG = Grup(t); ResimEkle(t, null, new Color(0.015f, 0.012f, 0.012f, 0.86f));
            Yaz(t, "B1", fBaslik, 54, Kemik, TextAnchor.UpperLeft, SolUst, new Vector2(170, -130), new Vector2(500, 70), "Çanta"); cantaEsya = Yaz(t, "Esya", fMetin, 29, Kemik, TextAnchor.UpperLeft, SolUst, new Vector2(170, -220), new Vector2(640, 640)); cantaEsya.lineSpacing = 1.12f;
            Yaz(t, "B2", fBaslik, 54, Kemik, TextAnchor.UpperLeft, SolUst, new Vector2(900, -130), new Vector2(500, 70), "Görev"); cantaGorev = Yaz(t, "Gorev", fMetin, 29, Kemik, TextAnchor.UpperLeft, SolUst, new Vector2(900, -220), new Vector2(820, 260)); cantaGorev.lineSpacing = 1.05f;
            Yaz(t, "B3", fBaslik, 40, Soluk, TextAnchor.UpperLeft, SolUst, new Vector2(900, -500), new Vector2(500, 60), "Okunan kâğıtlar"); cantaNotlar = Kutu(t, "Notlar", SolUst, new Vector2(886, -560), new Vector2(860, 420));
            Yaz(t, "Alt", fEgik, 25, Soluk, TextAnchor.MiddleCenter, Alt, new Vector2(0, 44), new Vector2(900, 40), "Tab  kapat");
        }

        public void CantaAc(bool a)
        {
            Oyun.I.Imlec(a); Ses.Duz("Arayuz_Gec", 0.5f); if (Efekt.I != null) Efekt.I.Bulanik(a);
            if (!a) return;
            var o = Oyuncu.I; var s = new System.Text.StringBuilder();
            if (o.fenerVar) s.Append("El feneri  <color=#9a9184>— pil %").Append(Mathf.RoundToInt(o.pil * 100)).Append("</color>\n");
            if (o.yedekPil > 0) s.Append("Yedek pil ×").Append(o.yedekPil).Append("  <color=#9a9184>— R ile tak</color>\n");
            if (o.civi > 0) s.Append("Demir çivi ×").Append(o.civi).Append("  <color=#9a9184>— seni bir kez kurtarır</color>\n");
            foreach (var e in Oyun.I.k.canta) if (Yonetmen.EsyaAdi.TryGetValue(e, out var ad)) s.Append(ad).Append('\n');
            cantaEsya.text = s.Length > 0 ? s.ToString() : "<color=#9a9184>Boş</color>"; cantaGorev.text = sonGorev ?? "";
            for (int i = cantaNotlar.childCount - 1; i >= 0; i--) Destroy(cantaNotlar.GetChild(i).gameObject);
            int n = 0;
            foreach (var b in Oyun.I.k.bayraklar)
            {
                if (!b.StartsWith("oku_")) continue;
                string id = b.Substring(4); if (!Metinler.Notlar.TryGetValue(id, out var nt)) continue;
                Buton(cantaNotlar, nt.baslik, 25, SolUst, new Vector2((n % 2) * 430, -(n / 2) * 46), new Vector2(424, 44), () => { NotAc(id); }, TextAnchor.MiddleLeft, fMetin); n++;
            }
        }

        // ================================================================== ana menu ve duraklatma
        RectTransform menuAna, menuZorluk, menuAyar, menuNasil, menuEmek, durAna, durAyar;

        void MenuKur()
        {
            var t = Tam(kok, "Menu"); menuG = Grup(t, 0f);
            var golge = Resim(t, "Golge", "Serit", new Color(0, 0, 0, 0.88f), Sol, new Vector2(-420, 0), new Vector2(1750, 1500), Sol); golge.uvRect = new Rect(0.0f, 0.2f, 1f, 0.6f);
            Resim(t, "Leke", "Baslik_Leke", new Color(1f, 1f, 1f, 0.75f), SolUst, new Vector2(60, -84), new Vector2(980, 260));
            Yaz(t, "Baslik", fBaslik, 150, Kemik, TextAnchor.UpperLeft, SolUst, new Vector2(118, -100), new Vector2(1300, 200), Metinler.Ad);
            Yaz(t, "AltBaslik", fEgik, 32, Soluk, TextAnchor.UpperLeft, SolUst, new Vector2(128, -282), new Vector2(900, 50), "Bir ev, bir gece, kopmuş bir bağ.");

            menuAna = Sayfa(t); int i = 0;
            if (Oyun.KayitVar) MenuDugme(menuAna, "Devam Et", i++, () => Oyun.I.DevamBaslat());
            MenuDugme(menuAna, "Yeni Oyun", i++, () => MenuSayfa(menuZorluk)); MenuDugme(menuAna, "Ayarlar", i++, () => MenuSayfa(menuAyar)); MenuDugme(menuAna, "Nasıl Oynanır", i++, () => MenuSayfa(menuNasil)); MenuDugme(menuAna, "Emeği Geçenler", i++, () => MenuSayfa(menuEmek)); MenuDugme(menuAna, "Çıkış", i++, Cik);

            menuZorluk = Sayfa(t);
            ZorlukDugme(0, "Kolay", "O daha yavaş. Piller uzun gider."); ZorlukDugme(1, "Normal", "Hikâye böyle anlatıldı."); ZorlukDugme(2, "Kâbus", "Her adımını duyar.");
            MenuDugme(menuZorluk, "Geri", 5, () => MenuSayfa(menuAna));

            menuAyar = Sayfa(t); AyarSatirlari(menuAyar); Buton(menuAyar, "Geri", 44, SolUst, new Vector2(116, -920), new Vector2(520, 64), () => { Ayarlar.I.Kaydet(); MenuSayfa(menuAna); });
            menuNasil = Sayfa(t); Metin(menuNasil, Metinler.NasilOynanir, 31); MenuDugme(menuNasil, "Geri", 7, () => MenuSayfa(menuAna));
            menuEmek = Sayfa(t); Metin(menuEmek, Metinler.Emegi, 24); MenuDugme(menuEmek, "Geri", 7, () => MenuSayfa(menuAna));
            MenuSayfa(menuAna, false);
        }

        void Metin(Transform e, string s, int boy) { var y = Yaz(e, "Metin", fMetin, boy, Kemik, TextAnchor.UpperLeft, SolUst, new Vector2(130, -380), new Vector2(1240, 600), s); y.lineSpacing = 1.12f; }
        RectTransform Sayfa(Transform e) => Tam(e, "Sayfa");
        void MenuDugme(RectTransform e, string s, int i, Action a) => Buton(e, s, 50, SolUst, new Vector2(116, -400 - i * 78), new Vector2(560, 70), a);

        void ZorlukDugme(int z, string ad, string ac)
        {
            Buton(menuZorluk, ad, 50, SolUst, new Vector2(116, -400 - z * 118), new Vector2(560, 70), () => Oyun.I.YeniBaslat(z));
            Yaz(menuZorluk, "Ac" + z, fEgik, 25, Soluk, TextAnchor.UpperLeft, SolUst, new Vector2(134, -466 - z * 118), new Vector2(800, 40), ac);
        }

        void MenuSayfa(RectTransform s, bool ses = true)
        {
            foreach (var r in new[] { menuAna, menuZorluk, menuAyar, menuNasil, menuEmek }) if (r != null) r.gameObject.SetActive(r == s);
            IlkSec(s);
        }

        // Oyun koluyla oynarken menude ilk dugme secili gelsin
        static void IlkSec(RectTransform s)
        {
            if (EventSystem.current == null || UnityEngine.InputSystem.Gamepad.current == null) return;
            var b = s.GetComponentInChildren<Selectable>(); if (b != null) EventSystem.current.SetSelectedGameObject(b.gameObject);
        }

        public void MenuGoster(bool a) { menuG.alpha = a ? 1f : 0f; menuG.interactable = menuG.blocksRaycasts = a; menuG.gameObject.SetActive(a); if (a) MenuSayfa(menuAna, false); }

        void DuraklatKur()
        {
            var t = Tam(kok, "Duraklat"); duraklatG = Grup(t); ResimEkle(t, null, new Color(0.01f, 0.01f, 0.01f, 0.80f));
            Yaz(t, "Baslik", fBaslik, 90, Kemik, TextAnchor.UpperLeft, SolUst, new Vector2(118, -150), new Vector2(1000, 130), "Duraklatıldı");
            durAna = Sayfa(t); durAyar = Sayfa(t); durAyar.gameObject.SetActive(false);
            MenuDugme(durAna, "Devam", 0, () => Oyun.I.DuraklatKapat()); MenuDugme(durAna, "Ayarlar", 1, () => { durAna.gameObject.SetActive(false); durAyar.gameObject.SetActive(true); IlkSec(durAyar); });
            MenuDugme(durAna, "Ana Menü", 2, () => { Oyun.I.MenuyeDon(); }); MenuDugme(durAna, "Çıkış", 3, Cik);
            Yaz(durAna, "Not", fEgik, 26, Soluk, TextAnchor.UpperLeft, SolUst, new Vector2(132, -740), new Vector2(900, 80), "Oyun her önemli olaydan sonra kendiliğinden kaydedilir.");
            AyarSatirlari(durAyar); Buton(durAyar, "Geri", 44, SolUst, new Vector2(116, -920), new Vector2(520, 64), () => { Ayarlar.I.Kaydet(); durAyar.gameObject.SetActive(false); durAna.gameObject.SetActive(true); });
            duraklatG.gameObject.SetActive(false);
        }

        public void DuraklatGoster(bool a)
        {
            duraklatG.gameObject.SetActive(a); duraklatG.alpha = a ? 1f : 0f; duraklatG.interactable = duraklatG.blocksRaycasts = a;
            if (a) { durAyar.gameObject.SetActive(false); durAna.gameObject.SetActive(true); IlkSec(durAna); } else if (Ayarlar.I != null) Ayarlar.I.Kaydet();
        }

        static void Cik()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }

        // ------------------------------------------------------------------ ayar satirlari
        void AyarSatirlari(RectTransform e)
        {
            var a = Ayarlar.I; int i = 0;
            Kaydir(e, "Fare hassasiyeti", i++, 0.2f, 3f, () => Ayarlar.I.hassasiyet, v => Ayarlar.I.hassasiyet = v, v => v.ToString("0.0"));
            Kaydir(e, "Parlaklık", i++, -1f, 1f, () => Ayarlar.I.parlaklik, v => Ayarlar.I.parlaklik = v, v => (v >= 0 ? "+" : "−") + Mathf.Abs(Mathf.RoundToInt(v * 10)));
            Kaydir(e, "Ses", i++, 0f, 1f, () => Ayarlar.I.ses, v => { Ayarlar.I.ses = v; AudioListener.volume = v; }, v => Mathf.RoundToInt(v * 100) + "");
            Secenek(e, "Görüntü kalitesi", i++, () => Ayarlar.KaliteAdi[Mathf.Clamp(Ayarlar.I.kalite, 0, 2)], () => { Ayarlar.I.kalite = (Ayarlar.I.kalite + 1) % 3; Ayarlar.I.Uygula(); });
            Secenek(e, "Altyazı", i++, () => Ayarlar.I.altyazi ? "Açık" : "Kapalı", () => Ayarlar.I.altyazi = !Ayarlar.I.altyazi);
            Secenek(e, "Ters bakış (Y)", i++, () => Ayarlar.I.tersY ? "Açık" : "Kapalı", () => Ayarlar.I.tersY = !Ayarlar.I.tersY);
            Secenek(e, "Tam ekran", i++, () => Ayarlar.I.tamEkran ? "Açık" : "Kapalı", () => { Ayarlar.I.tamEkran = !Ayarlar.I.tamEkran; Ayarlar.I.Uygula(); });
        }

        void Etiket(RectTransform e, string ad, int i) => Yaz(e, "E" + i, fMetin, 31, Kemik, TextAnchor.MiddleLeft, SolUst, new Vector2(130, -380 - i * 72), new Vector2(420, 60), ad);

        void Kaydir(RectTransform e, string ad, int i, float a, float b, Func<float> oku, Action<float> yaz, Func<float, string> goster)
        {
            Etiket(e, ad, i);
            var alan = Kutu(e, "Kaydirak" + i, SolUst, new Vector2(560, -380 - i * 72), new Vector2(420, 60)); var tut = alan.gameObject.AddComponent<Image>(); tut.color = new Color(0, 0, 0, 0.002f);
            Duz(alan, "Cizgi", new Color(0.86f, 0.82f, 0.74f, 0.25f), Orta, Vector2.zero, new Vector2(420, 3));
            var dolu = Duz(alan, "Dolu", new Color(0.70f, 0.18f, 0.14f), Sol, Vector2.zero, new Vector2(100, 3), Sol); var top = Resim(alan, "Top", "Nokta", Kemik, Sol, Vector2.zero, new Vector2(24, 24), Orta);
            var y = Yaz(e, "D" + i, fMetin, 29, Soluk, TextAnchor.MiddleLeft, SolUst, new Vector2(1010, -380 - i * 72), new Vector2(200, 60));
            var k = alan.gameObject.AddComponent<Kaydirak>(); k.Kur(a, b, oku, v => { yaz(v); }, (v, o) => { dolu.rectTransform.sizeDelta = new Vector2(420f * o, 3f); top.rectTransform.anchoredPosition = new Vector2(420f * o, 0f); y.text = goster(v); });
        }

        void Secenek(RectTransform e, string ad, int i, Func<string> oku, Action degis)
        {
            Etiket(e, ad, i); Dugme b = null;
            b = Buton(e, oku(), 31, SolUst, new Vector2(546, -380 - i * 72), new Vector2(420, 60), () => { degis(); b.yazi.text = oku(); }, TextAnchor.MiddleLeft, fMetin);
        }
    }

    // Uzerine gelince parlayan yazi dugmesi
    public class Dugme : Selectable, IPointerClickHandler, ISubmitHandler
    {
        public Text yazi; RawImage arka; Action eylem; float p; bool uzerinde;

        public void Kur(Text t, RawImage a, Action e) { yazi = t; arka = a; eylem = e; transition = Transition.None; targetGraphic = a; }
        protected override void OnDisable() { base.OnDisable(); uzerinde = false; p = 0f; }
        public override void OnPointerEnter(PointerEventData e) { base.OnPointerEnter(e); uzerinde = true; Ses.Duz("Arayuz_Gec", 0.35f); }
        public override void OnPointerExit(PointerEventData e) { base.OnPointerExit(e); uzerinde = false; }
        public override void OnSelect(BaseEventData e) { base.OnSelect(e); if (UnityEngine.InputSystem.Gamepad.current != null) uzerinde = true; }
        public override void OnDeselect(BaseEventData e) { base.OnDeselect(e); uzerinde = false; }
        public void OnPointerClick(PointerEventData e) { if (e.button == PointerEventData.InputButton.Left) Calistir(); }
        public void OnSubmit(BaseEventData e) => Calistir();
        void Calistir() { if (!IsInteractable()) return; Ses.Duz("Arayuz_Tik", 0.6f); eylem?.Invoke(); }

        void Update()
        {
            p = Mathf.MoveTowards(p, uzerinde && IsInteractable() ? 1f : 0f, Time.unscaledDeltaTime * 7f);
            if (yazi == null || arka == null) return;
            yazi.color = Color.Lerp(new Color(0.80f, 0.76f, 0.69f), new Color(1f, 0.95f, 0.86f), p);
            var c = arka.color; c.a = p * 0.55f; arka.color = c;
        }
    }

    // Basit kaydirak (ayarlar icin)
    public class Kaydirak : Selectable, IDragHandler
    {
        float a, b; Func<float> oku; Action<float> yaz; Action<float, float> ciz;

        public void Kur(float en, float cok, Func<float> o, Action<float> y, Action<float, float> c) { a = en; b = cok; oku = o; yaz = y; ciz = c; transition = Transition.None; Ciz(); }
        protected override void OnEnable() { base.OnEnable(); if (ciz != null) Ciz(); }
        void Ciz() { float v = oku(); ciz(v, Mathf.InverseLerp(a, b, v)); }
        public override void OnPointerDown(PointerEventData e) { base.OnPointerDown(e); Tut(e); }
        public void OnDrag(PointerEventData e) => Tut(e);

        void Tut(PointerEventData e)
        {
            var r = (RectTransform)transform;
            if (!RectTransformUtility.ScreenPointToLocalPointInRectangle(r, e.position, e.pressEventCamera, out var p)) return;
            yaz(Mathf.Lerp(a, b, Mathf.InverseLerp(r.rect.xMin, r.rect.xMax, p.x))); Ciz();
        }

        public override void OnMove(AxisEventData e)
        {
            if (e.moveDir == MoveDirection.Left || e.moveDir == MoveDirection.Right) { yaz(Mathf.Clamp(oku() + (b - a) * 0.05f * (e.moveDir == MoveDirection.Right ? 1f : -1f), a, b)); Ciz(); }
            else base.OnMove(e);
        }
    }
}
