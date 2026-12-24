using System.Collections.Generic;

namespace KaraKonak
{
    public class NotV
    {
        public string baslik, kagit, yazi; public int boyut; public string[] sayfalar;
        public NotV(string b, string k, string y, int p, params string[] s) { baslik = b; kagit = k; yazi = y; boyut = p; sayfalar = s; }
    }

    // Oyundaki butun yazilar. Hikayeyi degistirmek istersen yalniz bu dosyayi duzenle.
    public static class Metinler
    {
        public const string Ad = "KARA KONAK";

        public static readonly string[] Giris =
        {
            "Kasım 1987",
            "“Evladım,\nyaşlandım artık. İğneyi bulamıyorum.\nYakasından düşmüş.”",
            "“Ev yine ağlamaya başladı.\nGel. Ama gece gelme.”",
            "“— Safiye Nine'n”",
            "Yollar bozuktu.\nVardığında gece yarısını geçmişti."
        };

        public static readonly Dictionary<string, NotV> Notlar = new Dictionary<string, NotV>
        {
            ["not_fener"] = new NotV("Konsoldaki not", "Kagit_Mektup", "ElYazisi", 38,
                "Evladım,\n\nIşıklar giderse korkma, bu evde hep gider. Feneri konsola bıraktım.\n\nSigorta panosu aşağıda, kazan dairesinde. Bodrumun anahtarı mutfakta, duvardaki askıda.\n\nMumları söndürme. Aynalara uzun bakma.\n\nAdını fısıldayan olursa dönme. Ben değilim.\n\n                              Nine'n, Safiye"),
            ["not_mutfak"] = new NotV("Mutfak masasındaki liste", "Kagit_El", "ElYazisi", 36,
                "Unutma:\n\n— Eşiklere tuz dök.\n— Kapılara demir çivi çak. Demirden korkar.\n— Arka kapıyı tahtayla kapat.\n— Süt ekşimişse o odadan geçmiştir.\n\nGece yukarıdan bebek ağlaması gelirse GİTME.\n\nO bebek yirmi sekiz yıl önce öldü."),
            ["not_gazete"] = new NotV("Sararmış gazete, 16 Kasım 1959", "Kagit_Gazete", "Baslik", 33,
                "KARA KONAK'TA ACI GECE\n\nKasabamızın köklü ailelerinden Karaların kırkı çıkmamış kızı Elif, cumartesi gecesi beşiğinde ölü bulundu.\n\nHekim raporunda “nefes darlığı” yazıyor. Ebe hanım ise bütün pencerelerin içeriden kilitli olduğunu söyledi.\n\nEvin altı yaşındaki torunu o geceyi şöyle anlattı:\n\n“Kırmızı abla iğneyi çıkarmamı istedi.”\n\nAile konağı boşaltıyor. Yalnız Safiye Hanım kalacak."),
            ["not_kasa"] = new NotV("Gramofonun yanındaki mektup", "Kagit_Mektup", "ElYazisi", 38,
                "Odamın anahtarını kasaya koydum ki o alamasın. Demire dokunamıyor.\n\nKasa kütüphanede, aile resminin arkasında.\n\nŞifreyi buraya yazmıyorum. O da okumayı biliyor.\n\nSen yine de bulursun:\n\nYıl, ailenin yüzünde."),
            ["not_hizmetli"] = new NotV("Yarım kalmış mektup", "Kagit_Mektup", "ElYazisi", 36,
                "Hatice abla,\n\nBu evde bir gece daha kalmam.\n\nBodrumdaki kadın ne yiyor ne uyuyor, ama her sabah avlu süpürülmüş oluyor. “Yakasındaki iğneye bakma” dediler. Baktım.\n\nSaçının bir tutamı kesikti. Hanım onu çatı arasına saklamış. “Saçı bizdeyken uzağa gidemez” diyor.\n\nDün gece bana adımla seslendi. Adımı kimse söylememişti"),
            ["not_doktor"] = new NotV("Doktor raporu", "Kagit_Daktilo", "Daktilo", 28,
                "3 Eylül 1987\nHASTA: Safiye KARA, 78 yaşında\n\nHasta, evde başka birinin yaşadığında ısrar ediyor. Üç haftadır uyumuyor.\n\n“Uyursam göğsüme oturuyor” diyor.\n\nGöğsünde iki el izine benzeyen morluklar gördüm. Odasına kilit taktırmış, anahtarını kasada saklıyor.\n\nNOT: Muayene boyunca köşedeki sallanan sandalye boştu.\n\nYine de sallanıyordu."),
            ["not_cocuk"] = new NotV("Çocuk yazısı", "Kagit_El", "Cocuk", 36,
                "KIRMIZI ABLA\n\nKırmızı abla bana saklambaç öğretti.\n\nDolaba girince hiç kıpırdama diyor. Koşarsan duyar. Işık yakarsan görür.\n\nBoynundaki iğne çok acıyormuş.\n\nNineme söylemicem.\n\nYarın çıkarıcam."),
            ["not_misafir"] = new NotV("Misafir odasındaki mektup", "Kagit_Mektup", "ElYazisi", 36,
                "Safiye Hanım'a,\n\nÇatı arasının anahtarını istediğiniz gibi küvete attım.\n\nSu o gece karardı. Tıpayı çektim, boşalmadı.\n\nSiz siz olun eğilip bakmayın. Suda benim yüzümden başka bir yüz daha vardı.\n\n                              Yeğeniniz Cemal"),
            ["not_dikis"] = new NotV("Dikiş defterinden", "Kagit_El", "ElYazisi", 35,
                "Al kurdele: doksan santim. Kırk gün beşiğe bağlanacak.\n(Elif'inki yarım kaldı. Bebeğine bağladım.)\n\nÇuvaldız: eski demir, 1891'den kalma. Mankenin yakasına taktım, gözümün önünde dursun.\n\nMankenler: üç tane.\n\nDün gece dört saydım."),
            ["not_kazan"] = new NotV("Kalorifercinin notu", "Kagit_El", "Cocuk", 32,
                "Kazanı ben yakmadım. Üç gündür evde değilim, yine de sıcak.\n\nÜçüncü sigorta gene atmış. Yedeği depoda, arka duvardaki rafta.\n\nMahzenin güney duvarından zincir sesi geliyor. Beyim o kapıyı ördürdü ama harç tutmuyor.\n\nHer sabah ıslak."),
            ["not_gizli"] = new NotV("1891 tarihli kâğıt", "Kagit_Gazete", "Baslik", 34,
                "Alkarısı'nı ahırda, atın yelesini örerken yakaladım. Yakasına demir çuvaldızı sapladım, bağlandı.\n\nBağ üç şeyle tutar: demir iğne, al kurdele, kendi saçı. Üçü bir arada durdukça hizmet eder, kimseye dokunamaz.\n\nİğne kırılırsa serbest kalır.\n\nBunu kimseye söylemedim, buraya yazıyorum: yakaladığımda kucağında bir bebek vardı.\n\nBağlanınca onu tutamadı."),
            ["gunluk"] = new NotV("Safiye Nine'nin günlüğü", "Kagit_Gunluk", "ElYazisi", 37,
                "2 Kasım\n\nYine uyumadım. Uyursam göğsüme oturuyor.\n\nKapıyı kilitledim, anahtarı kasaya koydum.\n\nSonra düşündüm: anahtar kasadaysa bu kapıyı içeriden kim kilitledi?",
                "5 Kasım\n\nEvladıma yazdım. Gelirse anlatacağım.\n\nİğne düşmedi. Kimse kaybetmedi.\n\nAltı yaşındaydı. “Ablanın canı acıyor” diye ağlamış, uzanıp çıkarmış. O gece Elif'i kaybettik.\n\nOna hiç söylemedim. Suçu kendinde bilmesin.",
                "Bağ yeniden kurulabilir. Üç emanet gerek:\n\nÇuvaldız, dikiş odasında. Mankenin yakasında.\n\nAl kurdele, bebek odasında. Elif'in bebeğinde.\n\nSaç tutamı, çatı arasında. Yuvasında.\n\nÜçü bir araya gelince aşağıdaki kapı açılır.",
                "8 Kasım\n\nEvladım, bunu okuyorsan ben çoktan gittim demektir.\n\nArkana bakma.\n\nBana da bakma."),
        };

        public static readonly string[] Fisiltilar =
        {
            "Evladım...", "Yanıma gel.", "Arkandayım.", "İğne nerede?", "Sakın uyuma.",
            "Beni o iğneyle bağladılar.", "Kapıyı açma.", "Neredesin?", "Seni görüyorum.", "Saçlarımı kesti."
        };

        // Telefon konusmasi: (saniye, altyazi)
        public static readonly (float t, string s)[] Telefon =
        {
            (0.5f, "Alo..."), (2.0f, "Evladım? Sen misin?"), (4.6f, "Ben yukarıdayım, yavrum. Odamdayım."),
            (8.8f, "Kapıyı kilitledim ki içeri girmesin."), (13.0f, "Ama..."), (15.2f, "O zaten içerideymiş."), (18.2f, "Evladım... arkanda.")
        };

        public static readonly string[] SonBagli =
        {
            "İğne yerini buldu.\nAğlama kesildi.",
            "Konak yeniden sustu.\nAma her bağ bir bekçi ister.",
            "Safiye Nine bu sırrı yirmi sekiz yıl tek başına taşıdı.\nŞimdi sıra sende."
        };
        public static readonly string[] SonSerbest =
        {
            "Demir kırıldı.\nDoksan altı yıl, bir nefeste çözüldü.",
            "Kırmızı kadın önce boş kucağına baktı, sonra sana.\nHiçbir şey yapmadı.",
            "Sabah olduğunda konağın bütün kapıları açıktı.\nİçeride kimse yoktu."
        };

        public static readonly string[] OlumSozleri =
        {
            "Koşma. Duyuyor.", "Fenerini kapatırsan seni daha zor görür.", "Demir çivi seni bir kez kurtarır.",
            "Peşindeyken dolaba girersen seni oradan çıkarır.", "Mırıltısını duyuyorsan yakındadır.", "Eğilerek yürürsen adımların duyulmaz."
        };

        public const string NasilOynanir =
            "W A S D   yürü          Fare   etrafa bak\n" +
            "E  /  sol tık   al, aç, oku, saklan\n" +
            "F   fener          R   pil değiştir\n" +
            "Shift   koş          C  /  Ctrl   eğil\n" +
            "Tab   çanta ve görev          Esc   duraklat\n\n" +
            "O gelirse: ışığını kapat, eğil ya da gözden uzakta bir dolaba saklan.\n" +
            "Kapılar onu yavaşlatır. Demir çivi seni bir kez kurtarır.\n\n" +
            "Kulaklıkla ve karanlıkta oyna.";

        public const string Emegi =
            "KARA KONAK\n\n" +
            "Tablolar ve eski fotoğraflar: The Metropolitan Museum of Art, Cooper Hewitt, Smithsonian (CC0)\n" +
            "Mobilyalar: Amazon Berkeley Objects, Amazon.com ve veri kümesinin hazırlayıcıları (CC BY 4.0), eskitilerek kullanıldı\n" +
            "Karakter gövdesi: MakeHuman (CC0)          Hareketler: CMU Graphics Lab Motion Capture\n" +
            "Ses kayıtları: Freesound, ESC-50 seçkisi (yalnız CC0 kayıtlar)\n" +
            "Konuşma: Piper, Fahrettin ve Fettah sesleri (CC0)\n" +
            "Yazı tipleri: IM Fell DW Pica, Marck Script, Kalam, Special Elite, Spectral\n\n" +
            "Alkarısı, Anadolu ve Orta Asya halk anlatılarından bir figürdür.\nBu hikâyedeki kişiler ve olaylar kurmacadır.";
    }
}
