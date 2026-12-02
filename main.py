"""Tkinter interface for the real-time face recognition project."""

from __future__ import annotations

import queue
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import cv2
import numpy as np
from PIL import Image, ImageTk

import database
from camera import CameraEvent, CameraWorker
from face_recognition_module import FaceMatch, extract_reference_encoding


class FaceRecognitionApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Real-Time Face Recognition System")
        self.root.geometry("1100x720")
        self.root.minsize(900, 620)
        self.root.configure(bg="#f3f6fb")

        self.reference_path: Path | None = None
        self.reference_encoding: np.ndarray | None = None
        self.reference_photo: ImageTk.PhotoImage | None = None
        self.live_photo: ImageTk.PhotoImage | None = None
        self.events: queue.Queue[CameraEvent] = queue.Queue(maxsize=2)
        self.camera_worker: CameraWorker | None = None

        self._configure_styles()
        self._build_layout()
        self._load_saved_reference()
        self._update_controls()
        self.root.protocol("WM_DELETE_WINDOW", self._close)
        self.root.after(30, self._poll_camera_events)

    def _configure_styles(self) -> None:
        style = ttk.Style()
        style.configure("TFrame", background="#f3f6fb")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure(
            "Title.TLabel",
            background="#f3f6fb",
            foreground="#17233b",
            font=("Helvetica", 22, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background="#f3f6fb",
            foreground="#667085",
            font=("Helvetica", 10),
        )
        style.configure(
            "Section.TLabel",
            background="#ffffff",
            foreground="#17233b",
            font=("Helvetica", 13, "bold"),
        )
        style.configure(
            "Status.TLabel",
            background="#ffffff",
            foreground="#344054",
            font=("Helvetica", 10),
        )
        style.configure(
            "TButton",
            font=("Helvetica", 10, "bold"),
            padding=(10, 8),
        )
        style.configure("Accent.TButton", foreground="#155eef")
        style.configure("Danger.TButton", foreground="#b42318")

    def _build_layout(self) -> None:
        header = ttk.Frame(self.root, padding=(24, 20, 24, 12))
        header.pack(fill="x")
        ttk.Label(
            header,
            text="Real-Time Face Recognition System",
            style="Title.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            header,
            text="Register one reference photo, then verify it against a live webcam feed.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(5, 0))

        content = ttk.Frame(self.root, padding=(20, 8, 20, 20))
        content.pack(fill="both", expand=True)
        content.columnconfigure(0, weight=1, minsize=300)
        content.columnconfigure(1, weight=2, minsize=450)
        content.rowconfigure(0, weight=1)

        left = ttk.Frame(content, style="Card.TFrame", padding=18)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left.columnconfigure(0, weight=1)

        ttk.Label(left, text="Registered face", style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.preview = tk.Label(
            left,
            text="No reference image registered",
            bg="#f2f4f7",
            fg="#667085",
            relief="flat",
            height=12,
        )
        self.preview.grid(row=1, column=0, sticky="nsew", pady=(12, 10))

        self.user_info = ttk.Label(
            left,
            text="No registered user",
            style="Status.TLabel",
            wraplength=280,
        )
        self.user_info.grid(row=2, column=0, sticky="w", pady=(0, 14))

        self.upload_button = ttk.Button(
            left,
            text="Upload Reference Image",
            style="Accent.TButton",
            command=self._upload_reference,
        )
        self.upload_button.grid(row=3, column=0, sticky="ew", pady=4)
        self.start_button = ttk.Button(
            left,
            text="Start Recognition",
            command=self._start_camera,
        )
        self.start_button.grid(row=4, column=0, sticky="ew", pady=4)
        self.stop_button = ttk.Button(
            left,
            text="Stop Camera",
            style="Danger.TButton",
            command=self._stop_camera,
        )
        self.stop_button.grid(row=5, column=0, sticky="ew", pady=4)
        self.clear_button = ttk.Button(
            left,
            text="Clear Reference Image",
            command=self._clear_reference,
        )
        self.clear_button.grid(row=6, column=0, sticky="ew", pady=(4, 0))

        right = ttk.Frame(content, style="Card.TFrame", padding=18)
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)
        ttk.Label(right, text="Live webcam", style="Section.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 12)
        )
        self.video = tk.Label(
            right,
            text="Camera is stopped",
            bg="#101828",
            fg="#d0d5dd",
            font=("Helvetica", 12),
        )
        self.video.grid(row=1, column=0, sticky="nsew")
        self.status = ttk.Label(
            right,
            text="Upload a reference image to begin.",
            style="Status.TLabel",
            wraplength=600,
        )
        self.status.grid(row=2, column=0, sticky="w", pady=(12, 0))

    def _load_saved_reference(self) -> None:
        try:
            saved = database.load_reference()
            if saved is not None:
                self.reference_path, self.reference_encoding = saved
                self._show_reference()
                self.status.configure(
                    text="Reference face registered. Start recognition when ready."
                )
        except (OSError, ValueError) as exc:
            messagebox.showerror("Saved reference unavailable", str(exc), parent=self.root)

    def _upload_reference(self) -> None:
        selected = filedialog.askopenfilename(
            title="Select a reference face image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png"),
                ("JPEG images", "*.jpg *.jpeg"),
                ("PNG images", "*.png"),
            ],
        )
        if not selected:
            return

        try:
            encoding = extract_reference_encoding(selected)
            database.save_reference(selected, encoding)
            saved = database.load_reference()
            if saved is None:
                raise RuntimeError("The reference data could not be loaded after saving.")
            self.reference_path = saved[0]
            self.reference_encoding = encoding
            self._show_reference()
            self.status.configure(text="Reference face registered successfully.")
            messagebox.showinfo(
                "Registration complete",
                "The reference face was saved locally and is ready to use.",
                parent=self.root,
            )
        except (OSError, ValueError, RuntimeError) as exc:
            messagebox.showerror("Could not register face", str(exc), parent=self.root)
        except Exception as exc:
            messagebox.showerror(
                "Image processing failed",
                f"The image could not be processed: {exc}",
                parent=self.root,
            )

        self._update_controls()

    def _show_reference(self) -> None:
        if self.reference_path is None:
            return
        with Image.open(self.reference_path) as image:
            image = image.convert("RGB")
            image.thumbnail((300, 240))
            self.reference_photo = ImageTk.PhotoImage(image)
        self.preview.configure(image=self.reference_photo, text="", height=0)
        self.user_info.configure(
            text=f"Registered reference: {self.reference_path.name}"
        )

    def _start_camera(self) -> None:
        if self.reference_encoding is None:
            messagebox.showinfo(
                "Reference required",
                "Upload a reference image before starting recognition.",
                parent=self.root,
            )
            return
        self.events = queue.Queue(maxsize=2)
        self.camera_worker = CameraWorker(self.reference_encoding, self.events)
        self.camera_worker.start()
        self.status.configure(text="Opening webcam...")
        self._update_controls()

    def _stop_camera(self) -> bool:
        if self.camera_worker is not None:
            stopped = self.camera_worker.stop()
            if not stopped:
                self.status.configure(
                    text="Waiting for the webcam to release. Please try stopping again."
                )
                return False
        self.camera_worker = None
        self.status.configure(text="Camera stopped.")
        self.video.configure(image="", text="Camera is stopped")
        self.live_photo = None
        self._update_controls()
        return True

    def _poll_camera_events(self) -> None:
        latest_frame: CameraEvent | None = None
        while True:
            try:
                event = self.events.get_nowait()
            except queue.Empty:
                break

            if event.kind == "started":
                self.status.configure(text="Camera is running. Looking for faces...")
            elif event.kind == "error":
                self.status.configure(text=event.message)
                messagebox.showerror("Camera error", event.message, parent=self.root)
            elif event.kind == "frame":
                latest_frame = event
            elif event.kind == "stopped" and (
                self.camera_worker is None or not self.camera_worker.is_running
            ):
                self._update_controls()

        if latest_frame is not None:
            self._show_live_frame(latest_frame)
        self.root.after(30, self._poll_camera_events)

    def _show_live_frame(self, event: CameraEvent) -> None:
        if event.frame is None:
            return
        frame = event.frame.copy()
        status_messages = []
        for face in event.faces:
            self._draw_face(frame, face)
            result = "Face Matched" if face.matched else "Unknown Face"
            if face.distance is None:
                status_messages.append(result)
            else:
                status_messages.append(f"{result} (distance: {face.distance:.2f})")

        if status_messages:
            self.status.configure(text="  |  ".join(status_messages))
        else:
            self.status.configure(text="No face detected. Looking for faces...")

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = Image.fromarray(rgb)
        image.thumbnail((720, 520))
        self.live_photo = ImageTk.PhotoImage(image)
        self.video.configure(image=self.live_photo, text="")

    @staticmethod
    def _draw_face(frame: np.ndarray, face: FaceMatch) -> None:
        color = (42, 168, 91) if face.matched else (220, 76, 70)
        label = "Face Matched" if face.matched else "Unknown Face"
        if face.distance is not None:
            label = f"{label} | {face.distance:.2f}"
        cv2.rectangle(
            frame,
            (face.left, face.top),
            (face.right, face.bottom),
            color,
            2,
        )
        cv2.putText(
            frame,
            label,
            (face.left, max(24, face.top - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            color,
            2,
            cv2.LINE_AA,
        )

    def _clear_reference(self) -> None:
        if not self._stop_camera():
            return
        try:
            database.clear_reference()
        except OSError as exc:
            messagebox.showerror("Could not clear reference", str(exc), parent=self.root)
            return
        self.reference_path = None
        self.reference_encoding = None
        self.reference_photo = None
        self.preview.configure(
            image="",
            text="No reference image registered",
            height=12,
        )
        self.user_info.configure(text="No registered user")
        self.status.configure(text="Upload a reference image to begin.")
        self._update_controls()

    def _update_controls(self) -> None:
        running = self.camera_worker is not None and self.camera_worker.is_running
        self.upload_button.configure(state="disabled" if running else "normal")
        self.clear_button.configure(state="disabled" if running else "normal")
        self.start_button.configure(
            state="normal"
            if self.reference_encoding is not None and not running
            else "disabled"
        )
        self.stop_button.configure(state="normal" if running else "disabled")

    def _close(self) -> None:
        if self.camera_worker is not None and not self.camera_worker.stop():
            messagebox.showwarning(
                "Camera still stopping",
                "The webcam has not released yet. Wait a moment and close again.",
                parent=self.root,
            )
            return
        self.root.destroy()


def main() -> None:
    root = tk.Tk()
    FaceRecognitionApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
