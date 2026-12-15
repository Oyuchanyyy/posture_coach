import time
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import cv2
import csv
from calc import tilt, distance, angle_score, ratio_score
from datetime import datetime
import os
from advisor import ave_onset, BAD_SCORE
from ui import draw_txts, draw_buttons, hit_buttons, fit_size, draw_panel, draw_banner

# マウスのクリック操作
def on_mouse(event, x, y, flags, param):

    global click

    # 左クリックされたらそこの座標をclickに保存
    if event == cv2.EVENT_LBUTTONDOWN:

        click = hit_buttons(x, y)

DEFAULT = 25 * 60       # 記録なしの場合の休憩までのデフォルトの時間
BEFORE_BREAK = 2 * 60   # 崩れ始めを何秒前に促進するかの時間
MIN_BREAK = 5 * 60      # 休憩促進までの時間
MIN_LOG_SEC = 3 * 60    # 記録を残す最低時間
AWAY_SEC = 60           # カメラから離れている時間

onset = ave_onset("logs")

# 崩れ始める時間が無ければ25分、あれば2分前
if onset is None:

    break_sec = DEFAULT

else:

    # 最低5分までは警告を出さないようにする
    break_sec = max(MIN_BREAK, onset - BEFORE_BREAK)

# logsフォルダを作成
os.makedirs("logs", exist_ok=True)

# 現在時刻をファイル名に
stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = f"logs/posture_{stamp}.csv"

# 姿勢判定のベース用ファイル
f = open(filename, "w", newline="")
writer = csv.writer(f)
writer.writerow(["sec", "score"])
f.flush()

# 表示Windowの設定
cv2.namedWindow("Posture Coach", cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
cv2.resizeWindow("Posture Coach", 1280, 720)
cv2.setWindowProperty("Posture Coach", cv2.WND_PROP_TOPMOST, 1)
cv2.setMouseCallback("Posture Coach", on_mouse)

# カメラの解像度設定とカメラが開くまでの時間
t = time.perf_counter()
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
print("カメラ準備:", round(time.perf_counter() - t, 2), "秒")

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

# 姿勢
tilt_angle = 0.0
neck_ratio = 0.0
diff_angle = 0.0
diff_ratio = 0.0
total_score = 100

# キャリブレーション
calibrating = False
calib_start = None
calib_angle = []
calib_ratio = []
ave_angle = None
ave_ratio = None

# 時刻
bad_start = None
good_start = None
break_start = None
last_view = None
log_start = None
last_log = None

# csv
elapsed = 0

# 画面
show_debug = False

# 操作
click = None

print("cキーでキャリブレーション")

try:

    # ここからMediaPipeのメイン処理
    while True:

        # ret=True or False、frame=720*1280の表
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

        # 座標が読み込まれていれば現在の時刻
        if result.pose_landmarks:

            last_view = time.monotonic()

        # 1分以上座標を読み込めなければ初期化
        elif last_view is not None and time.monotonic() - last_view >= AWAY_SEC:

            break_start = None

        key = cv2.waitKey(1) & 0xFF

        action = click

        # すぐ空に戻さないと連続で押してしまう
        click = None

        # qを押すか、quitボタンで終了    
        if key == ord("q") or action == "quit":
        
            break

        # cを押してかつcalibrating = Falseならキャリブレーション開始
        if (key == ord("c") or action == "calib") and not calibrating:

            # 初期化
            calib_start = time.monotonic()
            calib_angle = []
            calib_ratio = []
            calibrating = True
            
            print("キャリブレーション中・・・")

        # dを押したらデータ表示
        if key == ord("d") or action == "debug":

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

                if ave_ratio == 0:

                    ave_angle = None
                    ave_ratio = None

                print("キャリブレーション完了")
                calibrating = False
            
        # 角度と比率の平均と休憩時間の値が入ってなければ入らない
        if ave_angle is not None and ave_ratio is not None and result.pose_landmarks:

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

            if break_start is None:
            
                break_start = now

            if last_log is None or now - last_log >= 1.0:

                elapsed = int(now - log_start)
                writer.writerow([elapsed, total_score])
                f.flush()
                last_log = now
            
        # スコア70未満が5秒続いたら警告、1秒以内の途切れはスルー
        if result.pose_landmarks and total_score < BAD_SCORE:

            good_start = None

            if bad_start is None:

                bad_start = time.monotonic()

        else:

            if good_start is None:

                good_start = time.monotonic()

            if time.monotonic() - good_start >= 1.0:

                bad_start = None

        txts = []

        # 姿勢が崩れている場合の警告
        if bad_start is not None and time.monotonic() - bad_start >= 5.0:

            frame = draw_banner(frame, txts, "姿勢が崩れています", 20, (60, 60, 220))

        # キャリブレーションの案内
        if calibrating:

            status = "キャリブレーション中・・・"
            
            # 黄色
            status_color = (255, 255, 0)

        elif ave_angle is None:
        
            status = "「正しい姿勢を登録」ボタンを押してから、3秒間正しい姿勢を維持してください"

            # 白
            status_color = (255, 255, 255)

        else:

            # データの表示
            status = f"Score: {total_score}"

            if total_score >= BAD_SCORE:

                # 緑
                status_color = (80, 220, 120)

            else:

                # 赤
                status_color = (255, 70, 70)

        # 計測開始から計算済みの崩れ始める時間までに警告を表示
        if break_start is not None and time.monotonic() - break_start >= break_sec:

            frame = draw_banner(frame, txts, "休憩しましょう", 100, (0, 120, 240))

        # 開発者用データ表示
        if show_debug:

            frame = draw_panel(frame, 0, 0, 270, 240)    
            txts.append((f"tilt: {tilt_angle:.2f}", (10, 30), 28, (0, 255, 0)))
            txts.append((f"ratio: {neck_ratio:.2f}", (10, 70), 28, (0, 255, 0)))
            txts.append((f"diff_angle: {diff_angle:.2f}", (10, 110), 28, (0, 255, 0)))
            txts.append((f"diff_ratio: {diff_ratio:.2f}", (10, 150), 28, (0, 255, 0)))
            txts.append((f"total_score: {total_score}", (10, 190), 28, (0, 255, 0)))

        size = fit_size(status, 1240, 40)

        # 画面状態の表示
        txts.append((status, (20, 590), size, status_color))

        # 文字に帯の追加
        frame = draw_panel(frame, 0, 570, 1280, 720)

        # ボタンの表示
        draw_buttons(frame, txts)
        frame = draw_txts(frame, txts)
        
        # 点の表示
        cv2.imshow("Posture Coach", frame)

finally:

    # 終了処理
    f.close()
    landmarker.close()
    cap.release()
    cv2.destroyAllWindows()

    # データの記録が3分未満の場合、csvファイルを削除
    if elapsed < MIN_LOG_SEC:

        os.remove(filename)
        print("記録が短いため、保存しませんでした")