using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

namespace KaraKonak
{
    // Odanin yansima sondasi ya da ayna. Neden boyle: hepsi her kare cizilse oyun yavaslar;
    // oda sondalari yalniz yaklasinca bir kez, aynalar yalniz oyuncu ayni odadayken calisir.
    public class Yansima : MonoBehaviour
    {
        public HDProbe sonda;
        public string oda;
        public bool ayna;
        public Bounds alan;

        static int istek; static float sirada, yenile = -1f;
        int cizilen = -1; float sure;

        public static void YenileSonra(float sn) { yenile = Time.time + sn; }

        void OnEnable() { cizilen = -1; sirada = 0f; sure = Random.value * 0.3f; }

        void Update()
        {
            if (yenile > 0f && Time.time > yenile) { yenile = -1f; istek++; }
            sure -= Time.unscaledDeltaTime; if (sure > 0f || sonda == null) return; sure = 0.2f;
            var o = Oyuncu.I; if (o == null || o.kamera == null) return;
            var p = o.kamera.transform.position;
            if (ayna)
            {
                var d = transform.position - p;
                bool a = d.sqrMagnitude < 81f && Mathf.Abs(d.y) < 2.6f && EvVerisi.I != null && EvVerisi.I.OdaAdi(p) == oda;
                if (sonda.enabled != a) sonda.enabled = a;
                return;
            }
            if (cizilen == istek || Time.unscaledTime < sirada || alan.SqrDistance(p) > 10f) return;
            sirada = Time.unscaledTime + 0.4f; cizilen = istek; sonda.RequestRenderNextUpdate();
        }
    }
}
