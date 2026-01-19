
from ultralytics import YOLO

model = YOLO("yolov8n.pt")

VEHICLE_CLASSES = {
    "car", "truck", "bus", "motorcycle",
    "bicycle", "van"
}

def detect_objects(frame):
    results = model(frame, conf=0.3, iou=0.6, verbose=False)
    detections = []

    for r in results:
        if r.boxes is None:
            continue

        for box in r.boxes:
            cls_id = int(box.cls[0])
            label = model.names[cls_id]

            if label in VEHICLE_CLASSES:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                detections.append({
                    "label": label,
                    "bbox": (x1, y1, x2, y2)
                })

    return detections
