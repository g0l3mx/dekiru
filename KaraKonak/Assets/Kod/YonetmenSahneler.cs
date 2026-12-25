using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace KaraKonak
{
    // Yonetmenin ikinci yarisi: sirasiyla yasanan sahneler ve rastgele korkutmalar
    public partial class Yonetmen
    {
        void OlaylariKur()
        {
            // --- bahce ve giris
            Ekle("siluet", () => Odada("Bahce") && P.transform.position.z > -10.8f, Siluet, false);
            Ekle("kapi", () => Odada("Bahce") && P.transform.position.z > -4.7f && Mathf.Abs(P.transform.position.x - 11.25f) < 4f, KapiAcilir, false);
            Ekle("giris", () => Odada("Antre") && P.transform.position.z > 2.2f && !Oldu("giris"), Giris);
            // --- zemin kat
            Ekle("ilk_gorus", () => Oldu("al_fener") && Odada("ZeminKoridor") && P.fenerAcik && Mathf.Abs(P.Bakis.x) > 0.86f && KoridorBoyu() > 7.5f, IlkGorus);
            Ekle("mutfak", () => Odada("Mutfak") && Oldu("guc"), () => Dusme("Mutfak"), false);
            Ekle("yemek", () => Oldu("al_anahtar_bodrum") && !Odada("YemekOdasi") && Uzak("sandalye_yemek_u0") < 9f, SandalyeCek, false);
            // --- bodrum
            Ekle("bodrum", () => Odada("KazanDairesi"), BodrumGiris, false);
            Ekle("mahzen", () => Odada("Mahzen") && P.transform.position.x > 10f, MahzenZincir, false);
            // --- ust kat
            Ekle("cocuk", () => Odada("CocukOdasi"), AtSallanir, false);
            Ekle("top", () => Odada("UstKoridor") && Oldu("guc") && P.transform.position.x < 14f && P.Bakis.x > 0.8f, TopYuvarlanir, false);
            Ekle("bebek", () => Odada("BebekOdasi"), BesikSallanir, false);
            Ekle("kutu", () => Odada("UstKoridor") && Oldu("olay_ebeveyn"), MuzikKutusuBaslar, false);
            Ekle("ebeveyn", () => Odada("EbeveynOdasi"), () => Bos(), false);
            Ekle("giyinme", () => Odada("GiyinmeOdasi"), GiyinmeAyna, false);
            Ekle("ayna", () => (Oldu("al_anahtar_cati") || (deg.cati != "kuvet" && Oldu("gunluk"))) && Odada("Banyo") && Uzak("ayna_banyo") < 2.1f && Bakiyor("ayna_banyo", 0.80f, 4f), AynaKorku);
            Ekle("nine_oda", () => Odada("NineOdasi") && !Oldu("gunluk"), () => Bos(), false);
            Ekle("cati", () => Odada("CatiArasi"), CatiGiris, false);
            // --- son
            Ekle("emanet3", () => Oldu("al_cuvaldiz") && Oldu("al_kurdele") && Oldu("al_sac") && !Odada("CatiArasi") && !Odada("CatiMerdiven") && (H == null || H.durum != HayaletDurum.Kovala), TasKapi);
            Ekle("gizli_oda", () => Odada("GizliOda") && Oldu("emanet3"), GizliGiris);
        }

        static IEnumerator Bos() { yield break; }
        float Uzak(string id) { var k = E(id); return k != null ? Vector3.Distance(k.DunyaMerkez, P.Goz) : 99f; }
        float KoridorBoyu() => P.Bakis.x > 0f ? 21.6f - P.transform.position.x : P.transform.position.x - 0.9f;

        // ------------------------------------------------------------------ BAHCE
        IEnumerator Siluet()
        {
            // Bebek odasinin penceresinde, simsek cakinca gorunur
            H.Sahne(new Vector3(17.6f, 4f, 0.74f), 180f, "Bekle");
            yield return B(0.25f);
            if (Hava.I != null) Hava.I.Cak(1f, 0.35f);
            for (float t = 0f; t < 4f && P.transform.position.z < -3.6f; t += Time.deltaTime) yield return null;
            H.SahneBitir(); yield return B(0.4f);
            if (Hava.I != null) Hava.I.Cak(0.8f, 1.4f);
        }

        IEnumerator KapiAcilir()
        {
            var k = Kapi.Bul("DisKapi"); if (k == null) yield break;
            Ses.Nokta("Kilit_Ac", k.Orta, 0.9f, 16f, 0.9f, false);
            yield return B(0.9f);
            k.KilidiAc(); k.Ac(3.4f, 0.92f);
            yield return B(1.4f); Ses.Nokta("Gicirti_2", k.Orta, 0.8f, 18f, 0.85f, false);
        }

        IEnumerator Giris()
        {
            O.Bayrak("giris");
            var k = Kapi.Bul("DisKapi");
            if (k != null) { k.Carp(); yield return B(0.2f); k.Kilitle(); }
            P.Kork(0.7f);
            yield return B(1.3f);
            Isik.Titret("Antre", 1.9f); Ses.Nokta("Ampul_Titre", new Vector3(11.25f, 5.6f, 4.3f), 0.9f, 22f, 1f, false);
            yield return B(1.8f);
            ElektrikAyarla(false); Ses.Duz("Elektrik_Git", 0.8f);
            yield return B(1.6f);
            StartCoroutine(SaatVur());
            yield return B(2f);
            Arayuz.Mesaj("Elektrik gitti. Konsolun üstünde bir fener var.", 5f);
            O.Kaydet();
        }

        // Giristeki saat, durdugu saati calar
        IEnumerator SaatVur()
        {
            var y = Yer("saat_antre", new Vector3(7.75f, 1.6f, 4.1f)); if (deg.saat == 3) { Ses.Nokta("Saat_Vurus3", y, 1f, 34f, 1f, false); yield break; }
            for (int i = 0; i < deg.saat; i++) { Ses.Nokta("Saat_Vurus", y, 1f, 34f, 1f, false); yield return B(1.9f); }
        }

        void SaatKur()
        {
            var a = Parca("saat_antre", "Akrep"); if (a != null) a.localRotation = Quaternion.Euler(0f, 0f, -30f * (deg.saat + deg.dakika / 60f)) * a.localRotation;
            var y = Parca("saat_antre", "Yelkovan"); if (y != null) y.localRotation = Quaternion.Euler(0f, 0f, -6f * deg.dakika) * y.localRotation;
        }

        // Fici kapagina tebesirle yil yazar. Her rakam, rakam dokusundan kesilmis kucuk bir kare
        void TebesirYaz(string id, string yazi)
        {
            var k = E(id); if (k == null || EvVerisi.I == null || EvVerisi.I.tebesir == null) return;
            var g = new GameObject("Tebesir"); g.transform.SetParent(k.transform, false); g.transform.localPosition = new Vector3(0f, 0.365f, -0.4125f);
            var v = new List<Vector3>(); var nr = new List<Vector3>(); var uv = new List<Vector2>(); var u = new List<int>(); const float en = 0.088f, boy = 0.145f;
            for (int i = 0; i < yazi.Length; i++)
            {
                float x = (i - (yazi.Length - 1) * 0.5f) * en, d = (yazi[i] - '0') * 0.1f, e = Mathf.Sin(i * 2.3f + 1f) * 0.007f; int b = v.Count;
                foreach (var c in new[] { new Vector2(0f, 0f), new Vector2(0f, 1f), new Vector2(1f, 1f), new Vector2(1f, 0f) }) { v.Add(new Vector3(x + (c.x - 0.5f) * en, (c.y - 0.5f) * boy + e, 0f)); nr.Add(Vector3.back); uv.Add(new Vector2(d + c.x * 0.1f, c.y)); }
                u.AddRange(new[] { b, b + 1, b + 2, b, b + 2, b + 3 });
            }
            var m = new Mesh { name = "Tebesir" }; m.SetVertices(v); m.SetNormals(nr); m.SetUVs(0, uv); m.SetTriangles(u, 0); m.RecalculateBounds();
            g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = EvVerisi.I.tebesir; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }

        void FenerAl()
        {
            Topla("fener", "Esya_Al"); P.fenerVar = true; P.pil = 1f; P.FenerGoster(true); Ses.Duz("Fener_Tik", 0.7f);
            Arayuz.I.PilGoster(); Arayuz.Mesaj("F: feneri aç / kapat      Shift: koş      C: eğil", 6f); O.Kaydet();
            rastgele = 50f;
        }

        IEnumerator IlkGorus()
        {
            float y = Mathf.Sign(P.Bakis.x), u = Mathf.Min(8.8f, KoridorBoyu() - 0.4f);
            var p = new Vector3(P.transform.position.x + y * u, 0f, 10.1f); if (NavMesh.SamplePosition(p, out var v, 1.2f, NavMesh.AllAreas)) p = v.position;
            Ses.Duz("Fener_Bitti", 0.5f); P.fenerBozuk = 1.15f;
            yield return B(0.62f);
            H.Sahne(p, y > 0f ? -90f : 90f, "Bekle");
            yield return B(0.6f); Ses.Duz("Vurus_1", 0.6f); P.Kork(0.7f);
            yield return B(1.15f); P.fenerBozuk = 1.0f;
            yield return B(0.45f); H.SahneBitir();
            yield return B(2.2f); Fisilda(1);
        }

        // Anahtar alininca arka kapi uc kez calinir
        IEnumerator Tiklama()
        {
            var a = Kapi.Bul("ArkaKapi"); var y = a != null ? a.Orta : new Vector3(12f, 1.2f, 17.2f);
            yield return B(1.5f); Ses.Nokta("Kapi_Tiklama_1", y, 0.85f, 18f, 1f, false);
            yield return B(2.9f); Ses.Nokta("Kapi_Tiklama_2", y, 1f, 20f, 1f, false);
            yield return B(2.6f); Ses.Nokta("Kapi_Tiklama_3", y, 1f, 24f, 0.95f, false); P.Sars(0.25f); P.Kork(0.55f);
            yield return B(2.0f); Fisilda(7);
        }

        IEnumerator UstteAglama()
        {
            yield return B(2.5f);
            Ses.Nokta("Bebek_Aglama", new Vector3(15.6f, 5f, 1.5f), 1f, 40f); yield return B(4f); Arayuz.Altyazi("[Üst kattan bebek ağlaması]", 3f);
        }

        IEnumerator SandalyeSes() { yield return B(2f); Ses.Nokta("Gicirti_3", P.Goz - P.Bakis * 2.5f, 0.8f, 9f, 0.8f); }

        // Arkasini dondugunde yemek odasindaki sandalye cekilmis olur
        IEnumerator SandalyeCek()
        {
            var k = E("sandalye_yemek_u0"); if (k == null) yield break;
            Ses.Nokta("Ust_Suru", k.DunyaMerkez, 0.9f, 20f, 1.25f);
            var b = k.transform.position; var h = b + k.transform.forward * 0.55f; if (Mathf.Abs(h.x - 3.45f) < Mathf.Abs(b.x - 3.45f)) h = b - k.transform.forward * 0.55f;
            var d = k.transform.rotation * Quaternion.Euler(0f, 24f, 0f); var d0 = k.transform.rotation;
            for (float t = 0f; t < 1f; t += Time.deltaTime / 0.8f) { k.transform.SetPositionAndRotation(Vector3.Lerp(b, h, t), Quaternion.Slerp(d0, d, t)); yield return null; }
        }

        IEnumerator Dusme(string oda) { yield return B(0.8f); var o = EvVerisi.I.Oda(oda); Ses.Nokta("Esya_Dusme", o.Orta + new Vector3(1.5f, 1f, 2f), 1f, 18f); P.Sars(0.2f); P.Kork(0.5f); O.Gurultu(o.Orta, 6f); }

        // ------------------------------------------------------------------ BODRUM: pano, sigorta, elektrik
        bool panoda;

        string PanoYazi() => Oldu("sigorta_takildi") ? "Kolu kaldır" : O.Var("sigorta") ? "Sigortayı tak" : "Panoya bak";

        void PanoKullan()
        {
            if (Oldu("sigorta_takildi")) { Oynat(ElektrikVer()); return; }
            var kpk = Parca("pano", "Kapak"); if (!Oldu("pano_gor")) { StartCoroutine(Don(kpk, Quaternion.Euler(0f, 118f, 0f), 0.7f)); Ses.Nokta("Dolap_Ac", Yer("pano", P.Goz), 0.7f, 9f, 1.3f, false); }
            O.Bayrak("pano_gor");
            if (!O.Var("sigorta")) { Arayuz.Mesaj("Üçüncü sigorta yok. " + (Oldu("oku_not_kazan") ? "Yedeği " + Metinler.Yer[deg.sigorta] + " olmalı." : "Yedeğinin yeri buralarda bir notta yazıyordur."), 4.5f); return; }
            O.Sil("sigorta"); O.Bayrak("sigorta_takildi"); Ses.Nokta("Sigorta_Tak", Yer("pano", P.Goz), 0.9f, 9f, 1f, false);
            var s = Parca("pano", "Sigorta3"); if (s != null) s.gameObject.SetActive(true);
            O.Kaydet();
        }

        IEnumerator BodrumGiris()
        {
            yield return B(3f); Ses.Nokta("Zincir_1", new Vector3(12f, -2.5f, 8.8f), 0.9f, 22f);
            yield return B(3f); Ses.Nokta("Ust_Adimlar_1", P.transform.position + Vector3.up * 3.2f, 0.9f, 14f, 1f, false);
        }

        IEnumerator SigortaAlindi()
        {
            yield return B(0.8f); P.fenerBozuk = 3.4f; Ses.Duz("Fener_Bitti", 0.7f);
            yield return B(1.1f); Fisilda(3, 1f); P.Kork(0.8f);
            var k = YakinKapi(12f); if (k != null && k.acik) { yield return B(1.0f); k.Carp(); }
            yield return B(2.6f); if (k != null && !k.acik) { Ses.Nokta("Kapi_Tiklama_1", k.Orta, 0.8f, 16f, 0.9f); }
        }

        // Ayni katta, kilitli olmayan en yakin kapi (acik olan once gelir)
        Kapi YakinKapi(float enCok)
        {
            Kapi en = null; float enD = 99f;
            foreach (var k in Kapi.Hepsi)
            {
                if (k == null || !k.AnaKanat || k.kilitli || Mathf.Abs(k.Orta.y - P.Goz.y) > 1.6f) continue;
                float d = Vector3.Distance(k.Orta, P.Goz); if (d < enCok && d + (k.acik ? 0f : 30f) < enD) { en = k; enD = d + (k.acik ? 0f : 30f); }
            }
            return en;
        }

        IEnumerator ElektrikVer()
        {
            panoda = true; P.kilitli = true;
            Ses.Nokta("Kol_Cek", Yer("pano", P.Goz), 1f, 14f, 1f, false);
            yield return Don(Parca("pano", "Kol"), Quaternion.identity, 0.42f);
            ElektrikAyarla(true); Ses.Duz("Elektrik_Gel", 0.9f); Isik.Titret("", 0.7f);
            O.Bayrak("guc"); Goster("not_kasa"); P.kilitli = false;
            yield return B(0.9f);
            // Isiklar gelince arkasinda biri vardir
            if (!H.EvdeGeziyor && ArkaNokta(2.4f, out var p))
            {
                H.Sahne(p, Yon(p, P.transform.position), "Bekle");
                Ses.Nokta("Hirilti_1", p + Vector3.up * 1.6f, 0.7f, 10f, 0.9f, false);
                yield return GorenKadar(6f);
                Ses.Duz("Vurus_2", 0.9f); P.Kork(1f); P.Sars(0.4f); if (Efekt.I != null) Efekt.I.Darbe(0.7f);
                yield return B(0.75f);
                ElektrikAyarla(false); Ses.Duz("Elektrik_Git", 0.7f); P.fenerBozuk = 0.9f;
                yield return B(0.85f); H.SahneBitir();
                yield return B(0.55f); ElektrikAyarla(true); Isik.Titret("", 0.6f); Ses.Duz("Elektrik_Gel", 0.6f);
            }
            O.Kaydet(); panoda = false;
            yield return B(3.5f); GramofonCal(); GorevGuncelle(true);
        }

        IEnumerator MahzenZincir()
        {
            yield return B(0.6f); Ses.Nokta("Zincir_2", new Vector3(12f, -2.4f, 8.6f), 1f, 16f, 1f, false); yield return B(2.4f);
            if (!Oldu("emanet3")) { Ses.Nokta("Tirmalama_1", new Vector3(12f, -2.2f, 8.9f), 1f, 12f, 0.9f, false); P.Kork(0.5f); }
        }

        // ------------------------------------------------------------------ SALON ve KUTUPHANE
        bool caliyor, tabloDonuyor; AudioSource gramofonSes;

        void GramofonCal()
        {
            var g = E("gramofon"); if (g == null || caliyor) return;
            caliyor = true; gramofonSes = Ses.Dongu("Gramofon_Muzik", g.transform, 0.95f, 30f, 1.6f);
        }

        IEnumerator GramofonDur()
        {
            caliyor = false; Ses.Nokta("Esya_Dusme", Yer("gramofon", P.Goz), 0.35f, 8f, 1.6f, false);
            var a = gramofonSes; if (a != null) { for (float t = 1f; t > 0f; t -= Time.deltaTime * 1.4f) { if (a == null) break; a.pitch = Mathf.Max(0.05f, t); yield return null; } if (a != null) Destroy(a.gameObject); }
            O.Bayrak("gramofon");
            yield return B(2.2f); Ses.Nokta("Ust_Adimlar_2", P.transform.position + Vector3.up * 3.7f, 1f, 16f, 1f, false);
            yield return B(4f); Fisilda(8);
        }

        void TabloKullan()
        {
            // Plaketteki yil sifre ise once okunur; resim ancak ondan sonra cekilir (yoksa sifre bir daha gorulemezdi)
            if (!Oldu("oku_not_kasa") || (deg.ipucu == "tablo" && !Oldu("gor_ipucu"))) { IpucuGor("tablo"); Arayuz.Mesaj("Aile resmi. Çerçevedeki plakette “Karalar, " + deg.plaket + "” yazıyor.", 5f); return; }
            O.Bayrak("tablo"); Oynat(TabloCek(), false);
        }

        Vector3 tabloYer; Quaternion tabloDonus; bool tabloHazir;
        // Resim sol kenarindan mentese gibi acilir
        void TabloCevir(float t)
        {
            var k = E("tablo_kasa"); if (k == null) return; var tr = k.transform;
            if (!tabloHazir) { tabloHazir = true; tabloYer = tr.position; tabloDonus = tr.rotation; }
            tr.SetPositionAndRotation(tabloYer, tabloDonus);
            var m = tr.TransformPoint(new Vector3(-k.boyut.x * 0.5f, 0f, 0f)); tr.RotateAround(m, Vector3.up, 104f * t);
        }

        IEnumerator TabloCek()
        {
            tabloDonuyor = true; Ses.Nokta("Dolap_Ac", Yer("tablo_kasa", P.Goz), 0.8f, 10f, 0.9f, false);
            for (float t = 0f; t < 1f; t += Time.deltaTime / 1.3f) { TabloCevir(Mathf.SmoothStep(0f, 1f, t)); yield return null; }
            TabloCevir(1f); tabloDonuyor = false; O.Kaydet();
        }

        void KadranBagla(Transform kapi) { var kd = Parca("kasa", "Kadran"); if (kd != null && kd.parent != kapi) kd.SetParent(kapi, true); }

        bool KasaDene(string s)
        {
            if (s != deg.sifre) return false;
            O.Bayrak("kasa"); Ses.Nokta("Kasa_Ac", Yer("kasa", P.Goz), 1f, 12f, 1f, false);
            var k = Parca("kasa", "Kapi"); if (k != null) { KadranBagla(k); StartCoroutine(Don(k, Quaternion.Euler(0f, 112f, 0f), 1.4f)); }
            O.Kaydet();
            return true;
        }

        // ------------------------------------------------------------------ TELEFON: hayalet buradan sonra serbest
        bool telefonCaliyor; AudioSource telefonSes;

        IEnumerator TelefonCaldir()
        {
            yield return B(2.2f);
            var t = E("telefon"); if (t == null) { O.Bayrak("telefon"); AvBaslat(); yield break; }
            telefonCaliyor = true; telefonSes = Ses.Dongu("Telefon_Cal", t.transform, 1f, 42f, 2.2f); GorevGuncelle(true);
        }

        IEnumerator TelefonAc()
        {
            telefonCaliyor = false; if (telefonSes != null) Destroy(telefonSes.gameObject);
            var ahize = Parca("telefon", "Ahize"); if (ahize != null) ahize.gameObject.SetActive(false);
            Ses.Duz("Telefon_Ac", 0.9f); P.kilitli = true;
            Ses.Duz("Telefon_Ses", 1f);
            int i = 0; bool geldi = false; var d = Metinler.Telefon;
            for (float t = 0f; t < 20.4f; t += Time.deltaTime)
            {
                if (i < d.Length && t >= d[i].t) { Arayuz.Altyazi(d[i].s, (i + 1 < d.Length ? d[i + 1].t - d[i].t : 2.4f) - 0.25f); i++; }
                if (t > 16.6f && !geldi)
                {
                    geldi = true; Isik.Titret("ZeminKoridor", 4.5f);
                    ArkaNokta(1.75f, out var p); H.Sahne(p, Yon(p, P.transform.position), "Bekle");
                }
                if (geldi && t > 19.3f && P.Goruyor(H.Kafa, 0.75f, 8f)) break;
                yield return null;
            }
            P.kilitli = false;
            yield return GorenKadar(3.5f, 0.72f);
            // Ciglik atip ustune gelir, lambalar patlar
            H.Yuz(1f); Ses.Nokta("Ciglik_1", H.Kafa, 1f, 45f, 1f, false); P.Kork(1f); P.Sars(0.9f); if (Efekt.I != null) Efekt.I.Darbe(1f);
            yield return B(0.28f); H.Anim("Kos", 0.9f, 0.1f);
            for (float t = 0f; t < 0.5f; t += Time.deltaTime)
            {
                var y = P.transform.position - H.transform.position; y.y = 0f;
                if (y.magnitude > 0.75f) H.transform.position += y.normalized * 3.4f * Time.deltaTime;
                if (y.sqrMagnitude > 0.01f) H.transform.rotation = Quaternion.LookRotation(y);
                yield return null;
            }
            LambaPatlat("ZeminKoridor", true); P.fenerBozuk = 1.3f; H.SahneBitir();
            if (ahize != null) ahize.gameObject.SetActive(true);
            O.Bayrak("telefon"); AvBaslat(); O.Kaydet();
            yield return B(3f); Arayuz.Mesaj("O artık evde. Işığını kapat, eğil ya da bir dolaba saklan.", 8f);
            yield return B(5f); GorevGuncelle(true);
        }

        void AvBaslat() { H.avda = true; H.geriDon = 30f * O.ZorDinlenme; }

        // ------------------------------------------------------------------ NINENIN ODASI
        IEnumerator NineDondu()
        {
            nineSallan = false; if (nineSes != null) Destroy(nineSes.gameObject);
            yield return B(0.9f);
            Gizle("nine_a"); Goster("nine_b"); Ses.Duz("Vurus_3", 1f); P.Kork(1f); P.Sars(0.6f); if (Efekt.I != null) Efekt.I.Darbe(0.9f);
            O.Bayrak("gunluk");
            var k = E("nine_b"); if (k != null) StartCoroutine(P.BakZorla(k.transform.position + Vector3.up * 1.2f, 0.32f));
            yield return B(1.5f); Isik.Titret("NineOdasi", 1.4f); P.fenerBozuk = 1.1f;
            yield return B(1.8f); Fisilda(1); O.Kaydet();
            yield return B(3f); GorevGuncelle(true);
        }

        // ------------------------------------------------------------------ EMANETLER
        void EmanetAl(string e)
        {
            if (!Oldu("gunluk"))
            {
                Arayuz.Mesaj(e == "cuvaldiz" ? "Mankenin yakasında eski bir demir çuvaldız. Şimdilik dokunmayayım." : e == "kurdele" ? "Porselen bebeğin boynunda al bir kurdele var." : "Ottan ve saçtan örülmüş bir yuva. Tek bir hayvan bu kadar saçı nereden bulur?", 5f); return;
            }
            Ses.Duz("Esya_Al", 0.8f); O.Al(e); O.Bayrak("al_" + e); Arayuz.Mesaj(EsyaAdi[e] + " alındı"); Ses.Duz("Kesif", 0.6f);
            Gizle(e == "cuvaldiz" ? "cuvaldiz" : e == "kurdele" ? "kurdele_bebek" : "sac_tutami");
            O.Kaydet();
            Oynat(e == "cuvaldiz" ? MankenKorku() : e == "kurdele" ? KurdeleKorku() : CatiKovalama());
        }

        IEnumerator MankenKorku()
        {
            yield return B(1.2f); P.fenerBozuk = 1.7f; Isik.Titret("DikisOdasi", 1.6f); Ses.Duz("Fener_Bitti", 0.6f); Fisilda(4);
            yield return B(0.6f);
            // Karanlikta mankenler etrafina toplanir
            int i = 0; float b = P.Yaw + 180f;
            foreach (var id in new[] { "manken_1", "manken_2", "manken_3" })
            {
                var k = E(id); if (k == null) continue;
                foreach (float s in new[] { 0f, 30f, -30f, 60f })
                {
                    var h = P.transform.position + Quaternion.Euler(0f, b + (i - 1) * 62f + s, 0f) * Vector3.forward * 1.45f;
                    if (!NavMesh.SamplePosition(h, out var v, 0.45f, NavMesh.AllAreas) || Mathf.Abs(v.position.y - P.transform.position.y) > 0.3f || (v.position - P.transform.position).magnitude < 0.95f) continue;
                    k.transform.SetPositionAndRotation(v.position, Quaternion.Euler(0f, Yon(v.position, P.transform.position) + 180f, 0f)); break;
                }
                i++;
            }
            yield return B(1.2f); Ses.Duz("Vurus_4", 0.7f); P.Kork(0.9f); P.Sars(0.3f);
        }

        IEnumerator KurdeleKorku()
        {
            yield return B(0.8f); Ses.Nokta("Bebek_Cevrilme", Yer("bebek_kurdele", P.Goz), 0.9f, 9f, 1f, false); BebekleriCevir("BebekOdasi");
            besikGuc = 1f; yield return B(1.2f); Ses.Nokta("Cocuk_Gulme", new Vector3(20f, 5.2f, 5.5f), 1f, 22f);
            var k = Kapi.Bul("Cocuk_Bebek"); if (k != null && k.acik) k.Carp();
            yield return B(2f); P.Kork(0.7f); Isik.Titret("BebekOdasi", 1.6f);
        }

        // Cati arasi: sac alininca emekleyerek gelir
        IEnumerator CatiKovalama()
        {
            yield return B(1f); Ses.Nokta("Kemik_1", new Vector3(19.5f, 8.4f, 6f), 1f, 22f, 0.9f, false); H.Kaybol(99f);
            yield return B(1.7f); Ses.Nokta("Kemik_2", new Vector3(18f, 8.4f, 6.5f), 1f, 24f, 1f, false);
            if (H.Belir(CatiDogus(), HayaletDurum.Dolas))
            {
                H.avda = true; H.emekler = true; H.KovalamayaBasla(true); Arayuz.Mesaj("KAÇ!", 3f);
                Gizle("ortulu_1");
                for (float t = 0f; t < 50f; t += Time.deltaTime)
                {
                    if (!H.EvdeGeziyor || (!Odada("CatiArasi") && !Odada("CatiMerdiven"))) break;
                    if (H.durum == HayaletDurum.Dolas || H.durum == HayaletDurum.Ara) { H.emekler = true; H.KovalamayaBasla(false); }
                    yield return null;
                }
                if (H.durum != HayaletDurum.Yakala && H.durum != HayaletDurum.Sahne) { H.Kaybol(22f * O.ZorDinlenme); var k = Kapi.Bul("UstKoridor_Cati"); if (k != null && k.acik && Odada("UstKoridor")) { yield return B(0.4f); k.Carp(); } }
            }
            O.Kaydet();
        }

        // Yuva her oyunda baska yerde: o, merdivene oyuncudan uzak bir kosede belirir ki kacmak hep mumkun olsun
        static readonly Vector3[] catiKose = { new Vector3(18.2f, 7.65f, 8.2f), new Vector3(11f, 7.65f, 9f), new Vector3(9.4f, 7.65f, 13.2f), new Vector3(9.6f, 7.65f, 3.4f), new Vector3(15f, 7.65f, 2.6f) };
        Vector3 CatiDogus()
        {
            var cik = new Vector3(19f, 4.05f, 10.1f); float ben = YolBoyu(P.transform.position, cik), enP = -99f; var en = catiKose[1];
            foreach (var p in catiKose)
            {
                float u = (p - P.transform.position).magnitude, y = YolBoyu(p, cik); if (u < 4.5f || y > 90f) continue;
                float puan = Mathf.Min(y - ben, 3f) * 2f - Mathf.Abs(u - 6.5f); if (puan > enP) { enP = puan; en = p; }
            }
            return en;
        }

        NavMeshPath olcuYol;
        float YolBoyu(Vector3 a, Vector3 b)
        {
            if (olcuYol == null) olcuYol = new NavMeshPath();
            if (!NavMesh.SamplePosition(a, out var v, 1.2f, NavMesh.AllAreas) || !NavMesh.CalculatePath(v.position, b, NavMesh.AllAreas, olcuYol) || olcuYol.status != NavMeshPathStatus.PathComplete) return 99f;
            float t = 0f; var k = olcuYol.corners; for (int i = 1; i < k.Length; i++) t += Vector3.Distance(k[i - 1], k[i]); return t;
        }

        // ------------------------------------------------------------------ CATI ANAHTARI: bes yerden birinde, her birinin korkusu ayri
        void CatiAnahtari(string mesaj) { O.Bayrak("al_anahtar_cati"); O.Al("anahtar_cati"); P.kilitli = false; Arayuz.Mesaj(mesaj, 5f); O.Kaydet(); }

        IEnumerator BesikteAra()
        {
            var y = Yer("besik", P.Goz); P.kilitli = true; besikGuc = 1f; Ses.Nokta("Gicirti_4", y, 0.8f, 9f, 1.2f, false);
            yield return B(1.1f); P.Sars(0.4f); P.Kork(0.7f); Ses.Nokta("Bebek_Aglama", y, 0.9f, 14f, 1f, false);
            CatiAnahtari("Yastığın altındaki küçük el parmağını bıraktı. Avucunda bir anahtar var.");
            yield return B(3.6f); P.fenerBozuk = 0.9f; BebekleriCevir("BebekOdasi"); Ses.Nokta("Mirilti", P.Goz - P.Bakis * 1.6f, 0.8f, 8f, 1f, false); P.Kork(0.6f);
        }

        IEnumerator PiyanodaAra()
        {
            var y = Yer("piyano", P.Goz); P.kilitli = true; Ses.Nokta("Piyano_Tel", y, 0.9f, 14f, 1f, false);
            yield return B(1.1f); P.Sars(0.5f); P.Kork(0.7f); Ses.Nokta("Piyano_Vurus", y, 1f, 22f, 1f, false);
            CatiAnahtari("Teller parmaklarına dolandı, sonra gevşedi. Avucunda bir anahtar var."); Oynat(PiyanoSonra(), false);
        }

        // Yanindan uzaklasinca piyano kendi kendine calar
        IEnumerator PiyanoSonra()
        {
            for (float t = 0f; t < 45f && Uzak("piyano") < 3.4f; t += Time.deltaTime) yield return null;
            yield return B(1.4f); Ses.Nokta("Piyano_Ninni", Yer("piyano", P.Goz), 1f, 28f, 1f, false); P.Kork(0.5f);
        }

        IEnumerator PaltodaAra()
        {
            var y = Yer("palto_antre", P.Goz); P.kilitli = true; Ses.Nokta("Kumas", y, 0.9f, 8f, 1f, false);
            yield return B(1.1f); P.Sars(0.4f); P.Kork(0.8f); Ses.Nokta("Nefes_Hayalet", y, 1f, 9f, 1f, false);
            CatiAnahtari("Cepteki el seninkini sıktı, sonra avucuna bir anahtar bıraktı.");
            yield return B(3.4f); Ses.Nokta("Kumas", y, 0.8f, 9f, 0.85f, false); yield return B(0.8f); Fisilda(2);
        }

        IEnumerator OcaktaAra()
        {
            var y = Yer("ocak", P.Goz); y.y = P.Goz.y - 0.5f; P.kilitli = true; Ses.Nokta("Kumas", y, 0.7f, 8f, 0.7f, false);
            yield return B(1.1f); P.Sars(0.4f); P.Kork(0.8f); P.fenerBozuk = 1.6f; Ses.Nokta("Nefes_Hayalet", y, 1f, 9f, 0.85f, false);
            CatiAnahtari("Küllerin içinden biri yüzüne üfledi. Avucunda bir anahtar var.");
            yield return B(4.4f); Ses.Nokta("Caydanlik", y + Vector3.up * 0.4f, 0.9f, 20f, 1f, false); yield return B(1.6f); Arayuz.Altyazi("[Soğuk ocakta çaydanlık ötüyor]", 3f); P.Kork(0.5f);
        }

        IEnumerator KuveteUzan()
        {
            P.kilitli = true; Ses.Nokta("Su_1", Yer("kuvet", P.Goz), 0.9f, 10f, 1f, false);
            yield return B(1.1f); P.Sars(0.5f); P.Kork(0.7f); Ses.Nokta("Su_2", Yer("kuvet", P.Goz), 1f, 12f, 0.85f, false);
            CatiAnahtari("Suyun dibindeki el seni bıraktı. Avucunda bir anahtar var.");
            yield return B(3.2f); Ses.Nokta("Ayna_Tini", Yer("ayna_banyo", P.Goz), 1f, 12f, 1f, false);
            yield return B(1.5f); if (!Oldu("olay_ayna")) Arayuz.Mesaj("Aynadan bir ses geldi.");
        }

        // Yalniz aynada gorunur: arkani donersen kimse yoktur
        IEnumerator AynaKorku()
        {
            if (H.EvdeGeziyor) H.Kaybol(30f);
            var a = Yer("ayna_banyo", P.Goz + P.Bakis); var y = P.transform.position - new Vector3(a.x, P.transform.position.y, a.z); y.y = 0f;
            var p = P.transform.position + y.normalized * 0.95f + P.transform.right * 0.16f;
            H.Sahne(p, Yon(p, a), "Bekle"); H.KatmanAyarla(Katman.SadeceAyna);
            Ses.Duz("Mirilti", 0.5f);
            for (float t = 0f; t < 3.4f; t += Time.deltaTime) { if (t > 0.9f && !Bakiyor("ayna_banyo", 0.6f, 5f)) break; if (t > 2.2f) H.Yuz(Mathf.Clamp01((t - 2.2f) * 1.4f)); yield return null; }
            Ses.Duz("Cam_Kirilma", 0.5f); Ses.Duz("Vurus_4", 1f); P.Kork(1f); P.Sars(0.6f); P.fenerBozuk = 1f; if (Efekt.I != null) Efekt.I.Darbe(0.8f);
            yield return B(0.2f); H.SahneBitir(26f * O.ZorDinlenme);
        }

        // ------------------------------------------------------------------ SON BOLUM
        IEnumerator TasKapi()
        {
            O.Bayrak("emanet3"); if (H.EvdeGeziyor) H.Kaybol(40f);
            yield return B(1.5f); Ses.Duz("Tas_Kapi", 1f);
            for (float t = 0f; t < 4.5f; t += Time.deltaTime) { P.Sars(0.32f); yield return null; }
            var k = Kapi.Bul("Mahzen_Gizli"); if (k != null) { k.KilidiAc(); k.Ac(5f, 1f, false); }
            Isik.Titret("", 1.2f); Ses.Duz("Ampul_Titre", 0.8f); yield return B(1.2f);
            ElektrikAyarla(false); Ses.Duz("Elektrik_Git", 1f); Isik.MumYak("GizliOda");
            yield return B(1.4f); Fisilda(2, 1f); O.Kaydet(); GorevGuncelle(true);
            H.avda = true; H.geriDon = 16f * O.ZorDinlenme;
        }

        IEnumerator GizliGiris()
        {
            O.Bayrak("gizli_oda"); H.Kaybol(999f); H.avda = false;
            var k = Kapi.Bul("Mahzen_Gizli"); yield return B(1.6f); if (k != null) k.Kapat(3f);
            Isik.MumYak("GizliOda"); yield return B(1.2f); Fisilda(6, 1f); O.Kaydet();
        }

        IEnumerator Sunak()
        {
            O.Bayrak("sunak"); P.kilitli = true; O.durum = Durum.Sahne; Arayuz.I.HudGoster(false);
            foreach (var s in new[] { "sunak_cuvaldiz", "sunak_kurdele", "sunak_sac" }) { Goster(s); Ses.Duz("Esya_Al", 0.7f); yield return B(0.75f); }
            O.k.canta.Clear();
            yield return B(0.8f); Ses.Duz("Yukselis", 0.8f); Isik.Titret("GizliOda", 2f); Ses.Nokta("Zincir_1", new Vector3(12.2f, -2.6f, 6.6f), 1f, 12f, 1f, false);
            var yer = new Vector3(12.42f, -3.4f, 6.55f); H.Sahne(yer, Yon(yer, P.transform.position), "Cokmus"); P.fenerBozuk = 0f;
            yield return B(1.2f); Ses.Nokta("Aglama", yer + Vector3.up, 1f, 14f, 1f, false);
            yield return P.BakZorla(yer + Vector3.up * 0.85f, 1.5f, false);
            yield return B(3.2f);
            Arayuz.I.SecimAc("<size=48>E   İğneyi yakasına tak</size>\n<size=27>Bağ yeniden kurulur. Bir daha kimseye dokunamaz.</size>", "<size=48>Q   İğneyi kır</size>\n<size=27>Bağ çözülür. Doksan altı yıl sonra serbest kalır.</size>", () => Oynat(SonBagla()), () => Oynat(SonSerbest()));
        }

        IEnumerator SonBagla()
        {
            Ses.Nokta("Zincir_2", H.transform.position + Vector3.up, 1f, 16f, 1f, false); H.Anim("Baglan", 1f, 0.35f);
            yield return B(0.8f); H.Yuz(1f); Ses.Nokta("Ciglik_3", H.Kafa, 1f, 40f, 0.9f, false); P.Sars(1f); if (Efekt.I != null) Efekt.I.Darbe(1f);
            for (float t = 0f; t < 2.9f; t += Time.deltaTime) { P.Sars(0.55f); P.BakHemen(H.Kafa); yield return null; }
            H.Yuz(0f); H.Anim("Cokmus", 1f, 0.8f); Isik.MumSondur(new Vector3(12f, -3f, 6f), 9f);
            yield return B(2.4f); Ses.Duz("Nine_Son", 1f); Arayuz.Altyazi("“Hakkını helal et, evladım. Bitti artık.”", 5f);
            yield return B(5.2f);
            yield return Bitir("BAĞLANDI", Metinler.SonBagli, "Son_Karanlik");
        }

        IEnumerator SonSerbest()
        {
            Ses.Duz("Civi_Kirildi", 1f); P.Sars(0.8f); yield return B(0.7f); Ses.Nokta("Zincir_2", H.transform.position, 1f, 16f, 0.8f, false); Ses.Duz("Tas_Kapi", 0.5f);
            H.Anim("Bekle", 1f, 1.8f); yield return B(2.6f);
            Ses.Nokta("Son_Fisilti", H.Kafa, 1f, 12f, 1f, false); Arayuz.Altyazi("<i>“Teşekkür ederim, evladım.”</i>", 4.5f);
            for (float t = 0f; t < 3.6f; t += Time.deltaTime) { P.BakHemen(H.Kafa); yield return null; }
            var k = Kapi.Bul("Mahzen_Gizli"); if (k != null) { k.KilidiAc(); k.Ac(2.5f); }
            H.Anim("Suzul", 1f, 0.7f); var b = H.transform.position; var h = new Vector3(12f, -3.4f, 9.6f); float yaw = H.transform.eulerAngles.y;
            for (float t = 0f; t < 1f; t += Time.deltaTime / 5f)
            {
                H.transform.SetPositionAndRotation(Vector3.Lerp(b, h, Mathf.SmoothStep(0f, 1f, t)), Quaternion.Euler(0f, Mathf.LerpAngle(yaw, Yon(b, h), Mathf.Clamp01(t * 3f)), 0f)); P.BakHemen(H.Kafa); yield return null;
            }
            if (Hava.I != null) Hava.I.firtina = false;
            yield return Bitir("SERBEST", Metinler.SonSerbest, "Son_Huzur");
        }

        IEnumerator Bitir(string baslik, string[] satirlar, string muzik)
        {
            O.durum = Durum.Son; Arayuz.I.Karart(1f, 2.2f); Ses.I.ortamCarpan = 0.15f; Ses.Muzik(muzik, false);
            yield return B(2.6f); H.SahneBitir(999f); H.avda = false; Oyun.KayitSil();
            PlayerPrefs.SetInt("kk_son_" + baslik, 1); PlayerPrefs.Save();
            yield return Arayuz.I.SonYazisi(baslik, satirlar);
            O.MenuyeDon();
        }

        // ================================================================== kendi kendine hareket eden esyalar
        class Sallanan { public Transform t; public Quaternion ilk; public Vector3 eksen; public float aci, hiz, faz, guc; public System.Func<float> hedef; }
        readonly List<Sallanan> sallananlar = new List<Sallanan>();
        readonly List<Kimlik> bakanlar = new List<Kimlik>(); readonly Dictionary<Kimlik, float> gorunmez = new Dictionary<Kimlik, float>();
        bool nineSallan = true, kutuCaliyor; AudioSource nineSes, kutuSes; float besikGuc, atGuc, bakanTara;
        Transform plak, balerin;

        Sallanan Salla(string id, string parca, Vector3 eksen, float aci, float hiz, System.Func<float> hedef)
        {
            var k = E(id); if (k == null) return null;
            var t = parca == null ? k.transform : k.Parca(parca); if (t == null) return null;
            var s = new Sallanan { t = t, ilk = t.localRotation, eksen = eksen, aci = aci, hiz = hiz, hedef = hedef }; sallananlar.Add(s); return s;
        }

        void CanliEsyaKur()
        {
            Salla("saat_antre", "Sarkac", Vector3.forward, 5.5f, 3.14f, () => 1f);
            Salla("sandalye_nine", null, Vector3.right, 4.6f, 2.85f, () => nineSallan ? 1f : 0f); Salla("nine_a", null, Vector3.right, 4.6f, 2.85f, () => nineSallan ? 1f : 0f);
            Salla("sallanan_at", null, Vector3.forward, 7.5f, 3.8f, () => atGuc); Salla("besik", null, Vector3.right, 7f, 3.1f, () => besikGuc);
            Salla("sandalye_cati", null, Vector3.right, 4f, 2.6f, () => P.oda == "CatiArasi" && !Bakiyor("sandalye_cati", 0.75f, 12f) ? 1f : 0f);
            Salla("sandalye_bebek", null, Vector3.right, 4f, 2.6f, () => besikGuc);
            plak = Parca("gramofon", "Plak"); balerin = Parca("muzik_kutusu", "Balerin");

            // donen sesler
            var k = E("saat_antre"); if (k != null) Ses.Dongu("Saat_Tik", k.transform, 0.5f, 9f);
            k = E("nine_a"); if (k != null && !Oldu("gunluk")) nineSes = Ses.Dongu("Sandalye_Salla", k.transform, 0.8f, 11f);
            k = E("kazan"); if (k != null) Ses.Dongu("Kazan", k.transform, 0.7f, 11f, 1.2f);
            k = E("masa_mutfak"); if (k != null) Ses.Dongu("Sinek", k.transform, 0.4f, 5f);
            foreach (var i in Isik.Hepsi) if (i.tur == IsikTur.Ates) Ses.Dongu("Ates", i.transform, 0.8f, 9f, 1f);

            foreach (var e in esya.Values) if (e.model.StartsWith("Manken") || e.model.StartsWith("Bebek_") && e.model != "Bebek_Evi") { bakanlar.Add(e); gorunmez[e] = 0f; }
            if (E("ortulu_1") != null) { bakanlar.Add(E("ortulu_1")); gorunmez[E("ortulu_1")] = 0f; }
        }

        void CanliEsyaGuncelle(float dt)
        {
            foreach (var s in sallananlar)
            {
                if (s.t == null || !s.t.gameObject.activeInHierarchy) continue;
                s.guc = Mathf.MoveTowards(s.guc, s.hedef(), dt * 0.55f); if (s.guc <= 0.001f && s.faz == 0f) continue;
                s.faz += dt * s.hiz; if (s.guc <= 0.001f) s.faz = 0f;
                s.t.localRotation = s.ilk * Quaternion.AngleAxis(Mathf.Sin(s.faz) * s.aci * s.guc, s.eksen);
            }
            if (caliyor && plak != null) plak.Rotate(0f, 470f * dt, 0f, Space.Self);
            if (kutuCaliyor && balerin != null) balerin.Rotate(0f, 60f * dt, 0f, Space.Self);
            atGuc = Mathf.MoveTowards(atGuc, 0f, dt * 0.07f); besikGuc = Mathf.MoveTowards(besikGuc, 0f, dt * 0.05f);

            // Bakmadigin zaman sana donen mankenler ve bebekler
            bakanTara -= dt; if (bakanTara > 0f || !Oyunda) return; bakanTara = 0.25f;
            for (int i = gecilen.Count - 1; i >= 0; i--) if (gecilen[i] == null || Vector3.Distance(gecilen[i].transform.position, P.transform.position) > 1.3f) { if (gecilen[i] != null && P.cc != null) Physics.IgnoreCollision(gecilen[i], P.cc, false); gecilen.RemoveAt(i); }
            foreach (var k in bakanlar)
            {
                if (k == null || !k.gameObject.activeInHierarchy) continue;
                var d = P.transform.position - k.transform.position; if (Mathf.Abs(d.y) > 1.5f || d.sqrMagnitude > 64f || k.oda != P.oda) { gorunmez[k] = 0f; continue; }
                bool gorur = P.Goruyor(k.DunyaMerkez, 0.42f, 12f);
                gorunmez[k] = gorur ? 0f : gorunmez[k] + 0.25f;
                if (gorunmez[k] < 1.6f) continue;
                gorunmez[k] = Random.Range(-3f, 0f); d.y = 0f; float u = d.magnitude; if (u < 0.6f) continue;
                bool manken = k.model.StartsWith("Manken"), ort = k.id == "ortulu_1";
                if (k.id == "bebek_kurdele" || k.oda == "GizliOda") continue;
                k.transform.rotation = Quaternion.Euler(0f, Yon(k.transform.position, P.transform.position) + 180f, 0f);     // modellerin onu -Z
                if (!Oldu("al_fener")) continue;
                if ((ort && u > 2.4f) || (manken && u > 2.6f && Random.value < 0.35f))
                {
                    var h = k.transform.position + d.normalized * (ort ? 0.9f : 0.35f);
                    if (NavMesh.SamplePosition(h, out var v, 0.3f, NavMesh.AllAreas) && Mathf.Abs(v.position.y - k.transform.position.y) < 0.2f) { k.transform.position = new Vector3(v.position.x, k.transform.position.y, v.position.z); if (ort || Random.value < 0.3f) Ses.Nokta("Gicirti_" + Random.Range(1, 5), k.DunyaMerkez, 0.45f, 9f); }
                }
            }
        }

        // Oyuncu mankene yaslanirsa manken gicirdayarak geri kayar; kosede sikisirsa yanindan gecilir. Boylece hicbir zaman yolu kapatamaz
        float itSes, itSikis; readonly List<Collider> gecilen = new List<Collider>();
        public void Itildi(Collider c, Vector3 yon)
        {
            var k = c.GetComponentInParent<Kimlik>(); if (k == null || !(k.model.StartsWith("Manken") || k.id == "ortulu_1")) return;
            var d = k.transform.position - P.transform.position; d.y = yon.y = 0f; d = (d.normalized + yon.normalized).normalized; if (d.sqrMagnitude < 0.5f) return;
            float y = 1.5f * Time.deltaTime;
            if (!Physics.SphereCast(k.transform.position + Vector3.up * 0.8f, 0.2f, d, out _, y + 0.05f, Katman.KatiMaske, QueryTriggerInteraction.Ignore)) { k.transform.position += d * y; itSikis = 0f; }
            else if ((itSikis += Time.deltaTime) > 0.3f) { itSikis = 0f; Physics.IgnoreCollision(c, P.cc, true); if (!gecilen.Contains(c)) gecilen.Add(c); }
            if (Time.time > itSes) { itSes = Time.time + 1.2f; Ses.Nokta("Gicirti_" + Random.Range(1, 5), k.DunyaMerkez, 0.5f, 9f, 1.1f, false); }
        }

        void BebekleriCevir(string oda)
        {
            foreach (var k in bakanlar) if (k != null && k.oda == oda && k.model.StartsWith("Bebek_") && k.id != "bebek_kurdele") k.transform.rotation = Quaternion.Euler(0f, Yon(k.transform.position, P.transform.position) + 180f, 0f);
        }

        IEnumerator MankenSay() { yield return B(1.5f); Ses.Nokta("Gicirti_1", P.Goz - P.Bakis * 1.6f, 0.8f, 8f, 1f, false); foreach (var id in new[] { "manken_1", "manken_2", "manken_3" }) { var k = E(id); if (k != null && !P.Goruyor(k.DunyaMerkez, 0.45f, 12f)) k.transform.rotation = Quaternion.Euler(0f, Yon(k.transform.position, P.transform.position) + 180f, 0f); } }

        IEnumerator AtSallanir()
        {
            var k = E("sallanan_at"); if (k == null) yield break;
            atGuc = 1f; var a = Ses.Dongu("At_Salla", k.transform, 0.8f, 11f);
            while (atGuc > 0.05f) { if (Uzak("sallanan_at") < 1.6f) atGuc = Mathf.Min(atGuc, 0.12f); yield return null; }
            atGuc = 0f; if (a != null) Destroy(a.gameObject); yield return B(1.5f); Ses.Nokta("Gulme_1", P.Goz - P.Bakis * 1.5f, 0.6f, 7f);
        }

        // Koridorun karanlik ucundan bir top yuvarlanir
        IEnumerator TopYuvarlanir()
        {
            var k = E("top"); if (k == null) yield break;
            var b = new Vector3(Mathf.Min(21f, P.transform.position.x + 9f), 4.0f, 10.35f); var h = new Vector3(P.transform.position.x + 1.4f, 4.0f, 9.95f);
            k.transform.SetParent(null, true); Ses.Nokta("Top_Sek", b, 1f, 18f, 1f, false); yield return B(0.5f);
            float yol = Vector3.Distance(b, h), hiz = 3.4f, git = 0f; var y = (h - b).normalized; var eks = Vector3.Cross(Vector3.up, y);
            var m = k.transform; var don = m.rotation;
            while (git < yol)
            {
                hiz = Mathf.Max(0.25f, hiz - Time.deltaTime * 0.62f); git += hiz * Time.deltaTime; don = Quaternion.AngleAxis(hiz * Time.deltaTime / 0.11f * Mathf.Rad2Deg, eks) * don;
                var o = b + y * Mathf.Min(git, yol) + Vector3.up * 0.11f; m.rotation = don; m.position = o - don * Vector3.up * 0.11f; if (hiz <= 0.26f) break; yield return null;
            }
            yield return B(1f); Ses.Nokta("Cocuk_Gulme", b + Vector3.up, 0.9f, 20f); P.Kork(0.45f);
        }

        IEnumerator BesikSallanir() { besikGuc = 1f; Ses.Nokta("Gicirti_4", Yer("besik", P.Goz), 0.7f, 9f, 1.1f, false); yield return B(3f); Ses.Nokta("Gicirti_3", Yer("besik", P.Goz), 0.6f, 9f, 1.1f, false); }

        IEnumerator MuzikKutusuBaslar()
        {
            yield return B(3f); var k = E("muzik_kutusu"); if (k == null) yield break;
            kutuCaliyor = true; kutuSes = Ses.Dongu("Muzik_Kutusu", k.transform, 1f, 22f, 1f);
        }

        void MuzikKutusuKapat()
        {
            kutuCaliyor = false; if (kutuSes != null) Destroy(kutuSes.gameObject); Ses.Nokta("Dolap_Kapat", Yer("muzik_kutusu", P.Goz), 0.6f, 8f, 1.6f, false); Oynat(KutuSonra(), false);
        }
        IEnumerator KutuSonra() { yield return B(1.8f); Ses.Nokta("Mirilti", P.Goz - P.Bakis * 1.8f, 0.7f, 8f, 1f, false); P.Kork(0.5f); }

        IEnumerator GiyinmeAyna() { yield return B(2f); Ses.Nokta("Ayna_Tini", Yer("ayna_giyinme", P.Goz), 0.8f, 10f, 0.9f, false); }

        IEnumerator CatiGiris() { yield return B(1.5f); Ses.Nokta("Ust_Suru", new Vector3(12f, 8f, 5f), 0.9f, 20f, 0.9f, false); yield return B(3f); Ses.Nokta("Karga", new Vector3(19f, 10f, 12f), 0.8f, 22f, 1f, false); }

        // ================================================================== rastgele korkutmalar
        int sonRastgele = -1;

        void Rastgele()
        {
            if (Odada("Bahce")) return;
            for (int deneme = 0; deneme < 6; deneme++)
            {
                int i = Random.Range(0, 11); if (i == sonRastgele) continue;
                if (RastgeleYap(i)) { sonRastgele = i; return; }
            }
        }

        bool RastgeleYap(int i)
        {
            var o = P.transform.position; bool ust = o.y > 3f && o.y < 7f, zemin = o.y > -0.6f && o.y < 1.5f, bod = o.y < -1f;
            var yan = o + Quaternion.Euler(0, Random.Range(0, 360f), 0) * Vector3.forward * Random.Range(3.5f, 7f) + Vector3.up;
            switch (i)
            {
                case 0: if (o.y > 7f) return false; Ses.Nokta("Ust_Adimlar_" + Random.Range(1, 3), o + Vector3.up * (bod ? 3.3f : 3.8f) + (yan - o) * 0.25f, 1f, 15f, Random.Range(0.92f, 1.04f), false); return true;
                case 1: Ses.Nokta(Ses.Sec("Gicirti", 4), yan, 0.9f, 15f, Random.Range(0.85f, 1.05f)); return true;
                case 2: return KapiOyunu();
                case 3: Fisilda(Random.Range(1, 11), 0.8f); return true;
                case 4: P.fenerBozuk = Random.Range(0.7f, 1.5f); Isik.Titret(P.oda, 1.8f); Ses.Duz("Ampul_Titre", 0.4f); return true;
                case 5: if (bod || Hava.I == null) return false; Hava.I.Cak(1f, 0.25f); return true;
                case 6: if (!zemin) return false; Ses.Nokta(Random.value < 0.5f ? "Bebek_Aglama" : "Aglama", new Vector3(16f, 5f, 2f), 0.95f, 36f); return true;
                case 7: Ses.Nokta(Ses.Sec("Tirmalama", 2), yan, 0.8f, 12f); return true;
                case 8: Ses.Nokta(Random.value < 0.5f ? "Porselen" : "Esya_Dusme", yan + (yan - o) * 0.6f, 0.9f, 19f); O.Gurultu(yan, 5f); return true;
                case 9: if (H.Gorunur) return false; Isik.MumSondur(o, 5f); Ses.Nokta(Ses.Sec("Gulme", 3), yan, 0.55f, 16f, 0.95f); return true;
                case 10: if (H.Gorunur || !Oldu("guc") || (H.avda && H.geriDon < 7f)) return false; Oynat(Goz()); return true;
            }
            return false;
        }

        // Yakindaki bir kapi kendiliginden aralanir ya da carpar
        bool KapiOyunu()
        {
            foreach (var k in Kapi.Hepsi)
            {
                if (k == null || !k.AnaKanat || k.kilitli || k.Hareketli) continue;
                float u = Vector3.Distance(k.Orta, P.Goz); if (u < 3f || u > 9f || P.Goruyor(k.Orta, 0.55f, 12f) || Mathf.Abs(k.Orta.y - P.Goz.y) > 1.6f) continue;
                if (k.acik) { k.Carp(); P.Kork(0.6f); } else k.Ac(4f, 0.4f);
                return true;
            }
            return false;
        }

        // Karanligin icinde bir an gorunup kaybolur
        IEnumerator Goz()
        {
            var o = P.transform.position; var ileri = P.transform.forward;
            for (int i = 0; i < 10; i++)
            {
                var h = o + Quaternion.Euler(0f, Random.Range(-28f, 28f), 0f) * ileri * Random.Range(6f, 10f);
                if (!NavMesh.SamplePosition(h, out var v, 0.8f, NavMesh.AllAreas) || Mathf.Abs(v.position.y - o.y) > 0.5f || !P.Goruyor(v.position + Vector3.up * 1.6f, 0.7f, 12f)) continue;
                P.fenerBozuk = 0.85f; Isik.Titret(P.oda, 2f); yield return B(0.4f);
                H.Sahne(v.position, Yon(v.position, o), "Bekle"); yield return B(1.15f); Ses.Duz("Vurus_1", 0.4f); P.Kork(0.6f);
                P.fenerBozuk = 0.8f; yield return B(0.35f); H.SahneBitir(H.avda ? 14f : 18f); yield break;
            }
        }
    }
}
