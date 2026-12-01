import time
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import cv2

cap = cv2.VideoCapture(0)

# 0=鼻、7=左耳、8=右耳、11=左肩、12=右肩
body_num = [0, 7, 8, 11, 12]

# カメラが開かなかったエラー
if not cap.isOpened():
    print("can not open camera")
    exit()

# MediaPipeの初期設定
base_options = python.BaseOptions(model_asset_path="models/pose_landmarker_lite.task")
options = vision.PoseLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.VIDEO,
)
landmarker = vision.PoseLandmarker.create_from_options(options)

# ここからMediaPipeのメイン処理
while True:

    # ret=True or False、frame=480*640の表
    ret, frame = cap.read()

    # カメラが動画をキャッチできるか
    if not ret:

        print("can not catch movie")
        break
        
    # カメラ反転
    frame = cv2.flip(frame, 1)

    #骨格を推定
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    timestamp_ms = int(time.monotonic() * 1000)
    result = landmarker.detect_for_video(mp_image, timestamp_ms)

    # 体の点をそれぞれに取り出す
    for i in body_num:

        # ランドマークを取得
        if result.pose_landmarks:

            # result.pose_landmarks[0]は人数指定、landmarks[i]で部位指定
            landmarks = result.pose_landmarks[0]
            body = landmarks[i]
            h, w, _ = frame.shape

            # 割合をピクセルに直す
            x = int(body.x * w)
            y = int(body.y * h)

            # 点を描く
            cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)  

    # 表示
    cv2.imshow("Posture Coach", frame)

    # qを押したら終了
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# カメラを閉じる
cap.release()
cv2.destroyAllWindows()
