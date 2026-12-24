using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

namespace KaraKonak.Kurucu
{
    // malzemeler.json'daki 250 malzemeyi HDRP/Lit olarak uretir ve modellere takar.
    // Neden: modeller malzemeyi yalniz adiyla tasir; dokusu ve parlakligi burada baglanir.
    public class MalzemeKurucu
    {
        public const string Klasor = SahneKurucu.Uretilen + "/Malzemeler";
        readonly Dictionary<string, Material> hepsi = new Dictionary<string, Material>();
        public readonly HashSet<string> eksikMalzeme = new HashSet<string>(), eksikDoku = new HashSet<string>();
        readonly Shader lit, unlit, cikartma;
        public Material ampulKapali, ampulAcik, alev, yagmur, kor;
        public Mesh alevOrgu, ampulOrgu;
        public readonly Dictionary<string, Material> abajur = new Dictionary<string, Material>();     // yaninca isildayan kumas abajurlar

        public MalzemeKurucu()
        {
            lit = Shader.Find("HDRP/Lit"); unlit = Shader.Find("HDRP/Unlit"); cikartma = Shader.Find("HDRP/Decal");
            if (lit == null || unlit == null || cikartma == null) throw new System.Exception("HDRP golgelendiricileri bulunamadi");
            SahneKurucu.KlasorAc(Klasor);
        }

        public int Sayi => hepsi.Count;

        Material Al(string ad, Shader s)
        {
            string yol = Klasor + "/" + ad + ".mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(yol);
            if (m == null) { m = new Material(s) { name = ad }; AssetDatabase.CreateAsset(m, yol); }
            else if (m.shader != s) m.shader = s;
            return m;
        }

        static Color Renk(string h, Color yoksa) => !string.IsNullOrEmpty(h) && ColorUtility.TryParseHtmlString(h, out var c) ? c : yoksa;

        Texture2D Doku(string yol, params string[] uzantilar)
        {
            foreach (var u in uzantilar) { var t = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Dokular/" + yol + u); if (t != null) return t; }
            return null;
        }

        public void HepsiniYap(MalzemeV[] liste, System.Action<float> ilerleme)
        {
            for (int i = 0; i < liste.Length; i++) { hepsi[liste[i].ad] = Yap(liste[i]); if (i % 20 == 0) ilerleme((float)i / liste.Length); }
            Ozel();
        }

        Material Yap(MalzemeV v)
        {
            var m = Al(v.ad, lit); var ton = Renk(v.ton, Color.white);
            bool saydam = v.tur == "cam" || v.tur == "saydam", kesik = v.tur == "kesme";
            Texture2D r = null, n = null, k = null;
            if (!string.IsNullOrEmpty(v.doku))
            {
                r = Doku(v.doku, "_R.jpg", "_R.png", ".jpg", ".png"); n = Doku(v.doku, "_N.jpg", "_N.png"); k = Doku(v.doku, "_M.png");
                if (r == null) eksikDoku.Add(v.doku);
            }
            if (saydam) ton.a = v.alfa;
            m.SetTexture("_BaseColorMap", r); m.SetColor("_BaseColor", ton);
            m.SetTexture("_NormalMap", n); m.SetFloat("_NormalScale", v.n);
            m.SetTexture("_MaskMap", k);
            m.SetFloat("_Metallic", v.metal); m.SetFloat("_Smoothness", (v.pmin + v.pmax) * 0.5f);
            m.SetFloat("_SmoothnessRemapMin", v.pmin); m.SetFloat("_SmoothnessRemapMax", v.pmax);
            m.SetFloat("_DoubleSidedEnable", v.iki == 1 || kesik ? 1f : 0f); m.SetFloat("_DoubleSidedNormalMode", 1f);
            HDMaterial.SetSurfaceType(m, saydam);
            HDMaterial.SetAlphaClipping(m, kesik); if (kesik) HDMaterial.SetAlphaCutoff(m, 0.4f);
            if (saydam) { m.SetFloat("_BlendMode", 0f); m.SetFloat("_TransparentZWrite", 0f); m.SetFloat("_EnableFogOnTransparent", 1f); m.SetFloat("_SupportDecals", 0f); }
            m.SetColor("_EmissiveColor", Color.black);
            if (v.ad == "Kor") m.SetColor("_EmissiveColor", Renk(v.isik, Color.red).linear * 16f);
            HDMaterial.ValidateMaterial(m); EditorUtility.SetDirty(m);
            return m;
        }

        // Veri dosyasinda olmayan, yalniz oyunun kullandigi malzemeler
        void Ozel()
        {
            // Ampul: yanik ve sonuk hali
            hepsi.TryGetValue("Ampul", out ampulKapali);
            if (ampulKapali != null)
            {
                ampulAcik = Al("Ampul_Yanik", lit); ampulAcik.CopyPropertiesFromMaterial(ampulKapali);
                ampulAcik.SetColor("_EmissiveColor", new Color(1f, 0.70f, 0.38f).linear * 130f); HDMaterial.ValidateMaterial(ampulAcik); EditorUtility.SetDirty(ampulAcik);
            }
            ampulOrgu = AmpulOrgusu();
            hepsi.TryGetValue("Kor", out kor);

            // Kumas ve cam abajurlar: ayni malzeme + icerideki ampulun abajurdan sizan isigi (_E dokusu)
            foreach (var l in new[] { "Lamba_2", "Lamba_3", "Lamba_4", "Lamba_Ayakli" })
            {
                if (!hepsi.TryGetValue(l, out var k)) continue; var e = Doku("Mobilya/" + l, "_E.jpg"); if (e == null) { eksikDoku.Add("Mobilya/" + l + "_E"); continue; }
                var m = Al(l + "_Yanik", lit); m.CopyPropertiesFromMaterial(k); m.SetTexture("_EmissiveColorMap", e); m.SetColor("_EmissiveColor", new Color(1f, 0.80f, 0.56f).linear * 30f); HDMaterial.ValidateMaterial(m); EditorUtility.SetDirty(m); abajur[l] = m;
            }

            // Mum alevi: ucu sivri, icten parlayan damla
            var ad = Doku("Alev", "_R.png");
            alev = Al("Alev_Isik", unlit); HDMaterial.SetSurfaceType(alev, true); alev.SetFloat("_BlendMode", 1f); alev.SetFloat("_DoubleSidedEnable", 0f);
            alev.SetColor("_UnlitColor", new Color(0f, 0f, 0f, 1f)); alev.SetTexture("_UnlitColorMap", ad); alev.SetTexture("_EmissiveColorMap", ad); alev.SetColor("_EmissiveColor", new Color(48f, 42f, 35f)); alev.SetFloat("_EmissiveExposureWeight", 1f);
            HDMaterial.ValidateMaterial(alev); EditorUtility.SetDirty(alev);
            alevOrgu = AlevOrgusu();

            // Yagmur: ince, yari saydam cizgi
            yagmur = Al("Yagmur", unlit); HDMaterial.SetSurfaceType(yagmur, true); yagmur.SetFloat("_BlendMode", 0f); yagmur.SetFloat("_DoubleSidedEnable", 1f);
            yagmur.SetColor("_UnlitColor", new Color(0.52f, 0.58f, 0.66f, 0.16f)); yagmur.SetFloat("_EnableFogOnTransparent", 1f); HDMaterial.ValidateMaterial(yagmur); EditorUtility.SetDirty(yagmur);

            // Yagmurda islanmis bahce: ayni doku, daha koyu ve parlak
            Islat("Z_Tas", "Z_Tas_Islak", 0.55f, 0.42f, 0.92f); Islat("B_Cim", "B_Cim_Islak", 0.62f, 0.10f, 0.58f); Islat("Z_TahtaKaba", "Z_TahtaKaba_Islak", 0.68f, 0.30f, 0.80f);
        }

        void Islat(string kaynak, string yeni, float koyu, float p0, float p1)
        {
            if (!hepsi.TryGetValue(kaynak, out var k)) return;
            var m = Al(yeni, lit); m.CopyPropertiesFromMaterial(k); var c = k.GetColor("_BaseColor") * koyu; c.a = 1f; m.SetColor("_BaseColor", c);
            m.SetFloat("_SmoothnessRemapMin", p0); m.SetFloat("_SmoothnessRemapMax", p1); HDMaterial.ValidateMaterial(m); EditorUtility.SetDirty(m); hepsi[yeni] = m;
        }

        Mesh AlevOrgusu()
        {
            string yol = SahneKurucu.Uretilen + "/Alev.asset"; var o = AssetDatabase.LoadAssetAtPath<Mesh>(yol); bool yeni = o == null; if (yeni) o = new Mesh { name = "Alev" }; else o.Clear();
            const int hal = 12, yan = 10; var v = new List<Vector3>(); var uv = new List<Vector2>(); var nr = new List<Vector3>(); var u = new List<int>();
            for (int i = 0; i <= hal; i++)
            {
                float t = (float)i / hal, r = Mathf.Pow(Mathf.Max(0f, Mathf.Sin(Mathf.PI * Mathf.Pow(t, 0.62f))), 0.85f) * 0.5f;      // karni asagida, ucu ince (Max: tepede eksi sifir NaN yapmasin)
                for (int j = 0; j <= yan; j++) { float a = j * Mathf.PI * 2f / yan; v.Add(new Vector3(Mathf.Cos(a) * r, t, Mathf.Sin(a) * r)); nr.Add(new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a))); uv.Add(new Vector2((float)j / yan, t)); }
            }
            for (int i = 0; i < hal; i++) for (int j = 0; j < yan; j++) { int a = i * (yan + 1) + j, b = a + yan + 1; u.AddRange(new[] { a, b, a + 1, a + 1, b, b + 1 }); }
            o.SetVertices(v); o.SetNormals(nr); o.SetUVs(0, uv); o.SetTriangles(u, 0); o.RecalculateBounds();
            if (yeni) AssetDatabase.CreateAsset(o, yol); else EditorUtility.SetDirty(o);
            return o;
        }

        // Metal baslikli lambalarin icindeki cam ampul (modelde yok): 1 birim capli kure
        Mesh AmpulOrgusu()
        {
            string yol = SahneKurucu.Uretilen + "/Ampul.asset"; var o = AssetDatabase.LoadAssetAtPath<Mesh>(yol); bool yeni = o == null; if (yeni) o = new Mesh { name = "Ampul" }; else o.Clear();
            const int hal = 10, yan = 14; var v = new List<Vector3>(); var uv = new List<Vector2>(); var nr = new List<Vector3>(); var u = new List<int>();
            for (int i = 0; i <= hal; i++) for (int j = 0; j <= yan; j++) { float a = Mathf.PI * i / hal, b = j * Mathf.PI * 2f / yan; var n = new Vector3(Mathf.Sin(a) * Mathf.Cos(b), -Mathf.Cos(a), Mathf.Sin(a) * Mathf.Sin(b)); v.Add(n * 0.5f); nr.Add(n); uv.Add(new Vector2((float)j / yan, (float)i / hal)); }
            for (int i = 0; i < hal; i++) for (int j = 0; j < yan; j++) { int a = i * (yan + 1) + j, b = a + yan + 1; u.AddRange(new[] { a, b, a + 1, a + 1, b, b + 1 }); }
            o.SetVertices(v); o.SetNormals(nr); o.SetUVs(0, uv); o.SetTriangles(u, 0); o.RecalculateBounds();
            if (yeni) AssetDatabase.CreateAsset(o, yol); else EditorUtility.SetDirty(o);
            return o;
        }

        // Duvardaki leke, catlak, yazi...
        public Material Cikartma(string ad)
        {
            string kod = "Cikartma_" + ad; if (hepsi.TryGetValue(kod, out var m)) return m;
            var t = Doku("Cikartma/" + ad, "_R.png", ".png"); if (t == null) eksikDoku.Add("Cikartma/" + ad);
            m = Al(kod, cikartma); m.SetTexture("_BaseColorMap", t); m.SetColor("_BaseColor", Color.white); m.SetFloat("_DecalBlend", 1f);
            m.SetFloat("_AffectAlbedo", 1f); m.SetFloat("_AffectNormal", 0f); m.SetFloat("_AffectMetal", 0f); m.SetFloat("_AffectAO", 0f); m.SetFloat("_AffectEmission", 0f);
            bool kan = ad.StartsWith("Yazi") || ad.StartsWith("El_Izi") || ad.StartsWith("Leke_Kan"); m.SetFloat("_AffectSmoothness", kan ? 1f : 0f); m.SetFloat("_Smoothness", kan ? 0.62f : 0.3f);
            HDMaterial.ValidateMaterial(m); EditorUtility.SetDirty(m); hepsi[kod] = m;
            return m;
        }

        public Material Bul(string ad)
        {
            if (string.IsNullOrEmpty(ad)) return null;
            ad = ad.Replace(" (Instance)", ""); if (hepsi.TryGetValue(ad, out var m)) return m;
            int i = ad.LastIndexOf('.'); if (i > 0 && int.TryParse(ad.Substring(i + 1), out _) && hepsi.TryGetValue(ad.Substring(0, i), out m)) return m;
            return null;
        }

        // Nesnedeki butun parcalara adiyla malzeme takar
        public void Tak(GameObject g, System.Func<string, string> cevir = null)
        {
            foreach (var r in g.GetComponentsInChildren<Renderer>(true))
            {
                var d = r.sharedMaterials;
                for (int i = 0; i < d.Length; i++)
                {
                    string ad = d[i] != null ? d[i].name : ""; if (cevir != null) ad = cevir(ad);
                    var m = Bul(ad); if (m != null) d[i] = m; else eksikMalzeme.Add(ad.Length > 0 ? ad : "(bos) " + g.name);
                }
                r.sharedMaterials = d;
            }
        }
    }
}
