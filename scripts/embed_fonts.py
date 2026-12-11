# -*- coding: utf-8 -*-
"""把页面用到的楷体字与拼音字符各切一份子集，内嵌进 docs/fonts。
- 楷体：AR PL UKai CN（Arphic Public License，子集分发随附许可证）
- 拼音：SIL Andika（OFL），单层 a、声调符全
目的：手机、电脑、打印看到同一套字，不靠设备本地字体。
"""
import os, glob, re, base64
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
FDIR = os.path.join(DOCS, "fonts")

def used_hanzi():
    chars = set()
    for f in glob.glob(os.path.join(DOCS, "*.html")):
        txt = open(f, encoding="utf-8").read()
        txt = re.sub(r"<style[\s\S]*?</style>", "", txt)
        txt = re.sub(r"<[\s\S]*?>", "", txt)
        chars |= {c for c in txt if "\u4e00" <= c <= "\u9fff"}
    return chars

def make(src, chars, out, flavor="woff2", index=0):
    opts = subset.Options()
    opts.flavor = flavor
    opts.desubroutinize = True
    opts.layout_features = ["*"]
    opts.name_IDs = ["*"]
    import io
    from fontTools.ttLib import TTFont as _T
    f = _T(src, fontNumber=index)
    buf = io.BytesIO(); f.save(buf); buf.seek(0)
    font = subset.load_font(buf, opts)
    subsetter = subset.Subsetter(options=opts)
    subsetter.populate(text="".join(chars))
    subsetter.subset(font)
    subset.save_font(font, out, opts)

if __name__ == "__main__":
    os.makedirs(FDIR, exist_ok=True)
    han = used_hanzi() | set("朗诵控")
    make("/usr/share/fonts/truetype/arphic/ukai.ttc", han, os.path.join(FDIR, "kai.woff2"))
    py = set("abcdefghijklmnopqrstuvwxyzüāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ")
    make(os.path.join(ROOT, "assets", "Andika-Regular.ttf"), py,
         os.path.join(FDIR, "pinyin.woff2"))
    for f in ("kai.woff2", "pinyin.woff2"):
        p = os.path.join(FDIR, f)
        print(f, os.path.getsize(p) // 1024, "KB")
