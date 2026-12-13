# -*- coding: utf-8 -*-
"""弟子规 APK 图标：纸底 #F7F4EE、朱双圈 (163,72,54)、墨本字「姓」，按 5 档绘。

用法：python3 scripts/mkicon.py <输出 res 目录>
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

PAPER = (247, 244, 238, 255)
RED = (163, 72, 54, 255)
INK = (34, 35, 31, 255)
SIZES = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
FONT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "assets", "LXGWWenKai-Regular.ttf")


def draw(size, foreground=False, glyph="姓"):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0) if foreground else PAPER)
    d = ImageDraw.Draw(im)
    k = size / 192.0                      # 以 192 为基准
    inner = size * (0.66 if foreground else 0.80)   # 自适应前景只占安全区
    box = (size - inner) / 2
    if not foreground:
        d.rounded_rectangle([0, 0, size - 1, size - 1], radius=size * 0.18, fill=PAPER)
    # 朱双圈
    d.ellipse([box, box, box + inner, box + inner], outline=RED,
              width=max(1, int(5 * k)) if not foreground else max(1, int(4 * k)))
    pad = inner * 0.075
    d.ellipse([box + pad, box + pad, box + inner - pad, box + inner - pad],
              outline=RED, width=max(1, int(2.4 * k)))
    # 墨本字
    fs = int(inner * 0.62)
    try:
        f = ImageFont.truetype(FONT, fs)
    except Exception:
        f = ImageFont.load_default()
    bb = d.textbbox((0, 0), glyph, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((size - tw) / 2 - bb[0], (size - th) / 2 - bb[1] - inner * 0.012),
           glyph, font=f, fill=INK)
    return im


def main(out):
    for dpi, s in SIZES.items():
        p = os.path.join(out, f"mipmap-{dpi}")
        os.makedirs(p, exist_ok=True)
        draw(s).save(os.path.join(p, "ic_launcher.png"))
        draw(s, foreground=True).save(os.path.join(p, "ic_launcher_foreground.png"))
    anyd = os.path.join(out, "mipmap-anydpi-v26")
    os.makedirs(anyd, exist_ok=True)
    open(os.path.join(anyd, "ic_launcher.xml"), "w").write(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <background android:drawable="@color/ic_launcher_background"/>\n'
        '    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n'
        '    <monochrome android:drawable="@mipmap/ic_launcher_foreground"/>\n'
        '</adaptive-icon>\n')
    v = os.path.join(out, "values")
    os.makedirs(v, exist_ok=True)
    open(os.path.join(v, "colors.xml"), "w").write(
        '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
        '    <color name="ic_launcher_background">#F7F4EE</color>\n</resources>\n')
    print("ok icons ->", out)


if __name__ == "__main__":
    main(sys.argv[1])
