"""Pinch tutarken elin donme acisini izleyen artimlik (rotary encoder tarzi) kontrol.

Mutlak bir potansiyometre (sabit 0 derece referansi + kalibrasyon gerektiren
acidan-degere esleme) yerine GORECELI bir yaklasim kullanilir: pinch
tutulduğu surece el ne kadar donerse o kadar "tik" uretilir (bir skroll
tekeri gibi) - kalibrasyona ihtiyac yoktur ve elin baslangic yonelimi onemli
degildir.
"""
import math


def angle_degrees(landmarks, from_idx, to_idx):
    """Iki landmark arasindaki cizginin goruntudeki acisi (derece)."""
    a = landmarks[from_idx]
    b = landmarks[to_idx]
    return math.degrees(math.atan2(b.y - a.y, b.x - a.x))


def angle_delta_degrees(a, b):
    """a-b farkini -180..180 araligina sarar (acisal fark)."""
    return (a - b + 180) % 360 - 180


class PinchRotationEncoder:
    def __init__(self, step_degrees=12.0):
        self.step_degrees = step_degrees
        self._last_angle = None
        self._accumulated = 0.0

    def update(self, landmarks, from_idx, to_idx):
        """Pinch tutulan her karede cagrilmali. Donus miktari step_degrees'i
        astikca +-1, +-2... seklinde tik sayisi doner (yon: pozitif = saat
        yonu, negatif = saat yonu tersi)."""
        angle = angle_degrees(landmarks, from_idx, to_idx)

        if self._last_angle is None:
            self._last_angle = angle
            return 0

        delta = angle_delta_degrees(angle, self._last_angle)
        self._last_angle = angle
        self._accumulated += delta

        ticks = int(self._accumulated // self.step_degrees)
        if ticks != 0:
            self._accumulated -= ticks * self.step_degrees
        return ticks

    def reset(self):
        self._last_angle = None
        self._accumulated = 0.0
