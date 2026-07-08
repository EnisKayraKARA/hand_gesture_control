"""pynput tabanli fare kontrolu (Windows ekran boyutu icin ctypes)."""
import ctypes

from pynput.mouse import Button, Controller


def get_screen_size():
    user32 = ctypes.windll.user32
    user32.SetProcessDPIAware()
    return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)


class MouseController:
    def __init__(self):
        self._mouse = Controller()
        self.screen_w, self.screen_h = get_screen_size()
        self._left_down = False
        self._right_down = False

    def move_to(self, norm_x, norm_y):
        """norm_x, norm_y: 0.0-1.0 araliginda normalize koordinat."""
        x = int(max(0.0, min(1.0, norm_x)) * (self.screen_w - 1))
        y = int(max(0.0, min(1.0, norm_y)) * (self.screen_h - 1))
        self._mouse.position = (x, y)

    def set_left_button(self, pressed):
        if pressed and not self._left_down:
            self._mouse.press(Button.left)
            self._left_down = True
        elif not pressed and self._left_down:
            self._mouse.release(Button.left)
            self._left_down = False

    def set_right_button(self, pressed):
        if pressed and not self._right_down:
            self._mouse.press(Button.right)
            self._right_down = True
        elif not pressed and self._right_down:
            self._mouse.release(Button.right)
            self._right_down = False

    def click_left(self):
        self._mouse.click(Button.left)

    def click_right(self):
        self._mouse.click(Button.right)

    def double_click(self):
        self._mouse.click(Button.left, 2)
