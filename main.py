from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import cv2
from ultralytics import YOLO

from alert_system import AlertManager
from tracker import CentroidTracker

DEFAULT_ZONE = (100, 100, 300, 300)  # x, y, w, h


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Drone Detection and Tracking System using YOLO and OpenCV"
    )
    parser.add_argument(
        "--source",
        default="0",
        help="Video source: webcam index (0), video path, or stream URL",
    )
    parser.add_argument(
        "--model",
        default="yolov8n.pt",
        help="Path to YOLO model weights",
    )
    parser.add_argument(
        "--conf",
        type=float,
        default=0.35,
        help="Confidence threshold",
    )
    parser.add_argument(
        "--zone",
        nargs=4,
        type=int,
        metavar=("X", "Y", "W", "H"),
        default=DEFAULT_ZONE,
        help="Restricted zone rectangle as x y w h",
    )
    parser.add_argument(
        "--target-labels",
        nargs="*",
        default=["drone"],
        help="Object labels to treat as intrusion targets",
    )
    parser.add_argument(
        "--save-dir",
        default="runs",
        help="Directory to save intrusion snapshots",
    )
    parser.add_argument(
        "--alert-sound",
        default="assets/alert.mp3",
        help="Path to alert audio file",
    )
    parser.add_argument(
        "--cooldown",
        type=float,
        default=2.0,
        help="Seconds between repeated alerts for the same track",
    )
    return parser.parse_args()


def resolve_source(source: str):
    return int(source) if source.isdigit() else source


def box_inside_zone(box: tuple[int, int, int, int], zone: tuple[int, int, int, int]) -> bool:
    x1, y1, x2, y2 = box
    zx, zy, zw, zh = zone
    return x1 >= zx and y1 >= zy and x2 <= zx + zw and y2 <= zy + zh


def draw_zone(frame, zone: tuple[int, int, int, int]) -> None:
    zx, zy, zw, zh = zone
    cv2.rectangle(frame, (zx, zy), (zx + zw, zy + zh), (255, 255, 0), 2)
    cv2.putText(
        frame,
        "Restricted Zone",
        (zx, max(zy - 10, 20)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 0),
        2,
    )


def main() -> int:
    args = parse_args()
    source = resolve_source(args.source)
    save_dir = Path(args.save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)

    try:
        model = YOLO(args.model)
    except Exception as exc:  # pragma: no cover
        print(f"[ERROR] Failed to load model '{args.model}': {exc}")
        return 1

    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print(f"[ERROR] Could not open source: {args.source}")
        return 1

    tracker = CentroidTracker(max_disappeared=20)
    alert_manager = AlertManager(sound_path=args.alert_sound, cooldown_seconds=args.cooldown)

    print("[INFO] Press 'q' to quit.")
    print("[INFO] Note: default YOLO models usually do not include a 'drone' class.")
    print("[INFO] For real drone-only detection, train or download custom drone weights.")

    frame_index = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            frame_index += 1
            results = model(frame, conf=args.conf, verbose=False)[0]

            detections: list[tuple[int, int, int, int]] = []
            labels_for_boxes: list[str] = []
            scores_for_boxes: list[float] = []

            if results.boxes is not None:
                for box in results.boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                    conf = float(box.conf[0])
                    cls = int(box.cls[0])
                    label = str(model.names.get(cls, cls)).lower()

                    if args.target_labels and label not in {x.lower() for x in args.target_labels}:
                        continue

                    detections.append((x1, y1, x2, y2))
                    labels_for_boxes.append(label)
                    scores_for_boxes.append(conf)

            tracks = tracker.update(detections)
            active_boxes = {track_id: box for track_id, box in tracks.items()}

            intrusion_now = False
            for track_id, box in active_boxes.items():
                x1, y1, x2, y2 = box
                inside = box_inside_zone(box, tuple(args.zone))
                color = (0, 0, 255) if inside else (0, 255, 0)
                intrusion_now = intrusion_now or inside

                # find matching score/label by exact box when available
                label = "target"
                conf = 0.0
                if box in detections:
                    idx = detections.index(box)
                    label = labels_for_boxes[idx]
                    conf = scores_for_boxes[idx]

                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                cv2.putText(
                    frame,
                    f"ID {track_id} | {label} {conf:.2f}",
                    (x1, max(y1 - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    color,
                    2,
                )

                if inside and alert_manager.should_alert(track_id):
                    alert_manager.trigger_alert()
                    filename = save_dir / f"intrusion_track{track_id}_frame{frame_index}_{int(time.time())}.jpg"
                    cv2.imwrite(str(filename), frame)
                    print(f"[ALERT] Intrusion detected. Snapshot saved to {filename}")

            draw_zone(frame, tuple(args.zone))
            status = "INTRUSION DETECTED" if intrusion_now else "System Monitoring"
            status_color = (0, 0, 255) if intrusion_now else (0, 255, 0)
            cv2.putText(frame, status, (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.9, status_color, 2)
            cv2.putText(frame, f"Targets: {len(active_boxes)}", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            cv2.imshow("Drone Detection and Tracking", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
