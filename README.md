# Drone Detection and Tracking System using YOLO and OpenCV

A real-time computer vision project that detects airborne targets, tracks them across frames, and triggers alerts when they enter a restricted zone.

> This repository is GitHub-ready and can be uploaded directly.

## Features
- Real-time object detection using **Ultralytics YOLO**
- Live webcam or video file support
- Simple centroid-based tracking with persistent IDs
- Restricted-zone intrusion detection
- Audio + console alert system
- Automatic snapshot saving when intrusion happens
- Clean structure for future upgrades such as DeepSORT, radar fusion, or dashboard integration

## Important Note
Default YOLO models usually **do not include a dedicated `drone` class**.

So you have two practical paths:
1. Use this project structure exactly as-is and mention it is **extendable to drone detection with custom-trained weights**.
2. Replace the default model with a **custom drone-trained YOLO model**.

## Project Structure
```text
.
├── main.py
├── tracker.py
├── alert_system.py
├── requirements.txt
├── README.md
├── .gitignore
└── assets/
    └── alert.mp3   # add your own alert sound here
```

## Installation
```bash
python -m venv venv
```

### Activate environment
#### Windows
```bash
venv\Scripts\activate
```

#### macOS / Linux
```bash
source venv/bin/activate
```

### Install dependencies
```bash
pip install -r requirements.txt
```

## Run with Webcam
```bash
python main.py
```

## Run with Video File
```bash
python main.py --source sample_video.mp4
```

## Optional Arguments
```bash
python main.py --source 0 --model yolov8n.pt --conf 0.35 --zone 100 100 300 300
```

### Arguments
- `--source` : webcam index, video file path, or stream URL
- `--model` : YOLO model weights path
- `--conf` : confidence threshold
- `--zone X Y W H` : restricted zone rectangle
- `--target-labels` : labels to monitor as intrusion targets
- `--save-dir` : folder for saved intrusion snapshots
- `--alert-sound` : path to alert audio file
- `--cooldown` : minimum delay between repeated alerts

## How It Works
1. OpenCV captures frames from webcam or video.
2. YOLO detects objects in each frame.
3. A centroid tracker assigns object IDs across frames.
4. If a tracked target enters the restricted zone, the system:
   - shows a warning on screen
   - prints a console alert
   - plays an alert sound if available
   - saves a snapshot

## Suggested GitHub Topics
`python` `opencv` `yolo` `ultralytics` `computer-vision` `drone-detection` `tracking` `surveillance` `defense-ai`

## Suggested Resume Description
Built a real-time surveillance prototype using YOLO and OpenCV to detect airborne targets, track movement across video frames, and trigger intrusion alerts inside restricted zones. Designed modular Python components for detection, tracking, alerting, and evidence snapshot capture.

## Future Enhancements
- Custom YOLO model trained specifically on drones
- DeepSORT / ByteTrack integration
- Email, SMS, or webhook alerts
- Multi-camera coverage
- Edge deployment on Jetson Nano or Raspberry Pi
- Dashboard for event logs and replay

## License
You may use this project for academic, portfolio, and demonstration purposes.
