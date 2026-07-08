"""El landmarklarindan basit geometrik gesture yardimcilari (pinch mesafesi, parmak
durumu, el pozu siniflandirmasi vb.)."""
import math
import time

WRIST = 0
THUMB_TIP = 4
THUMB_MCP = 2
INDEX_MCP = 5
INDEX_PIP = 6
INDEX_TIP = 8
MIDDLE_MCP = 9
MIDDLE_PIP = 10
MIDDLE_TIP = 12
RING_PIP = 14
RING_TIP = 16
PINKY_MCP = 17
PINKY_PIP = 18
PINKY_TIP = 20

# (tip, pip) cift listesi - "parmak acik mi" testinde kullanilir.
_FINGER_JOINTS = {
    "thumb": (THUMB_TIP, THUMB_MCP),
    "index": (INDEX_TIP, INDEX_PIP),
    "middle": (MIDDLE_TIP, MIDDLE_PIP),
    "ring": (RING_TIP, RING_PIP),
    "pinky": (PINKY_TIP, PINKY_PIP),
}


def _dist(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def hand_scale(landmarks):
    """El buyuklugune gore normalize referans mesafesi (bilek->isaret parmagi koku)."""
    return _dist(landmarks[WRIST], landmarks[INDEX_MCP]) or 1e-6


def pinch_ratio(landmarks, tip_index):
    """Basparmak ucu ile verilen parmak ucu arasindaki mesafe / el buyuklugu.
    Kucuk deger = pinch (parmaklar birlesik)."""
    return _dist(landmarks[THUMB_TIP], landmarks[tip_index]) / hand_scale(landmarks)


def is_pinching(landmarks, tip_index, threshold=0.4):
    return pinch_ratio(landmarks, tip_index) < threshold


def finger_states(landmarks):
    """Her parmak icin acik(True)/kapali(False) durumunu dondurur.

    El donuklugundan (rotasyon) bagimsiz olmasi icin: parmak ucunun bilege
    olan uzakligi, parmagin orta ekleminin (pip) bilege olan uzakligindan
    belirgin sekilde fazlaysa parmak "acik" sayilir.
    """
    wrist = landmarks[WRIST]
    states = {}
    for name, (tip_idx, pip_idx) in _FINGER_JOINTS.items():
        tip_dist = _dist(landmarks[tip_idx], wrist)
        pip_dist = _dist(landmarks[pip_idx], wrist)
        states[name] = tip_dist > pip_dist * 1.1
    return states


def is_open_palm(states):
    return all(states.values())


def is_fist(states):
    """Yumruk: basparmak haric tum parmaklar kapali (basparmagin disari
    tasmasi dogal oldugu icin sayilmiyor)."""
    return not any(states[f] for f in ("index", "middle", "ring", "pinky"))


def is_v_sign(states):
    """Iki parmak (isaret + orta) acik, yuzuk ve serce kapali."""
    return states["index"] and states["middle"] and not states["ring"] and not states["pinky"]


class PinchClickDetector:
    """Pinch'i tek seferlik tiklama olarak algilar (basili tutma degil).

    Iki ayri esik kullanilir:
    - freeze_threshold: parmaklar yaklasmaya baslar baslamaz (tiklama henuz
      onaylanmadan) imlecin dondurulmasi icin gevsek esik. Boylece pinch
      tam algilanana kadar gecen surede olusan el kaymasi imleci etkilemez.
    - click_threshold: gercek tiklamanin tetiklenmesi icin parmaklarin
      gercekten neredeyse degecek kadar yaklasmasi gereken siki esik.
    - exit_threshold: tamamen "serbest" durumuna donmek icin parmaklarin
      yeterince ayrilmasi gereken esik (histerezis, titremeyi engeller).
    - retrigger_threshold: tiklamanin TEKRAR tetiklenebilmesi icin parmaklarin
      click_threshold'un biraz uzerine (ama exit_threshold kadar degil)
      ayrilmasi gereken esik. Bu ayrilma zorunlulugu olmadan, pinch mesafesi
      click_threshold sinirinin hemen ustunde/altinda titreyince (sekme)
      istenmeyen art arda tiklamalar olusabiliyordu.
    """

    def __init__(self, freeze_threshold=0.3, click_threshold=0.15, exit_threshold=0.4,
                 retrigger_threshold=0.22):
        self.freeze_threshold = freeze_threshold
        self.click_threshold = click_threshold
        self.exit_threshold = exit_threshold
        self.retrigger_threshold = retrigger_threshold
        self._freezing = False
        self._fired = False

    def update(self, landmarks, tip_index=INDEX_TIP):
        """Returns (is_frozen, just_clicked)."""
        ratio = pinch_ratio(landmarks, tip_index)

        if not self._freezing and ratio < self.freeze_threshold:
            self._freezing = True
        elif self._freezing and ratio > self.exit_threshold:
            self._freezing = False

        if ratio > self.retrigger_threshold:
            self._fired = False

        just_clicked = False
        if self._freezing and not self._fired and ratio < self.click_threshold:
            self._fired = True
            just_clicked = True

        return self._freezing, just_clicked

    def reset(self):
        self._freezing = False
        self._fired = False


class EdgeTrigger:
    """Bir bool durumun False->True gecisinde bir kez True doner (tek seferlik
    tetikleme). Tekrar tetiklenmesi icin once durumun False olmasi gerekir."""

    def __init__(self):
        self._prev = False

    def update(self, state):
        just_triggered = state and not self._prev
        self._prev = state
        return just_triggered

    def reset(self):
        self._prev = False


class HoldTrigger:
    """Bir pozun (bool) belirli bir sure kesintisiz tutulmasini bekler, sure
    dolunca bir kez True doner (mod gecisleri icin kullanilir).

    grace_frames: pozun ust uste kac karede kaybolmasina (ornegin tek karelik
    yanlis siniflandirma) izin verilecegi - bu kadar kareye kadar sayac
    sifirlanmaz, boylece titreme/gecici yanlis algilama tum bekleme
    surecini bastan baslatmaz.
    """

    def __init__(self, hold_seconds=1.5, grace_frames=3):
        self.hold_seconds = hold_seconds
        self.grace_frames = grace_frames
        self._start_time = None
        self._miss_count = 0
        self._triggered = False

    def update(self, state):
        """Returns (just_triggered: bool, remaining_seconds: float|None)."""
        now = time.time()

        if state:
            self._miss_count = 0
            if self._start_time is None:
                self._start_time = now
                self._triggered = False
        elif self._start_time is not None:
            self._miss_count += 1
            if self._miss_count > self.grace_frames:
                self.reset()

        if self._start_time is None:
            return False, None

        elapsed = now - self._start_time
        if elapsed >= self.hold_seconds:
            if not self._triggered:
                self._triggered = True
                return True, 0.0
            return False, 0.0

        return False, self.hold_seconds - elapsed

    def reset(self):
        self._start_time = None
        self._miss_count = 0
        self._triggered = False
