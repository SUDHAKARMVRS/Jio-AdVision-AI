import cv2
import os
import pandas as pd
from ultralytics import YOLO

# -------------------------
# LOAD MODEL
# -------------------------
model = YOLO(r"E:\Jio_Advision\runs\detect\advision2\weights\best.pt")

# -------------------------
# VIDEO PATH
# -------------------------
video_path = r"E:\Jio_Advision\U_Video\RCB vs GT IPL 2023 highlights.mp4"
cap = cv2.VideoCapture(video_path)

# -------------------------
# VIDEO PROPERTIES
# -------------------------
fps = cap.get(cv2.CAP_PROP_FPS)
frame_width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
frame_height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)

# -------------------------
# CLASS NAMES
# -------------------------
class_names = model.names

# -------------------------
# OUTPUT FOLDER
# -------------------------
output_folder = "detections_frames"
os.makedirs(output_folder, exist_ok=True)

# -------------------------
# DATA STORAGE
# -------------------------
data = []
frame_count = 0

# -------------------------
# PLACEMENT FUNCTION
# -------------------------

def classify_placement(x_center, y_center, box_area, width, height):
    """
    Classify ad placement using spatial + geometric features.
    All inputs must be normalized (0–1).
    """

    aspect_ratio = width / (height + 1e-6)

    # Top region
    if y_center < 0.25:
        return "scoreboard"

    # Middle region
    elif 0.25 <= y_center <= 0.7:
        if box_area < 0.035:
            return "player_jersey"
        elif aspect_ratio > 1.8:
            return "ground_banner"
        else:
            return "ground_field"

    # Bottom region
    elif y_center > 0.7:
        if x_center < 0.15 or x_center > 0.85:
            return "boundary_side_wall"
        return "boundary_wall"

    return "other"

# -------------------------
# PROCESS VIDEO
# -------------------------
while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_count += 1

    # Process every 5th frame (speed optimization)
    if frame_count % 5 != 0:
        continue

    current_time = frame_count / fps

    # YOLO inference
    results = model(frame, verbose=False)

    for r in results:
        if r.boxes is None:
            continue

        boxes_xyxy = r.boxes.xyxy.cpu().numpy()
        scores = r.boxes.conf.cpu().numpy()
        classes = r.boxes.cls.cpu().numpy()

        for box, score, cls in zip(boxes_xyxy, scores, classes):

            x1, y1, x2, y2 = box

            # -------------------------
            # NORMALIZATION
            # -------------------------
            x_center = (x1 + x2) / 2
            y_center = (y1 + y2) / 2

            x_center_norm = x_center / frame_width
            y_center_norm = y_center / frame_height

            w = (x2 - x1) / frame_width
            h = (y2 - y1) / frame_height

            box_area = w * h

            # -------------------------
            # CLASSIFY PLACEMENT (FIXED)
            # -------------------------
            placement = classify_placement(
                x_center_norm,
                y_center_norm,
                box_area,
                w,
                h
            )

            # -------------------------
            # DRAW BOUNDING BOX
            # -------------------------
            label = f"{class_names[int(cls)]} ({placement})"

            cv2.rectangle(
                frame,
                (int(x1), int(y1)),
                (int(x2), int(y2)),
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                label,
                (int(x1), int(y1) - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2
            )

            # -------------------------
            # SAVE DATA
            # -------------------------
            data.append({
                "brand": class_names[int(cls)],
                "time": round(current_time, 2),
                "confidence": float(score),
                "x_center": float(x_center_norm),
                "y_center": float(y_center_norm),
                "width": float(w),
                "height": float(h),
                "box_area": float(box_area),
                "placement": placement
            })

    # -------------------------
    # SAVE FRAME
    # -------------------------
    frame_name = os.path.join(output_folder, f"frame_{frame_count}.jpg")
    cv2.imwrite(frame_name, frame)

# -------------------------
# CLEANUP
# -------------------------
cap.release()

# -------------------------
# SAVE CSV
# -------------------------
df = pd.DataFrame(data)
df.to_csv("detections_with_placement.csv", index=False)

print("✅ Done! Data + Frames saved")
print(df.head())