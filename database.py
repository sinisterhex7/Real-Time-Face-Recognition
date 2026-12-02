"""Local storage for the single registered face."""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path
from typing import Sequence

import numpy as np


DATA_DIR = Path(__file__).resolve().parent / "data"
ENCODING_FILE = DATA_DIR / "reference_encoding.json"
IMAGE_PREFIX = "reference_image"
SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def save_reference(image_path: str | Path, encoding: Sequence[float]) -> None:
    """Save a copy of the reference image and its 128-value face encoding."""
    source = Path(image_path)
    if source.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError("Choose a JPG, JPEG, or PNG image.")
    if not source.is_file():
        raise FileNotFoundError(f"Image not found: {source}")

    values = np.asarray(encoding, dtype=float)
    if values.shape != (128,) or not np.isfinite(values).all():
        raise ValueError("The face encoding must contain 128 finite values.")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    image_path_in_store = DATA_DIR / f"{IMAGE_PREFIX}{source.suffix.lower()}"
    temporary_encoding = DATA_DIR / "reference_encoding.json.tmp"
    payload = {
        "image": image_path_in_store.name,
        "encoding": values.tolist(),
    }

    try:
        shutil.copy2(source, image_path_in_store)
        temporary_encoding.write_text(json.dumps(payload), encoding="utf-8")
        os.replace(temporary_encoding, ENCODING_FILE)
        for old_image in DATA_DIR.glob(f"{IMAGE_PREFIX}.*"):
            if old_image != image_path_in_store:
                old_image.unlink(missing_ok=True)
    except OSError:
        temporary_encoding.unlink(missing_ok=True)
        raise


def load_reference() -> tuple[Path, np.ndarray] | None:
    """Return the saved image and encoding, or None when no face is registered."""
    if not ENCODING_FILE.is_file():
        return None

    try:
        payload = json.loads(ENCODING_FILE.read_text(encoding="utf-8"))
        image_name = payload["image"]
        if (
            not isinstance(image_name, str)
            or Path(image_name).name != image_name
            or not image_name.startswith(f"{IMAGE_PREFIX}.")
            or Path(image_name).suffix.lower() not in SUPPORTED_EXTENSIONS
        ):
            raise ValueError("The saved reference image path is invalid.")

        image_path = DATA_DIR / image_name
        values = np.asarray(payload["encoding"], dtype=float)
        if not image_path.is_file():
            raise ValueError("The saved reference image is missing.")
        if values.shape != (128,) or not np.isfinite(values).all():
            raise ValueError("The saved face encoding is invalid.")
        return image_path, values
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        raise ValueError(f"Could not read the saved face data: {exc}") from exc


def clear_reference() -> None:
    """Remove only this application's saved reference image and encoding."""
    if DATA_DIR.exists():
        for image_path in DATA_DIR.glob(f"{IMAGE_PREFIX}.*"):
            image_path.unlink(missing_ok=True)
        ENCODING_FILE.unlink(missing_ok=True)
        (DATA_DIR / "reference_encoding.json.tmp").unlink(missing_ok=True)
