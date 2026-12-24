using UnityEngine;
using UnityEngine.InputSystem;

namespace KaraKonak
{
    // Klavye + fare + oyun kolu. Neden tek yerde: tuslari degistirmek istersen yalniz bu dosyaya bakman yeter.
    public static class Girdi
    {
        static Keyboard K => Keyboard.current;
        static Mouse F => Mouse.current;
        static Gamepad G => Gamepad.current;

        public static Vector2 Hareket
        {
            get
            {
                var v = Vector2.zero;
                if (K != null)
                {
                    if (K.wKey.isPressed || K.upArrowKey.isPressed) v.y += 1;
                    if (K.sKey.isPressed || K.downArrowKey.isPressed) v.y -= 1;
                    if (K.dKey.isPressed || K.rightArrowKey.isPressed) v.x += 1;
                    if (K.aKey.isPressed || K.leftArrowKey.isPressed) v.x -= 1;
                }
                if (G != null) v += G.leftStick.ReadValue();
                return Vector2.ClampMagnitude(v, 1f);
            }
        }

        // Fare hareketi kare hizindan bagimsizdir; kol ise zamana gore carpilir
        public static Vector2 Bakis(float hassasiyet)
        {
            var v = Vector2.zero;
            if (F != null) v += F.delta.ReadValue() * 0.065f * hassasiyet;
            if (G != null) v += G.rightStick.ReadValue() * (170f * hassasiyet * Time.unscaledDeltaTime);
            return v;
        }

        public static bool Etkiles => (K != null && K.eKey.wasPressedThisFrame) || (F != null && F.leftButton.wasPressedThisFrame) || (G != null && G.buttonWest.wasPressedThisFrame);
        public static bool EtkilesBasili => (K != null && K.eKey.isPressed) || (F != null && F.leftButton.isPressed) || (G != null && G.buttonWest.isPressed);
        public static bool Fener => (K != null && K.fKey.wasPressedThisFrame) || (G != null && G.buttonNorth.wasPressedThisFrame);
        public static bool PilTak => (K != null && K.rKey.wasPressedThisFrame) || (G != null && G.dpad.up.wasPressedThisFrame);
        public static bool Kos => (K != null && K.leftShiftKey.isPressed) || (G != null && G.leftStickButton.isPressed);
        public static bool EgilBasili => K != null && K.leftCtrlKey.isPressed;
        public static bool EgilDegistir => (K != null && K.cKey.wasPressedThisFrame) || (G != null && G.buttonEast.wasPressedThisFrame);
        public static bool Duraklat => (K != null && (K.escapeKey.wasPressedThisFrame || K.pKey.wasPressedThisFrame)) || (G != null && G.startButton.wasPressedThisFrame);
        public static bool Canta => (K != null && K.tabKey.wasPressedThisFrame) || (G != null && G.selectButton.wasPressedThisFrame);
        public static bool Vazgec => (K != null && K.qKey.wasPressedThisFrame) || (G != null && G.buttonEast.wasPressedThisFrame);
        public static bool Gec => (K != null && (K.spaceKey.wasPressedThisFrame || K.enterKey.wasPressedThisFrame || K.numpadEnterKey.wasPressedThisFrame)) || (G != null && G.buttonSouth.wasPressedThisFrame);

        public static int Yatay => (Bas(K?.rightArrowKey) || Bas(K?.dKey) || Bas(G?.dpad.right) ? 1 : 0) - (Bas(K?.leftArrowKey) || Bas(K?.aKey) || Bas(G?.dpad.left) ? 1 : 0);
        public static int Dikey => (Bas(K?.upArrowKey) || Bas(K?.wKey) || Bas(G?.dpad.up) ? 1 : 0) - (Bas(K?.downArrowKey) || Bas(K?.sKey) || Bas(G?.dpad.down) ? 1 : 0);
        static bool Bas(UnityEngine.InputSystem.Controls.ButtonControl b) => b != null && b.wasPressedThisFrame;

        // 0-9 arasi basilan rakam, yoksa -1 (kasa sifresi icin)
        public static int Rakam()
        {
            if (K == null) return -1;
            for (int i = 0; i <= 9; i++)
            {
                var a = i == 0 ? Key.Digit0 : Key.Digit1 + (i - 1);
                var b = Key.Numpad0 + i;
                if (K[a].wasPressedThisFrame || K[b].wasPressedThisFrame) return i;
            }
            return -1;
        }

        public static bool Tusa => (K != null && K.anyKey.wasPressedThisFrame) || (F != null && F.leftButton.wasPressedThisFrame) || Gec;
    }
}
