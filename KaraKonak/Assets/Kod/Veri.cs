using System;
using UnityEngine;

namespace KaraKonak
{
    // JSON dosyalarinin karsiliklari. Neden ayri: hem sahne kurucu (Editor) hem oyun ayni veriyi okuyor.
    [Serializable] public class OdaV
    {
        public string ad, isim, stil;
        public float x0, z0, x1, z1, y0, y1;
        public Vector3 Orta => new Vector3((x0 + x1) * 0.5f, y0, (z0 + z1) * 0.5f);
        public Vector3 Boyut => new Vector3(x1 - x0, y1 - y0, z1 - z0);
        public bool Icinde(Vector3 p, float pay = 0.12f) =>
            p.x > x0 - pay && p.x < x1 + pay && p.z > z0 - pay && p.z < z1 + pay && p.y > y0 - 0.4f && p.y < y1 - 0.15f;
    }

    [Serializable] public class EsyaV
    {
        public string id, model, klasor, oda, tur;
        public float x, y, z, qx, qy, qz, qw, sx, sy, sz, mx, my, mz, bx, by, bz;
        public int carp, yanik, elektrik, sakla, gizli, golge;
    }

    [Serializable] public class ModelV { public string ad; public float[] alev, ampul; }
    [Serializable] public class IsikV { public string tur, id, oda; public float x, y, z, guc; }
    [Serializable] public class CikartmaV { public string ad, oda; public float x, y, z, nx, ny, nz, en, boy, don, guc; }
    // Her oyunda degisen yerler: "hedef" grubundaki esyalar bu noktalara dagitilir. "esya" doluysa o esyanin asil yeridir
    [Serializable] public class NoktaV { public string hedef, ad, esya, oda; public float x, y, z, qx, qy, qz, qw; }
    [Serializable] public class HaliV { public string ad, oda; public float x, y, z, en, boy, don; }

    [Serializable] public class YerlesimV
    {
        public OdaV[] odalar; public EsyaV[] esyalar; public ModelV[] modeller;
        public IsikV[] isiklar; public CikartmaV[] cikartmalar; public HaliV[] halilar; public NoktaV[] noktalar;
    }

    [Serializable] public class KapiV { public string ad, nesne, kilit, stil; public float x, y, z, aci, en, boy, ux, uz; }
    [Serializable] public class KapilarV { public KapiV[] kapilar; }

    [Serializable] public class PencereV { public string ad, oda; public float x, y, z, nx, nz, en, boy; }
    [Serializable] public class PencerelerV { public PencereV[] pencereler; }

    [Serializable] public class MalzemeV
    {
        public string ad, doku, ton, tur, isik;
        public float n, pmin, pmax, metal, alfa, guc;
        public int iki;
    }
    [Serializable] public class MalzemelerV { public MalzemeV[] malzemeler; }

    // Katman numaralari (Project Settings > Tags and Layers ile ayni)
    public static class Katman
    {
        public const int Oyuncu = 8, Hayalet = 9, Etkilesim = 10, Kapi = 11, SadeceAyna = 12;
        public const int DuvarMaske = (1 << 0) | (1 << Kapi);                       // gorusu ve sesi kesenler
        public const int BakisMaske = (1 << 0) | (1 << Kapi) | (1 << Etkilesim);    // oyuncunun baktigi seyler
        public const int KatiMaske = 1 << 0;
    }
}
