using System.Collections.Generic;
using UnityEngine;

namespace KaraKonak
{
    // Her yeni oyunda evin nasil degisecegine karar verir: anahtar, sigorta ve pillerin yeri, kasanin sifresi, notlarda yazanlar.
    // Neden tek sayi (tohum): butun secimler ondan cikar. Kayitta yalniz o sayi durur, geri donunce ev ayni kalir.
    // Tohum 0 ise ev ilk tasarlandigi gibidir (eski kayitlar ve ana menu icin).
    public class Degisim
    {
        public readonly int tohum;
        public readonly string bodrum = "bodrum_mutfak", sigorta = "sigorta_depo";     // Metinler.Yer anahtarlari
        public readonly string cati = "kuvet";              // cati anahtari hangi esyada sakli
        public readonly string ipucu = "tablo";             // kasanin sifresi nereden okunur
        public readonly string sifre = "1891", plaket = "1891", numara = "3752", fici = "1874";
        public readonly int saat = 3, dakika, gun = 14, ay = 10;
        public readonly int manken = 1;                     // cuvaldiz hangi mankenin yakasinda
        public readonly string kurdele = "";                // Elif'in bebegi hangi bebekle yer degistirir (bos: tahtinda)
        readonly Dictionary<string, NoktaV> yerler = new Dictionary<string, NoktaV>();

        static readonly string[] CatiYerleri = { "kuvet", "besik", "piyano", "palto_antre", "ocak" };
        static readonly string[] Ipuclari = { "tablo", "saat", "besik", "telefon", "fici" };
        static readonly string[] Bebekler = { "", "bebek_9", "bebek_10", "bebek_11", "bebek_12", "bebek_13", "bebek_14" };

        public Degisim(int tohum, NoktaV[] noktalar)
        {
            this.tohum = tohum; if (tohum == 0) return;

            var grup = new Dictionary<string, List<NoktaV>>();
            foreach (var n in noktalar ?? new NoktaV[0]) { if (!grup.TryGetValue(n.hedef, out var l)) grup[n.hedef] = l = new List<NoktaV>(); l.Add(n); }
            foreach (var g in grup) Dagit(g.Key, g.Value);
            if (yerler.TryGetValue("anahtar_bodrum", out var b)) bodrum = b.ad;
            if (yerler.TryGetValue("sigorta", out var s)) sigorta = s.ad;

            manken = 1 + Sec("manken", 3); kurdele = Bebekler[Sec("kurdele", Bebekler.Length)];
            saat = 1 + Sec("saat", 5); dakika = 4 + Sec("dakika", 53);
            int d = Sec("dogum", 36); gun = d <= 25 ? 6 + d : d - 25; ay = d <= 25 ? 10 : 11;        // Elif kirki cikmadan oldu: 6 Ekim - 10 Kasim
            numara = (2000 + Sec("numara", 6990)).ToString(); fici = (1868 + Sec("fici", 22)).ToString();
            ipucu = Ipuclari[Sec("ipucu", Ipuclari.Length)]; if (ipucu == "tablo") plaket = (1871 + Sec("plaket", 20)).ToString();
            sifre = ipucu == "saat" ? saat.ToString("00") + dakika.ToString("00") : ipucu == "besik" ? gun.ToString("00") + ay.ToString("00") : ipucu == "telefon" ? numara : ipucu == "fici" ? fici : plaket;
            int c = Sec("cati", CatiYerleri.Length); if (CatiYerleri[c] == "besik" && ipucu == "besik") c = 2 + Sec("cati2", 3);      // ayni besik iki is birden yapmasin
            cati = CatiYerleri[c];
        }

        // ------------------------------------------------------------------ secim: ad + tohum -> hep ayni sayi (her telefonda ve bilgisayarda)
        uint Karma(string ad)
        {
            unchecked
            {
                uint h = 2166136261u ^ (uint)tohum * 2654435769u;
                foreach (char c in ad) h = (h ^ c) * 16777619u;
                h = (h ^ (h >> 16)) * 0x21F0AAADu; h = (h ^ (h >> 15)) * 0x735A2D97u; return h ^ (h >> 15);
            }
        }
        int Sec(string ad, int n) => (int)(Karma(ad) % (uint)n);

        // Bir gruptaki esyalari (ornek: zemin kattaki piller) karistirilmis yerlere dagitir; once hepsini ayri odalara koymaya calisir
        void Dagit(string ad, List<NoktaV> liste)
        {
            var sira = new List<int>(); for (int i = 0; i < liste.Count; i++) sira.Add(i);
            sira.Sort((x, y) => { int k = Karma(ad + x).CompareTo(Karma(ad + y)); return k != 0 ? k : x.CompareTo(y); });
            var odalar = new HashSet<string>(); var dolu = new HashSet<int>();
            foreach (var n in liste)
            {
                if (string.IsNullOrEmpty(n.esya)) continue;
                int sec = -1;
                foreach (int i in sira) if (!dolu.Contains(i) && !odalar.Contains(liste[i].oda)) { sec = i; break; }
                if (sec < 0) foreach (int i in sira) if (!dolu.Contains(i)) { sec = i; break; }
                dolu.Add(sec); odalar.Add(liste[sec].oda); yerler[n.esya] = liste[sec];
            }
        }

        // Oyun basladiginda aralik duran ic kapilar: ev her seferinde baska turlu birakilmis gibi durur
        public List<Kapi> AcikKapilar(IReadOnlyList<Kapi> hepsi)
        {
            var l = new List<Kapi>(); if (tohum == 0) return l;
            foreach (var k in hepsi) if (k != null && k.AnaKanat && string.IsNullOrEmpty(k.kilit)) l.Add(k);
            l.Sort((x, y) => Karma("kapi" + x.ad).CompareTo(Karma("kapi" + y.ad)));
            if (l.Count > 6) l.RemoveRange(6, l.Count - 6);
            return l;
        }
        public float Aralik(string ad) => 0.25f + Sec("aralik" + ad, 75) / 100f;

        // ------------------------------------------------------------------ yazilar
        static readonly string[] Aylar = { "Ekim", "Kasım" };
        public string SaatYazi => saat + "." + dakika.ToString("00");
        public string DogumYazi => gun + " " + Aylar[ay - 10] + " 1959";
        // Sifrenin okundugu yerde yazan sey, oyuncunun gordugu haliyle
        public string IpucuYazi => ipucu == "saat" ? SaatYazi : ipucu == "besik" ? DogumYazi : sifre;

        // Notlardaki {bodrum} gibi yerleri bu oyunun yazilariyla doldurur
        public string Doldur(string s)
        {
            if (s.IndexOf('{') < 0) return s;
            return s.Replace("{bodrum}", Metinler.Yer[bodrum]).Replace("{sigorta}", Metinler.Yer[sigorta]).Replace("{ipucu}", Metinler.Sifre[ipucu].not).Replace("{cemal}", Metinler.Cemal[cati]);
        }

        // ------------------------------------------------------------------ esyalari yeni yerlerine koy
        public void Uygula(System.Func<string, Kimlik> bul)
        {
            if (tohum == 0) return;
            foreach (var y in yerler)
            {
                var k = bul(y.Key); if (k == null) continue; var n = y.Value;
                k.transform.SetPositionAndRotation(new Vector3(n.x, n.y, n.z), new Quaternion(n.qx, n.qy, n.qz, n.qw).normalized); k.oda = n.oda;
            }
            var ig = bul("cuvaldiz"); var mk = bul("manken_" + manken); if (ig != null && mk != null) ig.transform.SetParent(mk.transform, false);
            var a = bul("bebek_kurdele"); var b = kurdele.Length > 0 ? bul(kurdele) : null;
            if (a != null && b != null)
            {
                var yer = a.transform.position; var don = a.transform.rotation;
                a.transform.SetPositionAndRotation(b.transform.position, b.transform.rotation); b.transform.SetPositionAndRotation(yer, don);
            }
        }
    }
}
