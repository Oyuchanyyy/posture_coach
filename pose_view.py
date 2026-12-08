import time
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import cv2
import math
import csv

# 肩の傾き
def tilt(landmarks, w, h):

    left = landmarks[11]
    right = landmarks[12]

    # 割合をピクセルに直す
    lx = left.x * w
    ly = left.y * h
    rx = right.x * w
    ry = right.y * h

    # 横と縦の差
    dx = abs(lx - rx)
    dy = abs(ly - ry)

    # 角度の計算
    angle = math.degrees(math.atan2(dy, dx))

    return angle

def distance(landmarks, w, h):

    left_ear = landmarks[7]
    right_ear = landmarks[8]
    left_sh = landmarks[11]
    right_sh = landmarks[12]

    # ピクセルの耳と肩の真ん中の点
    center_ear = (left_ear.y + right_ear.y) / 2 * h
    center_sh = (left_sh.y + right_sh.y) / 2 * h

    # 縦の距離
    ver_dis = center_sh - center_ear

    # 肩幅
    sh_width = abs(left_sh.x - right_sh.x) * w

    try:

        # 顔と肩の比率
        ratio = ver_dis / sh_width

    except ZeroDivisionError:

        ratio = 0.0

    return ratio

def angle_score(angle):

    # お手本との角度の差
    angle_point = angle * 5

    return angle_point

def ratio_score(ratio):

    # %に直す
    ratio *= 100

    # 0 < ratio < 100
    ratio = int(max(0, ratio))
    ratio = int(min(100, ratio))

    # 縮んだ割合1%ごとに-5点
    ratio_point = ratio * 5

    return ratio_point    
    
cap = cv2.VideoCapture(0)

f = open("posture_log.csv", "w", newline="")
writer = csv.writer(f)
writer.writerow(["sec", "score"])

# 0=鼻、7=左耳、8=右耳、11=左肩、12=右肩
body_num = [0, 7, 8, 11, 12]

# カメラが開かなかったらエラー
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

calib_start = None
tilt_angle = 0.0
neck_ratio = 0.0
ave_angle = None
ave_ratio = None
diff_angle = 0.0
diff_ratio = 0.0
calib_angle = []
calib_ratio = []
calibrating = False
total_score = 100
bad_start = None
show_debug = False

log_start = None
last_log = None

print("cキーでキャリブレーション")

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

    if result.pose_landmarks:
    
        # 体の点をそれぞれに取り出す
        for i in body_num:

            # result.pose_landmarks[0]は人数指定、landmarks[i]で部位指定
            landmarks = result.pose_landmarks[0]
            body = landmarks[i]
            h, w, _ = frame.shape

            # 割合をピクセルに直す
            x = int(body.x * w)
            y = int(body.y * h)

            # 点を描く
            cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)

        # 傾きの角度と首の比率
        tilt_angle = tilt(landmarks, w, h)
        neck_ratio = distance(landmarks, w, h)

    # qを押したら終了
    key = cv2.waitKey(1) & 0xFF
    
    if key == ord("q"):
    
        break

    # cを押してかつcalibrating = Falseならキャリブレーション開始
    if key == ord("c") and not calibrating:

        # 初期化
        calib_start = time.monotonic()
        calib_angle = []
        calib_ratio = []
        calibrating = True
        
        print("キャリブレーション中・・・")

    # dを押したらデータ表示
    if key == ord("d"):

        show_debug = not show_debug
    
    # キャリブレーションの保存
    if calibrating: 
    
        calib_angle.append(tilt_angle)
        calib_ratio.append(neck_ratio)

        # 3秒経ったらキャリブレーション終了
        if time.monotonic() - calib_start >= 3.0:
            
            # 首の角度と比率の平均
            ave_angle = sum(calib_angle) / len(calib_angle)
            ave_ratio = sum(calib_ratio) / len(calib_ratio)

            print("キャリブレーション完了")
            calibrating = False
        
    # 角度と比率の平均の値が入ってなければ入らない
    if ave_angle is not None and ave_ratio is not None:

        # キャリブレーションとリアルタイムの姿勢の差
        diff_angle = abs(ave_angle - tilt_angle)
        diff_ratio = ave_ratio - neck_ratio

        # 首の縮んだ割合
        per_ratio = (ave_ratio - neck_ratio) / ave_ratio

        # 姿勢のスコア（減点方式）
        total_score = 100 - ratio_score(per_ratio) - angle_score(diff_angle)

        # 0 < total_score < 100
        total_score = int(max(0, total_score))
        total_score = int(min(100, total_score))

        now = time.monotonic()

        # 値を.csvに保存
        if log_start is None:

            log_start = now

        if last_log is None or now - last_log >= 1.0:

            elapsed = int(now - log_start)
            writer.writerow([elapsed, total_score])
            last_log = now
        
    # スコア70未満が5秒続いたら警告
    if total_score < 70:

        if bad_start is None:

            bad_start = time.monotonic()

    else:

        bad_start = None

    if bad_start is not None and time.monotonic() - bad_start >= 5.0:

        cv2.putText(frame, "Fix your posture!", (10, 200), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 3)

    # キャリブレーションの案内
    if calibrating:

        status = "Calibrating..."     

    elif ave_angle is None:
    
        status = "Press C to calibrate"

    else:

        # 開発者用データの表示
        status = f"Score: {total_score}"

    # 開発者用データ表示
    if show_debug:
            
        cv2.putText(frame, f"tilt: {tilt_angle:.2f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(frame, f"ratio: {neck_ratio:.2f}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(frame, f"diff_angle: {diff_angle:.2f}", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(frame, f"diff_ratio: {diff_ratio:.2f}", (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(frame, f"total_score: {total_score}", (10, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    # 画面状態の表示
    cv2.putText(frame, status, (10, 250), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
    
    # 点の表示
    cv2.imshow("Posture Coach", frame)

f.close()

# カメラを閉じる
cap.release()
cv2.destroyAllWindows()