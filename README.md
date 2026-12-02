# Real-Time Face Recognition System

A beginner-friendly desktop project using Python, OpenCV, `face_recognition`, NumPy, and Tkinter. It stores one reference photo and its face encoding locally, then compares detected webcam faces with that reference.

## Features

- Upload JPG, JPEG, or PNG images and preview the registered photo.
- Require exactly one face in the reference image; a missing or multiple-face photo is rejected.
- Store the reference image and numeric face encoding in the local `data/` directory.
- Read live webcam video, draw a green box for a match and a red box for an unknown face, and show the face distance.
- Stop the camera, clear the reference, and release the webcam when the application closes.

## Requirements

- Python 3.10 or newer
- A webcam
- Webcam permission for your terminal or VS Code on macOS

`face_recognition` depends on dlib. Installing it may require a C++ build toolchain if a compatible wheel is unavailable for your Python and operating system.

## Install

Open this project folder in VS Code. In the integrated terminal, create and activate a virtual environment:

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If dependency installation fails while building dlib, install the platform's C++ compiler/build tools and retry. On macOS, the Xcode Command Line Tools provide the compiler toolchain:

```bash
xcode-select --install
```

In VS Code, choose the virtual environment as the interpreter using **Python: Select Interpreter** from the Command Palette.

## Run

With the virtual environment activated:

```bash
python main.py
```

1. Select **Upload Reference Image** and choose a clear photo containing one face.
2. Select **Start Recognition** and grant camera permission if prompted.
3. Read the match status and distance shown on the video. A lower distance means the encoding is closer; the default match threshold is `0.6`.
4. Select **Stop Camera** when finished. **Clear Reference Image** removes the locally stored registration.

The app's Tkinter window requires a desktop session; it will not open in a headless terminal.

## How it works

1. `face_recognition_module.py` loads the selected photograph and computes a 128-number face encoding. The app rejects images where it finds zero or more than one face.
2. `database.py` stores a copy of the image and the encoding as JSON in `data/`. The encoding is numeric data, not a password or identity-proofing credential.
3. `camera.py` reads webcam frames using OpenCV on a background thread. OpenCV's Haar-cascade detector supplies face rectangles; `face_recognition` computes encodings for those regions and compares each one with the registered encoding.
4. The app labels a face as matched when the face distance is at most `0.6`. The distance is displayed rather than a probability or guaranteed confidence score.

Face recognition is sensitive to lighting, pose, camera quality, and detector accuracy. This project is an educational demonstration, not a secure authentication or access-control system. Use it only with the consent of the people whose images are processed.

## Project files

- `main.py` — Tkinter desktop interface and user interactions.
- `face_recognition_module.py` — reference encoding, face detection, and comparison.
- `camera.py` — webcam worker and camera lifecycle.
- `database.py` — local reference storage.
- `requirements.txt` — Python dependencies.

## Troubleshooting

- **Could not open the webcam:** Close other apps using it, check the selected camera, and grant camera permission to VS Code/Terminal in system privacy settings. The app currently opens camera index `0`.
- **`cv2` has no `CascadeClassifier`:** Install the OpenCV 4.x dependency from `requirements.txt` in the same virtual environment used to run the app: `python -m pip install --force-reinstall "opencv-python>=4.8,<5"`.
- **No face detected in the photo:** Use a well-lit, front-facing image with the face unobstructed.
- **Reference photo contains multiple faces:** Crop or choose a photo containing only the person to register.
- **Faces are not recognized reliably:** Improve lighting, face the camera, move closer, and avoid blur. The Haar detector may miss angled faces. The threshold is defined by `MATCH_TOLERANCE` in `face_recognition_module.py`.
- **`face_recognition` / dlib installation error:** Confirm your Python version and install the operating system's C++ build prerequisites, then rerun the requirements installation.
- **Tkinter is unavailable:** Install the Python distribution's Tk support (on some Linux distributions this is a separate `python3-tk` package).
- **Camera permission changes:** Restart the application after granting permission.

## Data location

The registered image and face encoding are stored under the project's `data/` folder. Choose **Clear Reference Image** to delete them.
