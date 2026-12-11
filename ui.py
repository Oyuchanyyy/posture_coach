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

    # 文字はtxtsに追加
    for name, label, (x1, y1, x2, y2) in BUTTONS:

        cv2.rectangle(frame, (x1, y1), (x2, y2), (60, 60, 60), -1)
        txts.append((label, (x1 + 20, y1 + 12), 30, (255, 255, 255)))

# クリックした範囲がどこかを判定し、ボタンのlabelを返す
def hit_buttons(x, y):

    for name, label, (x1, y1, x2, y2) in BUTTONS:

        # クリックした箇所が範囲内であるか
        if x1 <= x <= x2 and y1 <= y <= y2:

            return name

    # ボタンが押されていなければNone
    return None

# フォントの読み込みで重くならないよう、一度覚えておく
_fonts = {}

# 指定したフォントサイズを返す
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