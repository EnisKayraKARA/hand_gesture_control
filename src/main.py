"""El Hareketleriyle Fare/Klavye Kontrolu - ana uygulama.

Kamera -> MediaPipe Hand Landmarker -> Mod Yoneticisi (FARE/KLAVYE/KISAYOL/MEDYA)
-> pynput (gercek OS eventleri) -> PyQt6 overlay (aktif mod + geri bildirim).

Ayrica landmarklarin goruldugu bir debug penceresi acilir (kucuk, bilgi amacli).

q: cikis (debug penceresi odaktayken)
"""
import os
import sys

# Qt6'nin otomatik yuksek-DPI olceklendirmesi kapatilir: mouse_controller,
# GetSystemMetrics ile FIZIKSEL piksel koordinati kullaniyor. Qt olceklendirmesi
# acik kalirsa overlay penceresi (ozellikle klavye) ekranin gorunur alaninin
# disina tasabiliyor (%125/%150 olcekli ekranlarda klavye tamamen gorunmez
# hale geliyordu). QApplication olusturulmadan ONCE ayarlanmali.
os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "0"
os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "0"
os.environ["QT_SCALE_FACTOR"] = "1"

import cv2
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication

from hand_tracker import HandTracker, get_handedness_labels
from keyboard_controller import KeyboardController
from mode_manager import ModeManager
from mouse_controller import MouseController
from overlay import Overlay

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17),
]


def draw_landmarks(frame, hand_landmarks):
    h, w = frame.shape[:2]
    points = [(int(lm.x * w), int(lm.y * h)) for lm in hand_landmarks]
    for start, end in HAND_CONNECTIONS:
        cv2.line(frame, points[start], points[end], (0, 255, 0), 2)
    for x, y in points:
        cv2.circle(frame, (x, y), 4, (0, 0, 255), -1)


class App:
    def __init__(self):
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            raise RuntimeError("Webcam açılamadı. Başka bir uygulama kamerayı kullanıyor olabilir.")

        self.tracker = HandTracker(num_hands=2)
        self.mouse = MouseController()
        self.keyboard = KeyboardController()
        self.mode_manager = ModeManager(self.mouse, self.keyboard)
        self.overlay = Overlay(self.mouse.screen_w, self.mouse.screen_h)
        self.overlay.show()

    def tick(self):
        ok, frame = self.cap.read()
        if not ok:
            return

        frame = cv2.flip(frame, 1)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self.tracker.process(frame_rgb)

        for hand_landmarks in result.hand_landmarks:
            draw_landmarks(frame, hand_landmarks)

        handedness = get_handedness_labels(result)
        status, keyboard_layout, hovered_key = self.mode_manager.update(result.hand_landmarks, handedness)

        self.overlay.set_status(status)
        if keyboard_layout:
            self.overlay.set_keyboard(keyboard_layout, hovered_key)
        else:
            self.overlay.clear_keyboard()

        cv2.putText(frame, status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
        cv2.imshow("Hand Tracking - Debug (q: cikis)", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            QApplication.instance().quit()

    def close(self):
        self.tracker.close()
        self.cap.release()
        cv2.destroyAllWindows()


def main():
    app = QApplication(sys.argv)

    hand_app = App()

    timer = QTimer()
    timer.timeout.connect(hand_app.tick)
    timer.start(16)

    exit_code = app.exec()
    hand_app.close()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
