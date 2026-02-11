import cv2
import numpy as np
import mediapipe as mp
import time
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import json
import os

cap = cv2.VideoCapture("dance/OriginalPose3.mp4")
pTime = 0
model_path = 'C:\\Users\\Admin\\Music\\project\\dependencies\\pose_landmarker_full.task'
BaseOptions = mp.tasks.BaseOptions
PoseLandmarker = mp.tasks.vision.PoseLandmarker
PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode
options = PoseLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=model_path),
    running_mode=VisionRunningMode.VIDEO)
ref_vectors = []
def normalize(landmarks):
    hip_center_x = (landmarks[23].x + landmarks[24].x) / 2
    hip_center_y = (landmarks[23].y + landmarks[24].y) / 2
    scale = abs(landmarks[11].x - landmarks[12].x)
    return [((lm.x - hip_center_x) / scale, (lm.y - hip_center_y) / scale) for lm in landmarks]

CONNECTIONS = [
    (11, 12),            # shoulders
    (11, 13), (13, 15),  # left arm
    (12, 14), (14, 16),  # right arm
    (11, 23), (12, 24),  # torso
    (23, 24),            # hips
    (23, 25), (25, 27),  # left leg
    (24, 26), (26, 28),  # right leg
]

try:
    with PoseLandmarker.create_from_options(options) as landmarker:
        while True:
            success, img = cap.read()
            if not success:
                break
            imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=imgRGB)
            frame_timestamp_ms = int(cap.get(cv2.CAP_PROP_POS_MSEC))

            cTime = time.time()
            fps = 1 / (cTime - pTime)
            pTime = cTime
            cv2.putText(img, str(int(fps)), (10, 70), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)

            pose_landmarker_result = landmarker.detect_for_video(mp_image, frame_timestamp_ms)
            print(pose_landmarker_result)

            if pose_landmarker_result.pose_landmarks:
                landmarks = pose_landmarker_result.pose_landmarks[0]
                h, w, _ = img.shape

                ref_vectors.append(normalize(landmarks))

                for lm in landmarks:
                    x = int(lm.x * w)
                    y = int(lm.y * h)
                    cv2.circle(img, (x, y), 5, (0, 255, 0), -1)

                for a, b in CONNECTIONS:
                    ax = int(landmarks[a].x * w)
                    ay = int(landmarks[a].y * h)
                    bx = int(landmarks[b].x * w)
                    by = int(landmarks[b].y * h)
                    cv2.line(img, (ax, ay), (bx, by), (255, 0, 0), 2)

            cv2.imshow("Video", img)
            cv2.waitKey(10)

    # Ensure vectors directory exists and save as webcam.json
    os.makedirs("vectors", exist_ok=True)
    with open("vectors/webcam.json", "w") as f:
        json.dump(ref_vectors, f)
        print(f"Saved {len(ref_vectors)} frames to vectors/webcam.json")
except EOFError:
    pass

