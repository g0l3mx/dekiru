using UnityEngine;

namespace KaraKonak
{
    // Yerlesimdeki her esyanin kunyesi. Neden: oyun kodu esyalari sahnede bu "id" ile bulur, elle baglama gerekmez.
    public class Kimlik : MonoBehaviour
    {
        public string id, model, oda, tur;
        public bool yanik, elektrik, sakla, gizli;
        public Vector3 merkez, boyut = Vector3.one * 0.2f;

        public Vector3 DunyaMerkez => transform.TransformPoint(merkez);

        // Modelin alt parcasini adiyla bulur (ornek: Pano > Kol)
        public Transform Parca(string ad)
        {
            foreach (var t in GetComponentsInChildren<Transform>(true)) if (t != transform && t.name == ad) return t;
            return null;
        }
    }
}
