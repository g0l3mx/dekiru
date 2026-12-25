using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;
using UnityEngine.Rendering;

namespace KaraKonak
{
    // Sahne kurucunun doldurdugu kaynaklar + odalarin haritasi
    public class EvVerisi : MonoBehaviour
    {
        public static EvVerisi I;

        [Header("Veri dosyalari")]
        public TextAsset yerlesimJson, kapilarJson, pencerelerJson;

        [Header("Kaynaklar")]
        public RuntimeAnimatorController hayaletKontrol;
        public GameObject hayaletModeli, fenerModeli;
        public NavMeshData yuruyusAgi;
        public Material ampulKapali, ampulAcik, yagmurMalzemesi, korMalzemesi, tebesir;
        public Texture2D fenerCerezi;
        public Volume hacim;
        public Light ay;

        [System.NonSerialized] public OdaV[] odalar = new OdaV[0];
        [System.NonSerialized] public HaliV[] halilar = new HaliV[0];
        [System.NonSerialized] public NoktaV[] noktalar = new NoktaV[0];
        readonly Dictionary<string, OdaV> adla = new Dictionary<string, OdaV>();
        bool yuklendi;

        void Awake() { I = this; Yukle(); }

        public void Yukle()
        {
            if (yuklendi || yerlesimJson == null) return;
            var y = JsonUtility.FromJson<YerlesimV>(yerlesimJson.text);
            odalar = y.odalar ?? new OdaV[0];
            halilar = y.halilar ?? new HaliV[0];
            noktalar = y.noktalar ?? new NoktaV[0];
            adla.Clear();
            foreach (var o in odalar) adla[o.ad] = o;
            yuklendi = true;
        }

        public OdaV Oda(string ad) => ad != null && adla.TryGetValue(ad, out var o) ? o : null;

        // Noktanin bulundugu oda; evin disindaysa null
        public OdaV OdaBul(Vector3 p)
        {
            foreach (var o in odalar) if (o.ad != "CatiArasi" && o.Icinde(p)) return o;
            var c = Oda("CatiArasi");
            return c != null && c.Icinde(p) ? c : null;
        }

        public string OdaAdi(Vector3 p) { var o = OdaBul(p); return o != null ? o.ad : "Bahce"; }

        // Ayak sesinin turu: hali > odanin zemini
        public string Zemin(Vector3 p, string oda)
        {
            foreach (var h in halilar)
            {
                if (Mathf.Abs(p.y - h.y) > 0.4f) continue;
                float a = h.don * Mathf.Deg2Rad, dx = p.x - h.x, dz = p.z - h.z;
                float u = dx * Mathf.Cos(a) + dz * Mathf.Sin(a), v = -dx * Mathf.Sin(a) + dz * Mathf.Cos(a);
                if (Mathf.Abs(u) < h.en * 0.5f && Mathf.Abs(v) < h.boy * 0.5f) return "Hali";
            }
            switch (oda)
            {
                case "Antre": return p.y > 0.4f ? "Tahta" : "Karo";
                case "Mutfak": case "Banyo": case "Camasirlik": return "Karo";
                case "KazanDairesi": case "Depo": case "Mahzen": case "GizliOda": return "Tas";
                case "Bahce": return p.z > -5f && p.z < 0.3f && p.x > 8.2f && p.x < 14.3f ? "Tahta" : p.z < -4.4f && p.x > 9.5f && p.x < 12.7f ? "Tas" : "Cim";
                default: return "Tahta";
            }
        }
    }
}
