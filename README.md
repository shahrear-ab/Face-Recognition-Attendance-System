# Face Recognition Attendance System using ESP32-CAM and Python 📷🧠

This project is a beginner-friendly, real-time Face Recognition Attendance System that combines an ESP32-CAM (for image capture over Wi-Fi) with Python (for face recognition and attendance logging).

The ESP32-CAM hosts HTTP camera endpoints, and the Python script pulls frames from those endpoints, recognizes faces, and stores attendance in a CSV file.

---

## ✨ Project Description

The system works in two stages:

1. Training phase: reads known face images from the training folder and generates face encodings.
2. Recognition phase: fetches live frames from ESP32-CAM, compares detected faces with known encodings, and marks attendance.

Attendance is written to `Attendance.csv` with `Name, Time, Date`.

---

## 🧰 Hardware Requirements

You will need:

- ESP32-CAM module (AI Thinker model is used in this project)
- FTDI programmer (or equivalent USB-to-Serial adapter)
- Jumper wires
- Stable 5V power source (recommended for ESP32-CAM reliability)

---

## 💻 Software Requirements

- Python 3.12 ONLY
- PlatformIO (VS Code extension or CLI)
- Git (optional but recommended)

---

## ⚠️ Python Version & Library Issues (CRITICAL)

This project depends on `face_recognition`, which currently has compatibility problems on newer Python versions.

### What fails on Python 3.13/3.14

- `face_recognition` does NOT work reliably with Python 3.13 or 3.14 in this setup.
- Users commonly see errors such as:
   - `No module named 'pkg_resources'`
   - `Please install face_recognition_models`

### Root cause

- `face_recognition_models` is an old package (published in 2017).
- It depends on `pkg_resources` from `setuptools`.
- Packaging/runtime behavior changed in Python 3.13+, and this dependency chain breaks in many environments.

### Required solution

- Use Python 3.12 exactly.
- Install `setuptools==80.0.0` before installing face recognition libraries.

---

## 🚀 Installation (Follow This Exact Order)

Run these commands from the project root in Windows terminal:

1. Create venv with Python 3.12

```powershell
py -3.12 -m venv .venv
```

2. Activate virtual environment

```powershell
.venv\Scripts\activate
```

3. Install setuptools first

```powershell
pip install setuptools==80.0.0
```

4. Install `dlib-bin` (not `dlib`)

```powershell
pip install dlib-bin
```

5. Install face_recognition

```powershell
pip install face_recognition
```

6. Install remaining core packages

```powershell
pip install opencv-python pandas numpy
```

Optional: if you want all packages from repository list:

```powershell
pip install -r requirements.txt
```

---

## 📦 Project Folder Structure

```text
Face_Recognition_Attendance_System/
├── face_detection_attendace.py
├── requirements.txt
├── face_encodings.pickle              # Generated after training
├── Attendance.csv                     # Generated during recognition
├── Training_images/
│   ├── .gitkeep
│   ├── person_one_1.jpg
│   ├── person_one_2.jpg
│   └── person_two_1.jpg
└── ESP32CAM_FaceRecognition/
      ├── platformio.ini
      ├── include/
      ├── lib/
      ├── src/
      │   ├── main.cpp
      │   └── wifi_secrets.h
      └── test/
```

---

## ⚙️ ESP32-CAM PlatformIO Setup

1. Open `ESP32CAM_FaceRecognition` in VS Code.
2. Ensure PlatformIO extension is installed.
3. Verify `platformio.ini` uses board `esp32cam`.
4. Create/edit `ESP32CAM_FaceRecognition/src/wifi_secrets.h`:

```cpp
#ifndef WIFI_SECRETS_H
#define WIFI_SECRETS_H

const char* WIFI_SSID = "YOUR_WIFI_NAME";
const char* WIFI_PASS = "YOUR_WIFI_PASSWORD";

#endif
```

5. Connect ESP32-CAM via FTDI (ensure proper flash wiring).
6. Build and upload firmware from PlatformIO.
7. Open Serial Monitor (115200 baud) and note ESP32 IP address.

Available camera endpoints after boot:

- `http://<ESP32_IP>/cam-lo.jpg`
- `http://<ESP32_IP>/cam-mid.jpg`
- `http://<ESP32_IP>/cam-hi.jpg`

---

## 🔐 WiFi Credentials Security

- Store credentials only in `ESP32CAM_FaceRecognition/src/wifi_secrets.h`.
- This file is ignored by git (already listed in `.gitignore`).
- Never push real SSID/password to public repositories.

---

## 🖼️ Training Images Folder Structure

Put known face photos into `Training_images/`.

Recommended naming:

- `elon_musk_1.jpg`
- `elon_musk_2.jpg`
- `john_doe_1.jpg`

How names are extracted in script:

- Removes extension (`.jpg`, `.png`, `.jpeg`, `.webp`)
- Removes trailing `_1`, `_2` (or `-1`, `-2`)
- Replaces `_` with spaces
- Converts to Title Case

So `john_doe_2.jpg` becomes `John Doe`.

---

## 🧠 How the System Works

### 1. Training Phase

- Script checks whether `face_encodings.pickle` exists.
- If not present, it loads all images from `Training_images/`.
- For each image:
   - Detect face location
   - Generate embedding (encoding)
   - Save encoding + person name
- Encodings are saved to `face_encodings.pickle`.

### 2. Recognition Phase

- Python fetches image frames from `ESP32_CAM_URL`.
- Faces are detected in each frame.
- Encodings are compared against known encodings.
- Best match is selected using face distance and tolerance.
- If recognized, attendance is written once per session per person.

---

## ▶️ Run the Project

1. Update ESP32 URL in `face_detection_attendace.py`:

```python
ESP32_CAM_URL = 'http://YOUR_ESP32_IP/cam-hi.jpg'
```

2. Run:

```powershell
python face_detection_attendace.py
```

---

## ⌨️ Keyboard Controls

The current script supports:

- `q` = quit
- `r` = retrain encodings and reload

Requested control reference:

- `s` = save (not implemented in current script)

If needed, `s` support can be added in a future update.

---

## 🧾 Sample `Attendance.csv` Output

```csv
Name,Time,Date
John Doe,09:12:44,2026-04-20
Elon Musk,09:13:02,2026-04-20
Jane Smith,09:14:19,2026-04-20
```

---

## 🛠️ Troubleshooting

| Error message | Fix |
|---|---|
| `No module named 'pkg_resources'` | `pip install setuptools==80.0.0` |
| `Please install face_recognition_models` | `pip install --force-reinstall face_recognition_models` |
| `dlib compilation failed` | Use `dlib-bin` instead of `dlib` |
| `numpy longdouble error` | Use `numpy==2.1.3` |

Additional checks:

- Ensure Python is exactly 3.12 (`py -3.12`).
- Confirm ESP32 and PC are on same Wi-Fi network.
- Open `http://<ESP32_IP>/cam-hi.jpg` in browser to verify camera feed.

---

## 📜 License

MIT License

This project is provided under the MIT License. You can use, modify, and distribute it with attribution.

---

## 🙌 Acknowledgments

- `face_recognition` library and the dlib ecosystem
- ESP32 and Arduino community
- PlatformIO for embedded development workflow
- OpenCV and NumPy contributors

---

If you cloned this repository, follow the installation order exactly and use Python 3.12 to avoid package compatibility issues. ✅
