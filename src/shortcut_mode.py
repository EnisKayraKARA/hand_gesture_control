"""KISAYOL MODU: iki el gorununce aktif olur (yumruk=Enter, V=Backspace,
acik avuc yatay kaydirma=ok tuslari/sekme).

Yatay kaydirma tespiti, hizli hareket sirasinda parmak durumu tespitinin
kararsizlasmasina (bulaniklik) karsi dayanikli olmasi icin siki "acik avuc"
sartina degil, daha gevsek "yumruk degil" sartina baglanir (bkz. media_mode.py
ile ayni gerekce)."""
from gestures import WRIST, EdgeTrigger, finger_states, is_fist, is_v_sign
from motion import SwipeDetector


class ShortcutMode:
    def __init__(self, keyboard):
        self.keyboard = keyboard
        self.fist_trigger = EdgeTrigger()
        self.vsign_trigger = EdgeTrigger()
        self.swipe = SwipeDetector(axis="horizontal")

    def reset(self):
        self.fist_trigger.reset()
        self.vsign_trigger.reset()
        self.swipe.reset()

    def update(self, hands_landmarks):
        status = "KISAYOL MODU"

        for landmarks in hands_landmarks:
            states = finger_states(landmarks)
            fisted = is_fist(states)

            if self.fist_trigger.update(fisted):
                self.keyboard.enter()
                status = "KISAYOL: ENTER"

            if self.vsign_trigger.update(is_v_sign(states)):
                self.keyboard.backspace()
                status = "KISAYOL: BACKSPACE"

            if fisted:
                self.swipe.reset()
                continue

            wrist = landmarks[WRIST]
            direction = self.swipe.update(wrist.x, wrist.y)
            if direction == "right":
                self.keyboard.arrow_right()
                status = "KISAYOL: SAĞ OK"
            elif direction == "left":
                self.keyboard.arrow_left()
                status = "KISAYOL: SOL OK"

        return status
