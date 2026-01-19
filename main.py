
import cv2
import time
from collections import deque

from detector import detect_objects
from risk_engine import RiskEngine
from alert import send_snapshot, send_video

VIDEO_PATH = "video.mp4"     # video or CCTV stream
OUTPUT_PATH = "output_with_bbox.mp4"

BUFFER_SECONDS = 3                   # seconds of video before crash

cap = cv2.VideoCapture(VIDEO_PATH)

FPS = int(cap.get(cv2.CAP_PROP_FPS)) or 25
WIDTH = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
HEIGHT = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

fourcc = cv2.VideoWriter_fourcc(*"mp4v")
out = cv2.VideoWriter(OUTPUT_PATH, fourcc, FPS, (WIDTH, HEIGHT))

frame_buffer = deque(maxlen=FPS * BUFFER_SECONDS)

risk_engine = RiskEngine()

alert_sent = False

print(f"[INFO] FPS={FPS}, Buffer={BUFFER_SECONDS}s")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_buffer.append(frame.copy())

    vehicles = detect_objects(frame)
    crash, reason = risk_engine.calculate_risk(frame, vehicles)

    if crash and not alert_sent:
        print(" ALERT TRIGGERED")
        alert_sent = True

        send_snapshot(frame, reason or "Crash detected")

        if len(frame_buffer) >= FPS:
            clip_name = f"crash_clip_{int(time.time())}.mp4"
            clip_writer = cv2.VideoWriter(
                clip_name, fourcc, FPS, (WIDTH, HEIGHT)
            )
            for f in frame_buffer:
                clip_writer.write(f)
            clip_writer.release()

            send_video(clip_name, reason or "Crash detected")

    if not crash and alert_sent and risk_engine.event_frames == 0:
        print("[INFO] System reset. Monitoring resumed.")
        alert_sent = False
        frame_buffer.clear()

    for v in vehicles:
        x1, y1, x2, y2 = v["bbox"]
        color = (0, 0, 255) if crash else (0, 255, 0)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

    status = "CRASH DETECTED" if crash else "Monitoring..."
    cv2.putText(
        frame,
        status,
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 0, 255) if crash else (0, 255, 0),
        2
    )

    out.write(frame)

cap.release()
out.release()
