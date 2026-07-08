"""pynput tabanli klavye kontrolu: harf yazma ve ozel tuslar (Enter, Backspace,
ok tuslari, medya/ses tuslari)."""
from pynput.keyboard import Controller, Key


class KeyboardController:
    def __init__(self):
        self._kb = Controller()

    def type_char(self, ch):
        self._kb.type(ch)

    def _tap(self, key):
        self._kb.press(key)
        self._kb.release(key)

    def enter(self):
        self._tap(Key.enter)

    def backspace(self):
        self._tap(Key.backspace)

    def space(self):
        self._tap(Key.space)

    def tab(self):
        self._tap(Key.tab)

    def arrow_left(self):
        self._tap(Key.left)

    def arrow_right(self):
        self._tap(Key.right)

    def arrow_up(self):
        self._tap(Key.up)

    def arrow_down(self):
        self._tap(Key.down)

    def volume_up(self):
        self._tap(Key.media_volume_up)

    def volume_down(self):
        self._tap(Key.media_volume_down)

    def volume_mute(self):
        self._tap(Key.media_volume_mute)
