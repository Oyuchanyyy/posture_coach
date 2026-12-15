import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# 使用フォント
FONT_PATH = "C:/Windows/Fonts/BIZ-UDGothicB.ttc"

# ボタンの設定
BUTTONS = [

    # x1,y1,x2,y2
    ("calib", "正しい姿勢を登録", (20, 650, 300, 705)),
    ("debug", "詳細", (320, 650, 440, 705)),
    ("quit", "終了", (460, 650, 580, 705)),
]

# ボタンの描画
def draw_buttons(frame, txts):

    size = 30

    # 文字はtxtsに追加
    for name, label, (x1, y1, x2, y2) in BUTTONS:

        cv2.rectangle(frame, (x1, y1), (x2, y2), (60, 60, 60), -1)

        # 文字をボタン中央に調整
        w = x2 - x1
        h = y2 - y1
        tw = get_font(size).getlength(label)

        x = int(x1 + (w - tw) / 2)
        y = int(y1 + (h - size) / 2)

        txts.append((label, (x, y), size, (255, 255, 255)))

# クリックした範囲がどこかを判定し、ボタンのnameを返す
def hit_buttons(x, y):

    for name, label, (x1, y1, x2, y2) in BUTTONS:

        # クリックした箇所が範囲内であるか
        if x1 <= x <= x2 and y1 <= y <= y2:

            return name

    # ボタンが押されていなければNone
    return None

# フォントの読み込みで重くならないよう、一度覚えておく
_fonts = {}

# 指定したフォントを返す
def get_font(size):

    # 読み込んだことのない大きさであれば記憶
    if size not in _fonts:

        _fonts[size] = ImageFont.truetype(FONT_PATH, size)

    return _fonts[size]

# 文字、座標、大きさ、RGBをまとめて描いて返す
def draw_txts(frame, txts):

    img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(img)

    for txt, pos, size, color in txts:

        draw.text(pos, txt, font=get_font(size), fill=color)

    return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

# 文字が画面に収まる大きさを見つける
def fit_size(text, max_width, size):

    # 大きさを-2ずつ下げていく
    while get_font(size).getlength(text) > max_width and size > 12:

        size -= 2

    return size

# 文字の帯
def draw_panel(frame, x1, y1, x2, y2, alpha=0.6, color=(0, 0, 0)):

    overlay = frame.copy()

    # overlayとframeを混ぜる。alphaは混ぜる比率
    cv2.rectangle(overlay, (x1, y1), (x2, y2), color, -1)
    
    return cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)

# 警告の描写
def draw_banner(frame, txts, text, y, color):

    x1, x2 = 340, 940
    h = 70
    size = 40

    # 文字をバナー中央に調整
    tw = get_font(size).getlength(text)
    tx = int(x1 + (x2 - x1 - tw) / 2)
    ty = int(y + (h - size) / 2)

    txts.append((text, (tx, ty), size, (255, 255, 255)))

    return draw_panel(frame, x1, y, x2, y + h, 0.85, color)