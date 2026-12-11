# -*- coding: utf-8 -*-
"""《百家姓》主图：六姓木牌挂架。Pillow 分层作画，真 PNG，不依赖生图模型。

一课一张：纸墙 → 挂架 → 六枚木牌（姓字＋小字郡望）→ 案上器物（砚／印／灯，按课轮换）。
"""
import os, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1200, 900
PAPER = (243, 234, 215)
INK = (38, 33, 28)
RED = (155, 45, 32)
WOOD = (196, 160, 118)
WOOD2 = (172, 136, 96)
FONT = os.path.join(ROOT, "assets", "LXGWWenKai-Regular.ttf")
import sys as _s
_s.path.insert(0, os.path.join(ROOT, "scripts"))
from bjx_pinyin import PY_MAP as PY


def grain(img, seed):
    rnd = random.Random(seed)
    px = img.load()
    for _ in range(9000):
        x, y = rnd.randrange(W), rnd.randrange(H)
        r, g, b = px[x, y][:3]
        d = rnd.randint(-7, 6)
        px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)))
    return img


def card(draw, box, radius=8, fill=(255, 253, 247), outline=(224, 214, 196), width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def build(d, out):
    no = d["no"]
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img)

    # 纸墙：上下淡色分层 + 一条水平接缝
    dr.rectangle([0, 0, W, 648], fill=(245, 237, 220))
    dr.rectangle([0, 606, W, 668], fill=(233, 222, 200))
    dr.line([0, 668, W, 668], fill=(206, 190, 164), width=2)
    # 案面
    dr.rectangle([0, 668, W, H], fill=(208, 181, 143))
    for y in range(676, H, 26):
        dr.line([0, y, W, y], fill=(196, 168, 130), width=1)

    # 壁上谱系：淡朱线连几枚节点，示意「姓从上往下传」
    rnd0 = random.Random(no)
    nodes = [(240 + i * 150, 64 + (i % 3) * 18) for i in range(6)]
    for i in range(len(nodes) - 1):
        dr.line([nodes[i][0], nodes[i][1], nodes[i + 1][0], nodes[i + 1][1]],
                fill=(223, 206, 184), width=2)
    for x, y in nodes:
        dr.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(216, 194, 168))

    # 挂架
    top = 112
    dr.line([120, top, W - 120, top], fill=(120, 92, 66), width=16)
    dr.line([120, top, W - 120, top], fill=(150, 118, 88), width=6)
    dr.line([120, top - 26, 120, top + 34], fill=(120, 92, 66), width=10)
    dr.line([W - 120, top - 26, W - 120, top + 34], fill=(120, 92, 66), width=10)
    # 架下影
    dr.line([120, top + 22, W - 120, top + 22], fill=(214, 198, 172), width=3)

    # 六枚木牌
    n = 6
    slot = (W - 260) / n
    pw, ph = int(slot * 0.74), 396
    py = 132
    for i, (s, yuan, jun, ren, say) in enumerate(d["surnames"]):
        x = 130 + i * slot + (slot - pw) / 2
        # 挂绳
        dr.line([x + pw / 2, top + 6, x + pw / 2, py - 6], fill=(97, 74, 56), width=3)
        dr.ellipse([x + pw / 2 - 5, top + 2, x + pw / 2 + 5, top + 12], outline=(97, 74, 56))
        # 牌身
        card(dr, [x, py, x + pw, py + ph], radius=10, fill=WOOD, outline=WOOD2, width=3)
        card(dr, [x + 7, py + 7, x + pw - 7, py + ph - 7], radius=8, fill=(226, 198, 160),
             outline=(184, 148, 108), width=1)
        # 姓字
        f = ImageFont.truetype(FONT, 108)
        tw = dr.textlength(s, font=f)
        dr.text((x + (pw - tw) / 2, py + 60), s, font=f, fill=INK)
        # 拼音
        fp = ImageFont.truetype(FONT, 26)
        twp = dr.textlength(PY[s], font=fp)
        dr.text((x + (pw - twp) / 2, py + 190), PY[s], font=fp, fill=(96, 78, 60))
        # 郡望
        fj = ImageFont.truetype(FONT, 22)
        t = f"望出{jun}"
        twj = dr.textlength(t, font=fj)
        dr.text((x + (pw - twj) / 2, py + 236), t, font=fj, fill=(112, 92, 70))
        # 木纹
        for gx in range(int(x + 12), int(x + pw - 10), 16):
            dr.line([gx, py + 10, gx, py + ph - 10], fill=(210, 176, 134), width=1)
        # 牌底朱点
        dr.ellipse([x + pw / 2 - 7, py + ph - 44, x + pw / 2 + 7, py + ph - 30], fill=RED)

    # 案上器物（按课轮换）：砚台／印章／油灯
    kind = no % 3
    ay = 706
    if kind == 1:
        # 砚台
        card(dr, [150, ay + 40, 430, ay + 132], radius=14, fill=(78, 74, 70), outline=(48, 45, 42), width=3)
        dr.ellipse([196, ay + 58, 384, ay + 116], fill=(38, 36, 34), outline=(110, 106, 100))
        dr.arc([210, ay + 64, 370, ay + 110], 30, 150, fill=(90, 86, 80), width=3)
        f = ImageFont.truetype(FONT, 22)
        dr.text((460, ay + 96), "砚　一方墨，六姓都从纸上过", font=f, fill=(88, 74, 58))
    elif kind == 2:
        # 印章与印泥
        card(dr, [170, ay + 30, 300, ay + 122], radius=6, fill=(168, 58, 44), outline=(120, 36, 28), width=3)
        dr.text((196, ay + 58), "姓", font=ImageFont.truetype(FONT, 44), fill=(246, 226, 206))
        card(dr, [330, ay + 64, 470, ay + 120], radius=10, fill=(196, 120, 96), outline=(150, 82, 62), width=2)
        dr.text((500, ay + 92), "印　一姓一印，落在谱上", font=ImageFont.truetype(FONT, 22), fill=(88, 74, 58))
    else:
        # 油灯与谱册
        card(dr, [150, ay + 34, 424, ay + 140], radius=6, fill=(252, 248, 238), outline=(214, 200, 178), width=2)
        for k in range(4):
            dr.line([176, ay + 62 + k * 20, 400, ay + 62 + k * 20], fill=(206, 192, 170), width=1)
        dr.line([288, ay + 34, 288, ay + 140], fill=(206, 192, 170), width=2)
        f = ImageFont.truetype(FONT, 22)
        dr.text((452, ay + 92), "谱　一页一页，往上追就是祖先", font=f, fill=(88, 74, 58))

    # 右下角落款
    f = ImageFont.truetype(FONT, 24)
    dr.text((W - 330, H - 66), f"第{no:03d}课 · {d['title']}", font=f, fill=(110, 92, 74))

    img = grain(img, no * 977)
    img = img.filter(ImageFilter.SMOOTH)
    img.save(out, "PNG", optimize=True)


def main():
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import importlib.util, glob
    out_dir = os.path.join(ROOT, "docs", "img")
    os.makedirs(out_dir, exist_ok=True)
    lessons = []
    for f in sorted(glob.glob(os.path.join(ROOT, "scripts", "data_bjx_*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        lessons += m.LESSONS
    for d in sorted(lessons, key=lambda x: x["no"]):
        out = os.path.join(out_dir, f'lesson{d["no"]:03d}.png')
        build(d, out)
        print("img", out)


if __name__ == "__main__":
    main()
