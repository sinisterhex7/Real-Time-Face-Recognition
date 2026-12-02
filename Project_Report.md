# Real-Time Face Recognition System

## Project Report

**Subject:** Biometric Traits  
**Project type:** Desktop application  
**Student name:** ______________________________  
**Roll number:** ________________________________  
**Institution:** _________________________________  
**Academic year:** ______________________________  
**Date:** _______________________________________

## Abstract

This project implements a desktop application for registering one reference face and comparing faces detected in a live webcam feed with that reference. The user selects a JPG, JPEG, or PNG photograph. The application extracts a numerical face encoding and stores it with a local copy of the image. During recognition, OpenCV reads webcam frames and detects face regions. The `face_recognition` library encodes each detected region and calculates its distance from the registered encoding. The interface displays a green rectangle and “Face Matched” for a result within the configured threshold, or a red rectangle and “Unknown Face” otherwise.

The project demonstrates a basic biometric identification workflow for educational use. It is not designed or evaluated as secure authentication software.

## 1. Introduction

Biometric systems use measurable human characteristics to distinguish or verify individuals. Face recognition is a biometric technique that represents a detected face using numerical features and compares those features with a stored reference.

This project provides a small, locally operated demonstration of that process. It combines image registration, face detection, face encoding comparison, a graphical interface, and webcam lifecycle management in a Python desktop application.

## 2. Objectives

- Allow a user to select and preview a reference photograph.
- Detect and encode exactly one face in the selected photograph.
- Store the reference image and encoding locally.
- Read live video from the computer's webcam.
- Detect faces in the video and compare them with the registered encoding.
- Display the match result and face distance in the interface.
- Provide controls to start and stop recognition and clear the registration.
- Handle missing faces, multiple faces in the reference image, and camera errors.

## 3. Scope

The application supports a single registered reference face at a time. It processes one webcam feed, uses local files for storage, and does not require a remote account or recognition service. The application is intended for demonstration and learning; it does not provide liveness detection, presentation-attack detection, access-control protections, or an accuracy guarantee.

## 4. Technologies

| Technology | Use in the project |
|---|---|
| Python | Application language |
| Tkinter | Desktop graphical interface |
| OpenCV 4.x (`opencv-python`) | Webcam capture, frame conversion, and Haar-cascade face detection |
| `face_recognition` | Face encoding extraction and face-distance comparison |
| NumPy | Numerical encoding and image data handling |
| Pillow | Loading and displaying reference and webcam images in Tkinter |

## 5. System Design

### 5.1 Project modules

| File | Responsibility |
|---|---|
| `main.py` | Builds the interface and coordinates registration, camera controls, status messages, and previews |
| `face_recognition_module.py` | Extracts the reference encoding, detects webcam face regions, and compares encodings |
| `camera.py` | Runs webcam capture and recognition on a background thread, publishing results to the interface |
| `database.py` | Saves, loads, validates, and clears the local reference image and encoding |
| `requirements.txt` | Lists Python package dependencies |
| `README.md` | Installation, run instructions, and troubleshooting |

### 5.2 Processing flow

1. **Registration:** The user selects an image. The application extracts face encodings and accepts the image only when exactly one face is found.
2. **Local storage:** A copy of the image and its 128-value face encoding are saved in the project's `data/` directory. The encoding is stored in JSON.
3. **Camera startup:** The application opens camera index `0` and reads frames in a worker thread so that video processing does not run on the Tkinter event loop.
4. **Detection:** Each frame is converted from BGR to grayscale and resized for OpenCV's frontal-face Haar-cascade detector. Detected regions are converted to face locations.
5. **Comparison:** The regions are encoded and compared with the registered encoding using face distance.
6. **Display:** A distance at or below `0.6` is labelled “Face Matched” and shown with a green box. A larger distance is labelled “Unknown Face” and shown with a red box. The numerical distance is displayed; it is not a probability.
7. **Shutdown:** Stopping the camera or closing the window signals the worker to stop and releases the OpenCV capture handle.

### 5.3 Stored data

The `data/` directory contains the reference image and `reference_encoding.json`. The JSON document contains the stored image filename and numerical encoding. The **Clear Reference Image** control removes the application's saved image and encoding.

## 6. User Interface

The interface includes:

- **Upload Reference Image** to select a JPG, JPEG, or PNG file.
- A reference-image preview and registered image filename.
- **Start Recognition** and **Stop Camera** controls.
- A live webcam display with coloured face rectangles and labels.
- Recognition status and face-distance display.
- **Clear Reference Image** to remove the locally stored registration.

Recognition can be started only after a reference image has been registered. Upload and clear controls are disabled while the camera worker is active.

## 7. Installation and Operation

### 7.1 Prerequisites

- Python 3.10 or newer.
- A webcam and permission for the terminal or VS Code to use it.
- A desktop session with Tkinter available.
- A supported OpenCV 4.x installation. `face_recognition` depends on dlib, which may require platform-specific build tools when installing.

### 7.2 macOS and Linux

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

### 7.3 Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

If OpenCV 5.x is already installed in the active environment, reinstall the supported version:

```bash
python -m pip install --force-reinstall "opencv-python>=4.8,<5"
```

In VS Code, select `.venv` with **Python: Select Interpreter** and use the integrated terminal to run the application.

## 8. Testing and Verification

The following checks were performed during development:

- Python source files passed `compileall` syntax validation.
- Local reference storage was checked by saving a sample encoding, loading it, verifying the copied image and encoding shape, and clearing the data.
- Recognition logic was exercised with a mocked face encoder for no-face and multiple-face registration cases, as well as matched, unknown, and detected-but-unencodable webcam face results.
- Camera worker startup failure and capture release behavior were checked using a mocked capture device.

These are focused software checks, not a full hardware acceptance test. A real face-recognition library installation, real photographs, and a physical webcam were not available for end-to-end testing in the development environment. The system should be tested on the target computer after installing dependencies and granting camera access.

## 9. Limitations

- Recognition quality depends on lighting, face pose, image sharpness, camera quality, and detector behavior.
- The Haar-cascade detector may miss angled, partially obstructed, or distant faces.
- The threshold of `0.6` is a configurable comparison threshold, not a measured accuracy or confidence percentage.
- No formal false-acceptance or false-rejection evaluation has been conducted.
- Only one reference identity is supported.
- The system does not establish that a live face belongs to a physically present person; it has no liveness detection.
- Dependency installation, particularly dlib, can vary by Python version and operating system.

## 10. Privacy and Responsible Use

Face images and derived encodings are biometric data. The application stores them locally in the project directory; access to that directory should be limited to the intended user. Obtain informed consent before registering or processing anyone else's face. Remove stored data when it is no longer needed.

This project is an academic demonstration and should not be used by itself for security decisions, identity proofing, employment decisions, or access control. A displayed match is a similarity-threshold result and can be incorrect.

## 11. Possible Future Improvements

- Add an option to choose a camera when multiple webcams are available.
- Add configurable matching thresholds and explain their trade-offs.
- Add automated tests using maintained test fixtures and dependency isolation.
- Improve face detection and evaluate recognition results on a consented test set.
- Add data encryption and a clearer data-retention workflow if the project is extended beyond a local demonstration.
- Add liveness checks only with careful evaluation and explicit user consent.

## 12. Conclusion

The Real-Time Face Recognition System demonstrates the main stages of a face-recognition workflow: registering a reference image, extracting and storing a face encoding, detecting faces in webcam frames, comparing encodings, and presenting a result through a desktop interface. The application is organized into separate modules and includes local data controls and camera cleanup. Its results are educational demonstrations rather than proof of identity or security-grade authentication.

## References

1. OpenCV documentation, image processing and `CascadeClassifier` APIs: https://docs.opencv.org/
2. `face_recognition` Python library documentation: https://face-recognition.readthedocs.io/
3. Python documentation, Tkinter — Python interface to Tcl/Tk: https://docs.python.org/3/library/tkinter.html
4. NumPy documentation: https://numpy.org/doc/
