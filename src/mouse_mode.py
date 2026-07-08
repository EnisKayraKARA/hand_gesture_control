"""FARE MODU: imlec hareketi, sol/sag/cift tik (pinch) ve surukleme (yumruk+hareket).

Mod gecisleri artik IKI EL ile yapiliyor (bkz. mode_manager.py), bu yuzden
yumruk burada SADECE surukleme anlamina gelir - eskiden oldugu gibi sabit
tutuldugunda Klavye Moduna gecme gibi ikinci bir anlami yok. Bu esiklerin
(pinch/surukleme) hassasiyeti bilinerek DEGISTIRILMEDI - Fare Modu zaten iyi
calisiyordu, sadece cift tik icin ayri bir jest (basparmak+yuzuk parmagi
pinch) eklendi ve tekli tiklamanin yanlislikla cift tiklamaya donusmesini
onlemek icin PinchClickDetector'a retrigger_threshold eklendi (gestures.py).
"""
import math
from collections import deque

from gestures import INDEX_TIP, MIDDLE_MCP, MIDDLE_TIP, RING_TIP, PinchClickDetector, hand_scale, is_fist
from mapping import map_to_active_region
from smoothing import OneEuroSmoother

# El buyuklugune orantili "durgunluk" penceresi: bu genislikten (el olcegine
# gore normalize) daha az yayilan hareket titreme sayilir, surukleme
# baslatmaz - sadece kasitli hareket suruklemeyi tetikler.
STILL_WINDOW_SIZE = 8
STILL_EXTENT_THRESHOLD = 0.18


class MouseMode:
    def __init__(self, mouse):
        self.mouse = mouse
        self.pointer_smoother = OneEuroSmoother(min_cutoff=1.0, beta=2.0)
        self.drag_smoother = OneEuroSmoother(min_cutoff=1.0, beta=2.0)
        self.left_pinch = PinchClickDetector()
        self.right_pinch = PinchClickDetector()
        self.double_click_pinch = PinchClickDetector()
        self.dragging = False
        self._fist_history = deque(maxlen=STILL_WINDOW_SIZE)

    def reset(self):
        if self.dragging:
            self.mouse.set_left_button(False)
            self.dragging = False
        self.pointer_smoother.reset()
        self.drag_smoother.reset()
        self.left_pinch.reset()
        self.right_pinch.reset()
        self.double_click_pinch.reset()
        self._fist_history.clear()

    def update(self, landmarks, states):
        """Returns status_text."""
        if is_fist(states):
            return self._handle_fist(landmarks)

        if self.dragging:
            self.mouse.set_left_button(False)
            self.dragging = False
            self.drag_smoother.reset()
        self._fist_history.clear()

        return self._handle_pointer(landmarks)

    def _handle_fist(self, landmarks):
        ref = landmarks[MIDDLE_MCP]
        scale = hand_scale(landmarks)

        self._fist_history.append((ref.x, ref.y))

        moving = False
        if len(self._fist_history) >= STILL_WINDOW_SIZE:
            xs = [p[0] for p in self._fist_history]
            ys = [p[1] for p in self._fist_history]
            extent = math.hypot(max(xs) - min(xs), max(ys) - min(ys)) / scale
            moving = extent > STILL_EXTENT_THRESHOLD

        if moving and not self.dragging:
            self.mouse.set_left_button(True)
            self.dragging = True

        if self.dragging:
            sx, sy = self.drag_smoother.update(ref.x, ref.y)
            nx, ny = map_to_active_region(sx, sy)
            self.mouse.move_to(nx, ny)
            return "SÜRÜKLEME"

        return "YUMRUK (hareket ettirirsen sürükleme başlar)"

    def _handle_pointer(self, landmarks):
        frozen_l, clicked_l = self.left_pinch.update(landmarks, INDEX_TIP)
        frozen_r, clicked_r = self.right_pinch.update(landmarks, MIDDLE_TIP)
        frozen_d, clicked_d = self.double_click_pinch.update(landmarks, RING_TIP)

        if frozen_l or frozen_r or frozen_d:
            self.pointer_smoother.reset()
        else:
            idx = landmarks[INDEX_TIP]
            sx, sy = self.pointer_smoother.update(idx.x, idx.y)
            nx, ny = map_to_active_region(sx, sy)
            self.mouse.move_to(nx, ny)

        if clicked_l:
            self.mouse.click_left()
        if clicked_r:
            self.mouse.click_right()
        if clicked_d:
            self.mouse.double_click()

        if frozen_d:
            return "ÇİFT TIK"
        if frozen_r:
            return "SAĞ TIK"
        if frozen_l:
            return "SOL TIK"
        return "FARE MODU"
