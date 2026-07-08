"""Seffaf, tiklamaya kapali (click-through), her zaman ustte PyQt6 overlay penceresi.
Aktif modu, durum metnini ve (klavye modundaysa) sanal klavyeyi gosterir."""
from PyQt6.QtCore import Qt, QRect
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import QWidget


class Overlay(QWidget):
    def __init__(self, screen_w, screen_h):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowTransparentForInput
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setStyleSheet("background: transparent;")
        self.setGeometry(0, 0, screen_w, screen_h)

        self.status_text = ""
        self.keyboard_layout = None
        self.hovered_key = None

    def set_status(self, text):
        self.status_text = text
        self.raise_()
        self.update()

    def set_keyboard(self, layout, hovered_key):
        self.keyboard_layout = layout
        self.hovered_key = hovered_key
        self.raise_()
        self.update()

    def clear_keyboard(self):
        self.keyboard_layout = None
        self.hovered_key = None
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        painter.setPen(QPen(QColor(255, 255, 0)))
        painter.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        painter.drawText(20, 40, self.status_text)

        if self.keyboard_layout:
            for key in self.keyboard_layout:
                x, y, w, h = key["rect"]
                rect = QRect(int(x), int(y), int(w), int(h))
                is_hover = key is self.hovered_key

                painter.setPen(QPen(QColor(255, 255, 255, 180)))
                painter.setBrush(QColor(0, 200, 255, 160) if is_hover else QColor(30, 30, 30, 140))
                painter.drawRoundedRect(rect, 6, 6)

                painter.setPen(QPen(QColor(255, 255, 255)))
                painter.setFont(QFont("Segoe UI", 14))
                painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, key["label"])
