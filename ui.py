import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# 使用フォント
FONT_PATH = "C:/Windows/Fonts/BIZ-UDGothicB.ttc"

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