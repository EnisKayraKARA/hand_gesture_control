"""KLAVYE MODU: sanal klavye uzerinde gezinme + pinch ile tus secimi."""
from gestures import INDEX_TIP, PinchClickDetector
from keyboard_layout import build_keyboard_layout, find_key_at
from mapping import map_to_active_region
from smoothing import OneEuroSmoother


class KeyboardMode:
    def __init__(self, mouse, keyboard, screen_w, screen_h):
        self.mouse = mouse
        self.keyboard = keyboard
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.layout = build_keyboard_layout(screen_w, screen_h)
        self.smoother = OneEuroSmoother(min_cutoff=1.0, beta=2.0)
        # Fare Modu'nun aksine burada daha gevsek esikler kullanilir - tuslara
        # basmak icin parmaklarin cok hassas/tam pinch yapmasi gerekmesin.
        self.pinch = PinchClickDetector(freeze_threshold=0.35, click_threshold=0.22,
                                         exit_threshold=0.45, retrigger_threshold=0.28)
        self._last_norm_pos = (0.5, 0.5)

    def reset(self):
        self.smoother.reset()
        self.pinch.reset()

    def update(self, landmarks, states):
        """Returns (status_text, hovered_key_or_None)."""
        idx = landmarks[INDEX_TIP]
        frozen, clicked = self.pinch.update(landmarks, INDEX_TIP)

        if frozen:
            self.smoother.reset()
        else:
            sx, sy = self.smoother.update(idx.x, idx.y)
            nx, ny = map_to_active_region(sx, sy)
            self.mouse.move_to(nx, ny)
            self._last_norm_pos = (nx, ny)

        nx, ny = self._last_norm_pos
        screen_x = max(0.0, min(1.0, nx)) * self.screen_w
        screen_y = max(0.0, min(1.0, ny)) * self.screen_h
        hovered = find_key_at(self.layout, screen_x, screen_y)

        if clicked and hovered:
            self._activate_key(hovered)

        status = "KLAVYE MODU"
        if hovered:
            status += f" [{hovered['label']}]"
        return status, hovered

    def _activate_key(self, key):
        action = key["action"]
        if action == "char":
            self.keyboard.type_char(key["value"])
        elif action == "space":
            self.keyboard.space()
        elif action == "backspace":
            self.keyboard.backspace()
        elif action == "enter":
            self.keyboard.enter()
