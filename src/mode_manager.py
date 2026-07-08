"""Mod Yoneticisi (state machine): FARE / KLAVYE / MEDYA modlari arasindaki
gecisleri yonetir.

YENI TASARIM: Mod gecisleri artik SADECE IKI EL birlikte gorununce yapilir.
Bu, tek elle calisirken (fare/klavye/medya modunun kendi ici jestleri)
istem disi mod degisimi olmasini tamamen engeller - cunku gunluk kullanimda
iki eli ayni anda kameraya gostermek zaten dogal olarak nadir/kasitli bir
eylemdir.

- El sayisi 2 oldugunda: baska HICBIR SEY yapilmaz, SADECE hangi moda
  gecilecegi belirlenir: IKI el birden yumruk -> MEDYA, sadece BIR el yumruk
  -> KLAVYE, (yumruk yoksa) bir el acik avuc -> FARE. Poz ~1.2sn kesintisiz
  (kucuk kareler toleransli) tutulunca o moda gecilir.
  (Not: eskiden MEDYA icin "basparmak yukari" kullaniliyordu, ama bu pozun
  sarti - "basparmak disinda tum parmaklar kapali" - yumruk sartiyla ayni
  oldugundan, kod her zaman once yumruk/KLAVYE'yi tespit ediyor ve MEDYA'ya
  hicbir zaman gecilemiyordu. Iki yumruk / tek yumruk ayrimi bu belirsizligi
  tamamen ortadan kaldirir.)
- El sayisi 1 oldugunda: sadece mevcut modun kendi ici jestleri calisir
  (mod gecis kontrolu YOK - artik gerek yok, cunku gecis icin iki el sarti).
- Kisayol Modu (iki el + Enter/Backspace/ok tuslari) SIMDILIK DEVRE DISI:
  iki el artik sadece mod secimi icin kullaniliyor. shortcut_mode.py dosyasi
  silinmedi, ileride farkli bir tetikleyiciyle geri eklenebilir.
"""
from enum import Enum, auto

from gestures import HoldTrigger, finger_states, is_fist, is_open_palm
from keyboard_mode import KeyboardMode
from media_mode import MediaMode
from mouse_mode import MouseMode

TWO_HAND_HOLD_SECONDS = 1.2
TWO_HAND_GRACE_FRAMES = 3


class Mode(Enum):
    MOUSE = auto()
    KEYBOARD = auto()
    MEDIA = auto()


class ModeManager:
    def __init__(self, mouse, keyboard):
        self.mouse_mode = MouseMode(mouse)
        self.keyboard_mode = KeyboardMode(mouse, keyboard, mouse.screen_w, mouse.screen_h)
        self.media_mode = MediaMode(keyboard)

        self._modes = {
            Mode.MOUSE: self.mouse_mode,
            Mode.KEYBOARD: self.keyboard_mode,
            Mode.MEDIA: self.media_mode,
        }

        self.mode = Mode.MOUSE
        self._select_hold = HoldTrigger(TWO_HAND_HOLD_SECONDS, TWO_HAND_GRACE_FRAMES)
        self._select_target = None

    def _switch(self, new_mode):
        if new_mode == self.mode:
            return
        self._modes[self.mode].reset()
        self.mode = new_mode

    @staticmethod
    def _detect_target_mode(hands_landmarks):
        """Iki el arasindaki yumruk sayisina ve acik avuca gore hedef modu dondurur:
        iki yumruk -> MEDYA, tek yumruk -> KLAVYE, acik avuc -> FARE."""
        states_list = [finger_states(lm) for lm in hands_landmarks]
        fist_count = sum(1 for st in states_list if is_fist(st))

        if fist_count >= 2:
            return Mode.MEDIA
        if fist_count == 1:
            return Mode.KEYBOARD
        if any(is_open_palm(st) for st in states_list):
            return Mode.MOUSE
        return None

    def update(self, hands_landmarks, hands_handedness=None):
        """hands_landmarks: mediapipe'tan gelen el landmark listelerinin listesi (0-2 el).
        hands_handedness: ayni sirada "Left"/"Right" etiketleri (bkz. hand_tracker.py).
        Returns (status_text, keyboard_layout_or_None, hovered_key_or_None)."""
        num_hands = len(hands_landmarks)
        hands_handedness = hands_handedness or []

        if num_hands >= 2:
            target = self._detect_target_mode(hands_landmarks)

            if target != self._select_target:
                self._select_target = target
                self._select_hold.reset()

            if target is None:
                return ("MOD SEÇİMİ: poz yap "
                        "(tek yumruk=KLAVYE, iki yumruk=MEDYA, açık avuç=FARE)"), None, None

            triggered, remaining = self._select_hold.update(True)
            if triggered:
                self._switch(target)
                self._select_target = None
                return f"MOD SEÇİMİ -> {target.name}", None, None
            return f"MOD SEÇİMİ: {target.name} ({remaining:.1f}s)", None, None

        self._select_target = None
        self._select_hold.reset()

        if num_hands == 0:
            return f"{self.mode.name} (el bulunamadi)", None, None

        landmarks = hands_landmarks[0]
        states = finger_states(landmarks)
        handedness = hands_handedness[0] if hands_handedness else None

        if self.mode == Mode.MOUSE:
            status = self.mouse_mode.update(landmarks, states)
            return status, None, None

        if self.mode == Mode.KEYBOARD:
            status, hovered = self.keyboard_mode.update(landmarks, states)
            return status, self.keyboard_mode.layout, hovered

        if self.mode == Mode.MEDIA:
            status = self.media_mode.update(landmarks, states, handedness)
            return status, None, None

        return f"{self.mode.name}", None, None
