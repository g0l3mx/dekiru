using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;
using Random = UnityEngine.Random;

namespace KaraKonak
{
    // Hikayeyi yoneten sinif: gorevler, esyalarin ne ise yaradigi, korkutma sahneleri.
    // Neden tek dosya: "su odaya girince ne olsun?" sorusunun cevabi hep burada.
    public partial class Yonetmen : MonoBehaviour
    {
        [NonSerialized] public float gerilim;
        [NonSerialized] public Degisim deg = new Degisim(0, null);      // evin bu oyundaki hali: esyalarin yeri, sifre, ipuclari

        public static readonly Dictionary<string, string> EsyaAdi = new Dictionary<string, string>
        {
            ["anahtar_bodrum"] = "Bodrum anahtarı", ["anahtar_nine"] = "Ninenin odasının anahtarı", ["anahtar_cati"] = "Çatı arasının anahtarı",
            ["sigorta"] = "Yedek sigorta", ["cuvaldiz"] = "Demir çuvaldız", ["kurdele"] = "Al kurdele", ["sac"] = "Saç tutamı"
        };

        static Oyun O => Oyun.I;
        static Oyuncu P => Oyuncu.I;
        static Hayalet H => Hayalet.I;
        static IsikYoneticisi Isik => IsikYoneticisi.I;

        readonly Dictionary<string, Kimlik> esya = new Dictionary<string, Kimlik>();
        readonly List<Olay> olaylar = new List<Olay>();
        int mesgul;                                     // calisan buyuk sahne sayisi
        float tara, rastgele = 45f;

        class Olay { public string ad; public Func<bool> kosul; public Func<IEnumerator> sahne; public bool yalniz; }

        // ------------------------------------------------------------------ kisa yollar
        public Kimlik E(string id) => esya.TryGetValue(id, out var k) ? k : null;
        void Gizle(string id) { var k = E(id); if (k != null) k.gameObject.SetActive(false); }
        void Goster(string id) { var k = E(id); if (k != null) k.gameObject.SetActive(true); }
        Vector3 Yer(string id, Vector3 yoksa) { var k = E(id); return k != null ? k.DunyaMerkez : yoksa; }
        Transform Parca(string id, string ad) { var k = E(id); return k != null ? k.Parca(ad) : null; }
        static WaitForSeconds B(float s) => new WaitForSeconds(s);
        bool Oldu(string b) => O.Oldu(b);
        bool Oyunda => O.durum == Durum.Oynaniyor;
        bool GucVar => Oldu("guc") && !Oldu("emanet3");

        void Etk(string id, Func<string> yazi, Action eylem, Func<bool> etkin = null) { var k = E(id); if (k != null) Etkilesim.Kur(k.gameObject, yazi, eylem, etkin); }
        void Etk(string id, string yazi, Action eylem, Func<bool> etkin = null) => Etk(id, () => yazi, eylem, etkin);

        // Sahneleri hataya karsi korur: biri bozulursa oyun kilitlenmez
        IEnumerator Guvenli(IEnumerator s, bool buyuk)
        {
            if (buyuk) mesgul++;
            while (true)
            {
                object sonraki;
                try { if (!s.MoveNext()) break; sonraki = s.Current; }
                catch (Exception e) { Debug.LogException(e); if (P != null) { P.kilitli = false; P.bakisKilitli = false; } if (O.durum == Durum.Sahne) O.durum = Durum.Oynaniyor; break; }
                yield return sonraki;
            }
            if (buyuk) mesgul = Mathf.Max(0, mesgul - 1);
        }

        void Oynat(IEnumerator s, bool buyuk = true) => StartCoroutine(Guvenli(s, buyuk));
        void Ekle(string ad, Func<bool> kosul, Func<IEnumerator> sahne, bool yalniz = true) => olaylar.Add(new Olay { ad = ad, kosul = kosul, sahne = sahne, yalniz = yalniz });

        public void Fisilda(int n, float guc = 0.85f)
        {
            float y = Random.value < 0.5f ? -1f : 1f;
            Ses.Nokta("Fisilti_" + n, P.Goz - P.Bakis * 0.45f + P.transform.right * 0.4f * y, guc, 7f, 1f, false);
            Arayuz.Altyazi("<i>" + Metinler.Fisiltilar[Mathf.Clamp(n - 1, 0, Metinler.Fisiltilar.Length - 1)] + "</i>", 2.8f);
        }

        // ================================================================== baslangicta her esyaya gorevini ver
        public void Kur()
        {
            foreach (var k in FindObjectsByType<Kimlik>(FindObjectsInactive.Include, FindObjectsSortMode.None)) if (!string.IsNullOrEmpty(k.id)) esya[k.id] = k;

            foreach (var k in new List<Kimlik>(esya.Values))
            {
                string id = k.id;
                switch (k.tur)
                {
                    case "not": Etk(id, "Oku", () => NotOku(id)); break;
                    case "pil": Etk(id, "Pili al", () => { Topla(id, "Esya_Al"); P.yedekPil++; Arayuz.I.PilGoster(); Arayuz.Mesaj("Yedek pil aldın  (R ile takılır)"); }); break;
                    case "civi": Etk(id, "Demir çiviyi al", () => { Topla(id, "Civi_Al"); P.civi++; Arayuz.I.PilGoster(); Arayuz.Mesaj(P.civi == 1 ? "Demir çivi. Seni yakalarsa bir kez kurtarır." : "Demir çivi ×" + P.civi); }); break;
                }
                if (k.sakla) DolapKur(k);
                if (k.elektrik && k.model.StartsWith("Lamba_")) LambaKur(k);
            }
            MerdivenAltiKur();

            Etk("fener", "El fenerini al", FenerAl);
            Etk("anahtar_bodrum", "Anahtarı al", () => { Topla("anahtar_bodrum", "Anahtar_Al"); O.Al("anahtar_bodrum"); Arayuz.Mesaj("Bodrum anahtarını aldın"); O.Kaydet(); Oynat(Tiklama()); });
            Etk("pano", PanoYazi, PanoKullan, () => !Oldu("guc") && !panoda);
            Etk("sigorta", "Sigortayı al", () => { Topla("sigorta", "Esya_Al"); O.Al("sigorta"); Arayuz.Mesaj("Yedek sigortayı aldın"); O.Kaydet(); Oynat(SigortaAlindi()); });
            Etk("gramofon", "Gramofonu durdur", () => Oynat(GramofonDur()), () => caliyor);
            Etk("tablo_kasa", () => Oldu("oku_not_kasa") ? "Tabloyu kenara çek" : "Tabloya bak", TabloKullan, () => !Oldu("tablo"));
            Etk("kasa", "Kasayı aç", () => Arayuz.I.KasaAc(KasaDene), () => Oldu("tablo") && !Oldu("kasa") && !tabloDonuyor);
            Etk("anahtar_nine", "Anahtarı al", () => { Topla("anahtar_nine", "Anahtar_Al"); O.Al("anahtar_nine"); Arayuz.Mesaj("Ninenin odasının anahtarını aldın"); O.Kaydet(); Oynat(TelefonCaldir(), false); }, () => Oldu("kasa"));
            Etk("telefon", () => telefonCaliyor ? "Telefonu aç" : "Telefona bak", () => { if (telefonCaliyor) Oynat(TelefonAc()); else { IpucuGor("telefon"); Arayuz.Mesaj("Ahizede ses yok. Kadranın ortasında “" + deg.numara + "” yazıyor.", 5f); } });
            Etk("gunluk", "Günlüğü oku", () => NotOku("gunluk"));
            Etk("cuvaldiz", () => Oldu("gunluk") ? "Çuvaldızı al" : "Çuvaldıza bak", () => EmanetAl("cuvaldiz"));
            Etk("bebek_kurdele", () => Oldu("gunluk") ? "Kurdeleyi çöz" : "Bebeğe bak", () => EmanetAl("kurdele"), () => !Oldu("al_kurdele"));
            Etk("sac_yuvasi", () => Oldu("gunluk") ? "Saç tutamını al" : "Yuvaya bak", () => EmanetAl("sac"), () => !Oldu("al_sac"));
            Etk("sunak", "Emanetleri sunağa koy", () => Oynat(Sunak()), () => Oldu("emanet3") && O.Var("cuvaldiz") && !Oldu("sunak"));
            Etk("muzik_kutusu", "Müzik kutusunu kapat", MuzikKutusuKapat, () => kutuCaliyor);
            Etk("kazan", "Kazana bak", () => Arayuz.Mesaj("Kapağın ardında kor var. Üç gündür kimse kömür atmamış."), () => !Oldu("guc"));
            Etk("saat_antre", "Saate bak", () => { IpucuGor("saat"); Arayuz.Mesaj("Saat " + deg.SaatYazi + ". Sarkaç sallanıyor ama yelkovan hiç ilerlemiyor.", 5f); });
            Etk("fici_tebesir", "Fıçıya bak", () => { IpucuGor("fici"); Arayuz.Mesaj("Kapağına tebeşirle “" + deg.fici + "” yazılmış.", 5f); }, () => deg.ipucu == "fici");

            // Cati anahtari her oyunda bu bes yerden birinde saklidir; otekiler yalniz bakilan esyadir
            AramaYeri("kuvet", "Kolunu suya daldır", "Küvete bak", () => Oldu("al_anahtar_cati") && deg.cati == "kuvet" ? "Su durulmuş. Dipte tıpadan başka bir şey yok." : "Su kapkara. Dibi görünmüyor.", KuveteUzan);
            AramaYeri("besik", "Elini yastığın altına sok", "Beşiğe bak", BesikYazi, BesikteAra);
            AramaYeri("piyano", "Elini tellerin arasına sok", "Piyanoya bak", () => "Tuşların üstünde toz yok. Biri hâlâ çalıyor.", PiyanodaAra);
            AramaYeri("palto_antre", "Elini cebine sok", "Paltoya bak", () => "Ağır, nemli bir palto. Cepleri boş.", PaltodaAra);
            AramaYeri("ocak", "Küllerin altını yokla", "Ocağa bak", () => "Çaydanlık ılık.", OcaktaAra);

            CanliEsyaKur(); OlaylariKur();
        }

        // Kasanin sifresini tasiyan esyaya bakildi: gorev yazisi artik okunani hatirlatir
        void IpucuGor(string yer) { if (deg.ipucu == yer) O.Bayrak("gor_ipucu"); }

        string BesikYazi()
        {
            if (deg.ipucu != "besik") return "Boş. Yastık hâlâ sıcak.";
            IpucuGor("besik"); return "Başucuna kazınmış: “Elif, " + deg.DogumYazi + "”";
        }

        void AramaYeri(string id, string ara, string bak, Func<string> soz, Func<IEnumerator> sahne)
        {
            var k = E(id); if (k == null) return; Etkilesim e = null;
            bool Burada() => deg.cati == id && !Oldu("al_anahtar_cati");
            e = Etkilesim.Kur(k.gameObject, () => { e.basiliSure = Burada() ? 1.8f : 0f; return Burada() ? ara + "  (basılı tut)" : bak; }, () => { if (Burada()) Oynat(sahne()); else Arayuz.Mesaj(soz(), 4.5f); });
        }

        void Topla(string id, string ses)
        {
            Ses.Duz(ses, 0.8f); Gizle(id); O.Bayrak("al_" + id); O.Gurultu(P.transform.position, 1.2f);
        }

        void NotOku(string id)
        {
            Arayuz.I.NotAc(id, () =>
            {
                bool ilk = !Oldu("oku_" + id); O.Bayrak("oku_" + id);
                if (!ilk) return;
                if (id == "gunluk") Oynat(NineDondu());
                else if (id == "not_mutfak") Oynat(UstteAglama(), false);
                else if (id == "not_kasa") O.Kaydet();
                else if (id == "not_doktor") Oynat(SandalyeSes(), false);
                else if (id == "not_dikis") Oynat(MankenSay(), false);
            });
        }

        // ------------------------------------------------------------------ saklanma yerleri
        void DolapKur(Kimlik k)
        {
            var s = k.gameObject.AddComponent<SaklanmaYeri>(); float d = k.boyut.z * 0.5f;
            s.ic = new Vector3(0f, 0f, -(d + 0.03f)); s.cikis = new Vector3(0f, 0.02f, -(d + 0.62f)); s.bakisAci = 180f; s.gozYuksek = 1.58f; s.aralikli = true;
            Etkilesim.Kur(k.gameObject, "Dolaba saklan", () => P.Saklan(s));
        }

        void MerdivenAltiKur()
        {
            var g = new GameObject("MerdivenAlti") { layer = Katman.Etkilesim }; g.transform.SetParent(transform, false); g.transform.position = new Vector3(10.78f, 0f, 7.95f);
            var c = g.AddComponent<BoxCollider>(); c.isTrigger = true; c.center = new Vector3(0f, 0.9f, 0.05f); c.size = new Vector3(0.66f, 1.7f, 1.1f);
            var s = g.AddComponent<SaklanmaYeri>(); s.ic = new Vector3(0f, 0f, 0.05f); s.cikis = new Vector3(0f, 0.02f, -1.45f); s.bakisAci = 180f; s.gozYuksek = 1.42f; s.aralikli = false;
            Etkilesim.Kur(g, "Merdiven altına saklan", () => P.Saklan(s));
        }

        // ------------------------------------------------------------------ lambalar
        void LambaKur(Kimlik k)
        {
            IsikKaynagi i = null; foreach (var a in Isik.Hepsi) if (a.esya == k.id) { i = a; break; }
            if (i == null) return;
            Etkilesim.Kur(k.gameObject, () => i.yanik ? "Lambayı kapat" : "Lambayı yak", () =>
            {
                Ses.Nokta("Fener_Tik", k.DunyaMerkez, 0.7f, 8f);
                if (GucVar && !i.bozuk) i.yanik = !i.yanik; else Arayuz.Mesaj("Yanmıyor.");
            });
        }

        void ElektrikAyarla(bool a) => Isik.ElektrikAyarla(a);

        void LambaPatlat(string oda, bool sesli)
        {
            int n = 0;
            foreach (var i in Isik.Hepsi)
            {
                if (i.tur != IsikTur.Ampul || i.oda != oda) continue;
                i.bozuk = true; if (sesli && n++ < 3) Ses.Nokta("Ampul_Patlama", i.transform.position, 0.9f, 22f, Random.Range(0.9f, 1.15f), false);
            }
        }

        // ================================================================== kayittaki olaylara gore evi hazirla
        public void DunyaUygula()
        {
            deg = new Degisim(O.k.tohum, EvVerisi.I != null ? EvVerisi.I.noktalar : null); deg.Uygula(E);
            SaatKur(); if (deg.ipucu == "fici") TebesirYaz("fici_tebesir", deg.fici);
            foreach (var kp in deg.AcikKapilar(Kapi.Hepsi)) kp.Hemen(true, deg.Aralik(kp.ad));

            foreach (var b in O.k.bayraklar) if (b.StartsWith("al_")) Gizle(b.Substring(3));
            Goster("fener"); if (Oldu("al_fener")) Gizle("fener");

            // kapilar
            foreach (var ad in new[] { "bodrum", "nine", "cati" }) if (Oldu("kilit_" + ad)) foreach (var kp in Kapi.Hepsi) if (kp.kilit == ad && kp.AnaKanat) kp.KilidiAc();
            var dis = Kapi.Bul("DisKapi"); if (dis != null) { if (Oldu("olay_kapi") && !Oldu("giris")) { dis.KilidiAc(); dis.Hemen(true); } else { dis.Hemen(false); dis.Kilitle(); } }
            if (Oldu("emanet3")) { var g = Kapi.Bul("Mahzen_Gizli"); if (g != null) { g.KilidiAc(); g.Hemen(true); } }

            // elektrik
            ElektrikAyarla(GucVar);
            if (!Oldu("giris")) Isik.ElektrikAyarla(true, i => i.oda == "Antre");
            if (Oldu("telefon")) LambaPatlat("ZeminKoridor", false);
            var kol = Parca("pano", "Kol"); if (kol != null) kol.localRotation = Quaternion.Euler(Oldu("guc") ? 0f : -128f, 0f, 0f);
            var s3 = Parca("pano", "Sigorta3"); if (s3 != null) s3.gameObject.SetActive(Oldu("sigorta_takildi"));
            var kpk = Parca("pano", "Kapak"); if (kpk != null) kpk.localRotation = Quaternion.Euler(0f, Oldu("pano_gor") ? 118f : 0f, 0f);

            // kasa
            var nk = E("not_kasa"); if (nk != null) nk.gameObject.SetActive(Oldu("guc"));
            if (Oldu("tablo")) TabloCevir(1f);
            var kk = Parca("kasa", "Kapi"); if (kk != null) { KadranBagla(kk); if (Oldu("kasa")) kk.localRotation = Quaternion.Euler(0f, 112f, 0f); }
            var an = E("anahtar_nine"); if (an != null) an.gameObject.SetActive(!Oldu("al_anahtar_nine"));

            // nine
            var na = E("nine_a"); if (na != null) na.gameObject.SetActive(!Oldu("gunluk")); var nb = E("nine_b"); if (nb != null) nb.gameObject.SetActive(Oldu("gunluk"));
            // emanetler
            if (Oldu("al_sac")) Gizle("sac_tutami");
            if (Oldu("al_kurdele")) Gizle("kurdele_bebek");
            foreach (var s in new[] { "sunak_cuvaldiz", "sunak_kurdele", "sunak_sac" }) { if (Oldu("sunak")) Goster(s); else Gizle(s); }
            foreach (var i in Isik.Hepsi) if (i.oda == "GizliOda" && i.tur == IsikTur.Mum) i.yanik = Oldu("emanet3");

            H.avda = Oldu("telefon") && !Oldu("gizli_oda"); H.geriDon = 24f;
            if (Oldu("guc") && !Oldu("gramofon")) GramofonCal();
            if (Oldu("al_anahtar_nine") && !Oldu("telefon")) Oynat(TelefonCaldir(), false);
            GorevGuncelle();
        }

        public void GuvenliYer(ref Vector3 p)
        {
            // Hayaletin dibinde ya da duvar icinde dogmasin
            if (NavMesh.SamplePosition(p, out var v, 1.2f, NavMesh.AllAreas) && Mathf.Abs(v.position.y - p.y) < 0.6f) p = v.position + Vector3.up * 0.03f;
            else if (EvVerisi.I != null && EvVerisi.I.OdaAdi(p) != "Bahce") p = new Vector3(11.25f, 0.05f, 4f);
        }

        // ================================================================== gorev yazilari
        string sonGorev;
        public void GorevGuncelle(bool goster = false)
        {
            if (Arayuz.I == null || O == null) return;
            string s = GorevYazisi(); if (s == sonGorev && !goster) return;
            sonGorev = s; Arayuz.I.Gorev(s, goster);
        }

        public string GorevYazisi()
        {
            if (!Oldu("giris")) return "Konağa gir.";
            if (!Oldu("al_fener")) return "Karanlıkta ışığa ihtiyacın var.\nGirişteki konsola bak.";
            if (!Oldu("guc"))
            {
                if (Oldu("sigorta_takildi")) return "Panodaki kolu kaldır.";
                if (O.Var("sigorta")) return "Sigortayı kazan dairesindeki panoya tak.";
                if (Oldu("pano_gor")) return "Yedek sigortayı bul.\n" + (Oldu("oku_not_kazan") ? Buyut(Metinler.Yer[deg.sigorta]) + " olmalı." : "Yeri, kazan dairesindeki notta yazıyor.");
                if (Oldu("kilit_bodrum")) return "Kazan dairesindeki sigorta panosunu bul.";
                if (O.Var("anahtar_bodrum")) return "Bodruma in.\nKapısı alt koridorda, mutfağın yanında.";
                return "Elektriği getir.\n" + (Oldu("oku_not_fener") ? "Bodrumun anahtarı " + Metinler.Yer[deg.bodrum] + "." : "Konsoldaki notu oku.");
            }
            if (!Oldu("oku_not_kasa")) return "Salondan müzik geliyor.";
            if (!Oldu("kasa")) return (Oldu("tablo") ? "Kütüphanedeki kasayı aç." : "Kütüphanedeki aile resmini bul. Kasa arkasında.") + "\nŞifre: " + (Oldu("gor_ipucu") ? string.Format(Metinler.Sifre[deg.ipucu].bulundu, deg.IpucuYazi) : Metinler.Sifre[deg.ipucu].gorev);
            if (!O.Var("anahtar_nine") && !Oldu("al_anahtar_nine")) return "Kasadaki anahtarı al.";
            if (!Oldu("telefon")) return "Telefon çalıyor.\nAlt koridorda.";
            if (!Oldu("gunluk")) return "Ninenin odasına çık.\nÜst koridorda, sağdaki son kapı.";
            if (!Oldu("emanet3"))
            {
                string s = "Üç emaneti topla.";
                if (!Oldu("al_cuvaldiz")) s += "\n—  Çuvaldız: dikiş odasında, mankenin yakasında";
                if (!Oldu("al_kurdele")) s += "\n—  Al kurdele: bebek odasında, Elif'in bebeğinde";
                if (!Oldu("al_sac")) s += Oldu("kilit_cati") ? "\n—  Saç tutamı: çatı arasındaki yuvada" : O.Var("anahtar_cati") ? "\n—  Saç tutamı: çatı arasında (anahtar sende)" : Oldu("oku_not_misafir") ? "\n—  Saç tutamı: çatı arasında (anahtarı " + Metinler.Yer[deg.cati] + ")" : "\n—  Saç tutamı: çatı arasında (kilitli, anahtarı misafir odasında ara)";
                return s;
            }
            if (!Oldu("gizli_oda")) return "Aşağıda bir kapı açıldı.\nMahzene in. Durma.";
            if (!Oldu("sunak")) return "Emanetleri sunağa koy.";
            return "Karar ver.";
        }

        static string Buyut(string s) => char.ToUpperInvariant(s[0]) + s.Substring(1);

        public void KilitliKapi(string kilit)
        {
            switch (kilit)
            {
                case "dis": Arayuz.Mesaj(Oldu("giris") ? "Açılmıyor. Sanki dışarıdan biri tutuyor." : "Kilitli."); break;
                case "bodrum": Arayuz.Mesaj("Kilitli. " + (Oldu("oku_not_fener") ? "Anahtarı " + Metinler.Yer[deg.bodrum] + " olmalı." : "Anahtarın yeri konsoldaki notta yazıyordur."), 4.5f); break;
                case "nine": Arayuz.Mesaj("Kilitli. İçeriden bir sandalyenin gıcırtısı geliyor."); break;
                case "cati": Arayuz.Mesaj("Kilitli. Yukarıda bir şey sürükleniyor."); Ses.Nokta("Ust_Suru", P.transform.position + Vector3.up * 3.6f, 0.5f, 14f); break;
                case "civili": Arayuz.Mesaj("Tahtalarla çivilenmiş."); break;
            }
        }

        // ================================================================== her kare: olay kosullari ve canli esyalar
        void Update()
        {
            if (O == null || P == null) return;
            CanliEsyaGuncelle(Time.deltaTime);
            if (!Oyunda) return;
            tara -= Time.deltaTime;
            if (tara > 0f) return;
            tara = 0.12f;

            string oda = P.oda;
            bool bod = P.transform.position.y < -1f && oda != "Bahce";
            float hedef = !Oldu("giris") ? 0.12f : bod ? 0.42f : oda == "CatiArasi" ? 0.5f : Oldu("telefon") ? 0.22f : 0.1f;
            gerilim = Mathf.MoveTowards(gerilim, hedef, 0.02f);

            for (int i = 0; i < olaylar.Count; i++)
            {
                var o = olaylar[i];
                if ((o.yalniz && mesgul > 0) || Oldu("olay_" + o.ad)) continue;
                bool k; try { k = o.kosul(); } catch (Exception e) { Debug.LogException(e); O.Bayrak("olay_" + o.ad); continue; }
                if (!k) continue;
                O.Bayrak("olay_" + o.ad); Oynat(o.sahne(), o.yalniz);
                if (o.yalniz) break;
            }

            bool avlaniyor = H != null && H.EvdeGeziyor && H.durum != HayaletDurum.Dolas;
            if (mesgul == 0 && Oldu("al_fener") && !avlaniyor && !Oldu("gizli_oda"))
            {
                rastgele -= 0.12f;
                if (rastgele <= 0f) { rastgele = Random.Range(34f, 78f); Rastgele(); }
            }
        }

        bool Odada(string ad) => P.oda == ad;
        bool Bakiyor(string id, float aci = 0.8f, float uzak = 20f) { var k = E(id); return k != null && P.Goruyor(k.DunyaMerkez, aci, uzak); }

        // Oyuncunun arkasinda, yurunebilir ve arada duvar olmayan bir nokta bulur
        bool ArkaNokta(float uzak, out Vector3 p)
        {
            var arka = -P.transform.forward;
            foreach (float a in new[] { 0f, 25f, -25f, 50f, -50f, 80f, -80f, 110f, -110f })
            {
                var y = Quaternion.Euler(0f, a, 0f) * arka;
                for (float u = uzak; u >= 1.15f; u -= 0.35f)
                {
                    var h = P.transform.position + y * u;
                    if (!NavMesh.SamplePosition(h, out var v, 0.35f, NavMesh.AllAreas) || Mathf.Abs(v.position.y - P.transform.position.y) > 0.4f) continue;
                    if (Physics.Linecast(P.transform.position + Vector3.up * 1.3f, v.position + Vector3.up * 1.3f, Katman.DuvarMaske, QueryTriggerInteraction.Ignore)) continue;
                    p = v.position; return true;
                }
            }
            p = P.transform.position + arka * uzak; return false;
        }

        static float Yon(Vector3 k, Vector3 h) { var d = h - k; return Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; }

        IEnumerator GorenKadar(float enCok, float aci = 0.70f)
        {
            for (float t = 0f; t < enCok; t += Time.deltaTime) { if (P.Goruyor(H.Kafa, aci, 14f)) yield break; yield return null; }
        }

        static IEnumerator Don(Transform t, Quaternion hedef, float sure)
        {
            if (t == null) yield break;
            var b = t.localRotation;
            for (float a = 0f; a < 1f; a += Time.deltaTime / sure) { t.localRotation = Quaternion.Slerp(b, hedef, Mathf.SmoothStep(0f, 1f, a)); yield return null; }
            t.localRotation = hedef;
        }
    }
}
