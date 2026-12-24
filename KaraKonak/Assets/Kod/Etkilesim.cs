using System;
using UnityEngine;

namespace KaraKonak
{
    // Oyuncunun E ile kullanabildigi her sey. Ne yapacagini Yonetmen belirler (yazi + eylem).
    public class Etkilesim : MonoBehaviour
    {
        public Func<string> yazi;        // ekranda cikan ipucu; bos donerse etkilesim yok
        public Action eylem;             // E'ye basinca
        public Func<bool> etkin;         // kosul
        public float menzil = 2.3f;
        public float basiliSure;         // > 0 ise E basili tutulur
        [NonSerialized] public float dolan;

        public string Ipucu => isActiveAndEnabled && (etkin == null || etkin()) && yazi != null ? yazi() : null;

        public void Etkiles() { if (Ipucu != null && eylem != null) eylem(); }

        public static Etkilesim Kur(GameObject g, Func<string> yazi, Action eylem, Func<bool> etkin = null)
        {
            var e = g.GetComponent<Etkilesim>();
            if (e == null) e = g.AddComponent<Etkilesim>();
            e.yazi = yazi; e.eylem = eylem; e.etkin = etkin;
            return e;
        }

        public static Etkilesim Kur(GameObject g, string yazi, Action eylem, Func<bool> etkin = null) => Kur(g, () => yazi, eylem, etkin);
    }
}
