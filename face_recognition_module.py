"""Face detection and face-encoding comparison helpers."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import cv2
import face_recognition
import numpy as np


MATCH_TOLERANCE = 0.6


@dataclass(frozen=True)
class FaceMatch:
    left: int
    top: int
    right: int
    bottom: int
    matched: bool
    distance: float | None


@lru_cache(maxsize=1)
def _face_detector() -> cv2.CascadeClassifier:
    cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    if cascade.empty():
        raise RuntimeError("OpenCV could not load its frontal-face detector.")
    return cascade


def extract_reference_encoding(image_path: str | Path) -> np.ndarray:
    """Load an image and require exactly one detectable face."""
    image = face_recognition.load_image_file(str(image_path))
    encodings = face_recognition.face_encodings(image)
    if not encodings:
        raise ValueError("No face was detected. Choose a clear, front-facing photo.")
    if len(encodings) != 1:
        raise ValueError(
            "The reference photo must contain exactly one face. "
            "Choose a photo with only the person to register."
        )
    return np.asarray(encodings[0], dtype=float)


def detect_and_compare(
    frame_bgr: np.ndarray,
    reference_encoding: np.ndarray,
) -> list[FaceMatch]:
    """Detect faces with OpenCV and compare each face encoding to the reference."""
    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
    scale = 0.5
    smaller_gray = cv2.resize(gray, None, fx=scale, fy=scale)
    rectangles = _face_detector().detectMultiScale(
        smaller_gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30),
    )
    if len(rectangles) == 0:
        return []

    locations = []
    boxes = []
    for x, y, width, height in rectangles:
        left = int(x / scale)
        top = int(y / scale)
        right = int((x + width) / scale)
        bottom = int((y + height) / scale)
        locations.append((top, right, bottom, left))
        boxes.append((left, top, right, bottom))

    frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    results = []
    for box, location in zip(boxes, locations):
        encodings = face_recognition.face_encodings(
            frame_rgb,
            known_face_locations=[location],
        )
        distance = None
        matched = False
        if encodings:
            distance = float(
                face_recognition.face_distance(
                    np.asarray([reference_encoding]),
                    encodings[0],
                )[0]
            )
            matched = distance <= MATCH_TOLERANCE
        results.append(
            FaceMatch(
                left=box[0],
                top=box[1],
                right=box[2],
                bottom=box[3],
                matched=matched,
                distance=distance,
            )
        )
    return results
