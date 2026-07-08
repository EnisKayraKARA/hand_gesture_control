"""SOSYAL MEDYA / MEDYA MODU:
- Reels kaydirma: hangi elin (SAG/SOL) yumruk yaptigi onemli - SAG EL yumruk
  = sonraki reel, SOL EL yumruk = onceki reel. Basit, ayrik bir poz (surekli
  konum/aci takibinden daha guvenilir) + tetiklenmeler arasi soguma suresi.
- Pinch (basparmak+isaret) TUTARKEN orta/yuzuk/serce parmaklarin acik
  olmasi -> ses ayari devreye girer; eli dondurmek ses seviyesini
  degistirir (potansiyometre/rotary encoder tarzi).
"""
import time

from gestures import INDEX_MCP, INDEX_TIP, PINKY_MCP, EdgeTrigger, is_fist, pinch_ratio
from rotation import PinchRotationEncoder

VOLUME_ENGAGE_THRESHOLD = 0.38
VOLUME_RELEASE_THRESHOLD = 0.5

# Reels tetiklendikten sonra bilerek uzunca bir "soğuma" suresi: art arda
# yanlislikla ikinci bir kaydirma algilanmasin diye.
REELS_COOLDOWN_SECONDS = 0.9


class MediaMode:
    def __init__(self, keyboard):
        self.keyboard = keyboard
        self.fist_trigger = EdgeTrigger()
        self._last_reels_time = 0.0
        self.volume_encoder = PinchRotationEncoder(step_degrees=9.0)
        self._volume_engaged = False

    def reset(self):
        self.fist_trigger.reset()
        self.volume_encoder.reset()
        self._volume_engaged = False

    def update(self, landmarks, states, handedness=None):
        ratio = pinch_ratio(landmarks, INDEX_TIP)
        three_fingers_open = states["middle"] and states["ring"] and states["pinky"]

        if not self._volume_engaged and ratio < VOLUME_ENGAGE_THRESHOLD and three_fingers_open:
            self._volume_engaged = True
        elif self._volume_engaged and ratio > VOLUME_RELEASE_THRESHOLD:
            self._volume_engaged = False
            self.volume_encoder.reset()

        if self._volume_engaged:
            self.fist_trigger.reset()
            ticks = self.volume_encoder.update(landmarks, INDEX_MCP, PINKY_MCP)
            if ticks > 0:
                for _ in range(ticks):
                    self.keyboard.volume_up()
                return "MEDYA: SES ARTTI (DÖNDÜRME)"
            if ticks < 0:
                for _ in range(-ticks):
                    self.keyboard.volume_down()
                return "MEDYA: SES AZALDI (DÖNDÜRME)"
            return "MEDYA: SES AYARI (PINCH TUTULUYOR, DÖNDÜR)"

        now = time.time()
        just_fisted = self.fist_trigger.update(is_fist(states))

        if just_fisted and (now - self._last_reels_time) > REELS_COOLDOWN_SECONDS:
            self._last_reels_time = now
            if handedness == "Right":
                self.keyboard.arrow_down()
                return "MEDYA: SONRAKI REEL (SAĞ EL)"
            if handedness == "Left":
                self.keyboard.arrow_up()
                return "MEDYA: ÖNCEKİ REEL (SOL EL)"
            return "MEDYA MODU (el yönü belirlenemedi)"

        return f"MEDYA MODU ({handedness or '?'} el)"
