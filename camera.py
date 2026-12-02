"""Background webcam capture and real-time face comparison."""

from __future__ import annotations

import queue
import threading
from dataclasses import dataclass

import cv2
import numpy as np

from face_recognition_module import FaceMatch, detect_and_compare


@dataclass(frozen=True)
class CameraEvent:
    kind: str
    frame: np.ndarray | None = None
    faces: tuple[FaceMatch, ...] = ()
    message: str = ""


class CameraWorker:
    """Read webcam frames off the UI thread and publish the latest result."""

    def __init__(
        self,
        reference_encoding: np.ndarray,
        events: queue.Queue[CameraEvent],
        camera_index: int = 0,
    ) -> None:
        self._reference_encoding = reference_encoding
        self._events = events
        self._camera_index = camera_index
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    @property
    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> None:
        if self.is_running:
            return
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._capture,
            name="face-recognition-camera",
            daemon=True,
        )
        self._thread.start()

    def stop(self, timeout: float = 5.0) -> bool:
        """Request camera shutdown and wait for its capture handle to be released."""
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=timeout)
        return not self.is_running

    def _publish(self, event: CameraEvent) -> None:
        try:
            self._events.put_nowait(event)
        except queue.Full:
            try:
                self._events.get_nowait()
            except queue.Empty:
                pass
            self._events.put_nowait(event)

    def _capture(self) -> None:
        capture: cv2.VideoCapture | None = None
        try:
            capture = cv2.VideoCapture(self._camera_index)
            if not capture.isOpened():
                self._publish(
                    CameraEvent(
                        kind="error",
                        message=(
                            "Could not open the webcam. Check that it is connected "
                            "and that camera permission is enabled."
                        ),
                    )
                )
                return

            self._publish(CameraEvent(kind="started"))
            while not self._stop_event.is_set():
                success, frame = capture.read()
                if not success:
                    if not self._stop_event.is_set():
                        self._publish(
                            CameraEvent(
                                kind="error",
                                message="The webcam stopped providing video frames.",
                            )
                        )
                    break

                faces = detect_and_compare(frame, self._reference_encoding)
                self._publish(
                    CameraEvent(
                        kind="frame",
                        frame=frame,
                        faces=tuple(faces),
                    )
                )
        except Exception as exc:
            self._publish(
                CameraEvent(
                    kind="error",
                    message=f"Camera processing failed: {exc}",
                )
            )
        finally:
            if capture is not None:
                capture.release()
            self._publish(CameraEvent(kind="stopped"))
