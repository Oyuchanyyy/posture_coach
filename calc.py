import math

NECK_WEIGHT = 2.5
TILT_WEIGHT = 2.5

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
    angle_point = angle * TILT_WEIGHT

    return angle_point

def ratio_score(ratio):

    # %に直す
    ratio *= 100

    # 0 < ratio < 100
    ratio = int(max(0, ratio))
    ratio = int(min(100, ratio))

    # 縮んだ割合1%ごとに-5点
    ratio_point = ratio * NECK_WEIGHT

    return ratio_point