"""MediaPipe Hand Landmarker wrapper: runs on a video frame and returns landmarks."""
import os

import mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core.base_options import BaseOptions

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "hand_landmarker.task")


class HandTracker:
    def __init__(self, num_hands=2, min_detection_confidence=0.5, min_presence_confidence=0.5,
                 min_tracking_confidence=0.5):
        options = vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=num_hands,
            min_hand_detection_confidence=min_detection_confidence,
            min_hand_presence_confidence=min_presence_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self._landmarker = vision.HandLandmarker.create_from_options(options)
        self._timestamp_ms = 0

    def process(self, frame_rgb):
        """frame_rgb: HxWx3 numpy array (RGB). Returns HandLandmarkerResult."""
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        self._timestamp_ms += 1
        return self._landmarker.detect_for_video(mp_image, self._timestamp_ms)

    def close(self):
        self._landmarker.close()


def get_handedness_labels(result):
    """result.handedness'i hand_landmarks ile ayni sirada "Left"/"Right"
    etiketlerine cevirir.

    main.py karede cv2.flip(frame, 1) ile aynali (selfie) goruntu kullaniyor.
    MediaPipe, aynali olmayan bir goruntu varsayarak el yonunu tahmin ettigi
    icin, aynalanmis goruntude tespit ettigi etiket kullanicinin gercek eliyle
    TERS cikar (sag el aynada sol gibi gorunur). Bu yuzden etiket burada
    ters cevrilerek duzeltilir. Ters geldigini gozlemlersen bu satiri kaldirmak
    yeterli olur."""
    labels = []
    for hand in result.handedness:
        raw = hand[0].category_name
        labels.append("Left" if raw == "Right" else "Right")
    return labels
