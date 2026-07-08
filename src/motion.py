"""Mesafe+zaman penceresi tabanli kaydirma (swipe) algilama - Reels ve kisayol
oklari icin kullanilir.

Sabit bir capa noktasindan itibaren kisa bir sure icinde (max_window) yeterli
mesafe (distance_threshold) katedilir katedilmez, ESIGI GECEN ANDAKI yon ile
aninda tetiklenir. Gercek bir "fiske" hareketinin hemen ardindan elin dogal
geri sekmesinin (recoil) TERS yonde yeni bir jest sanilmasini onlemek icin,
yeni bir capa sadece el gercekten "durgunlastiginda" kurulur - durgunluk,
SABIT KARE SAYISI yerine SON settle_window SANIYE icindeki hareket
genisligine bakilarak (kare hizindan bagimsiz, tutarli) olculur.
"""
import math
import time
from collections import deque


class SwipeDetector:
    def __init__(self, axis="vertical", distance_threshold=0.07, max_window=0.55,
                 cooldown=0.4, settle_extent=0.05, settle_window=0.15):
        self.axis = axis
        self.distance_threshold = distance_threshold
        self.max_window = max_window
        self.cooldown = cooldown
        self.settle_extent = settle_extent
        self.settle_window = settle_window
        self._recent = deque()  # (t, x, y) - son settle_window saniyeye budanir
        self._anchor = None  # (t, x, y)
        self._last_trigger_t = 0.0

    def _is_settled(self, t):
        while self._recent and t - self._recent[0][0] > self.settle_window:
            self._recent.popleft()
        if len(self._recent) < 2:
            return False
        xs = [p[1] for p in self._recent]
        ys = [p[2] for p in self._recent]
        return math.hypot(max(xs) - min(xs), max(ys) - min(ys)) < self.settle_extent

    def update(self, x, y):
        t = time.time()
        self._recent.append((t, x, y))
        settled = self._is_settled(t)

        if t - self._last_trigger_t < self.cooldown:
            self._anchor = None
            return None

        if self._anchor is None:
            if settled:
                self._anchor = (t, x, y)
            return None

        if (t - self._anchor[0]) > self.max_window:
            self._anchor = (t, x, y) if settled else None
            return None

        _, ax, ay = self._anchor
        dx = x - ax
        dy = y - ay

        direction = None
        if self.axis == "vertical" and abs(dy) > self.distance_threshold:
            direction = "down" if dy > 0 else "up"
        elif self.axis == "horizontal" and abs(dx) > self.distance_threshold:
            direction = "right" if dx > 0 else "left"

        if direction is not None:
            self._last_trigger_t = t
            self._anchor = None

        return direction

    def reset(self):
        self._anchor = None
        self._recent.clear()
