# -*- coding: utf-8 -*-
"""《润泽说 道可道之百家姓》装配器。

数据：scripts/data_bjx_*.py，模块暴露 LESSONS。
产物：docs/lessonNNN.html、docs/index.html、docs/mulu.html。
体例：一课六姓，六姓一句；原文栏大字带拼音，儿童版／家长版对读，书法栏为页内矢量田字格。
"""
import base64, os, glob, importlib.util, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bjx_pinyin import PY_MAP as PY

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SPATH = os.path.join(ROOT, "scripts")
BOOK = "润泽说 道可道之百家姓 · 蒙学"
CN = "〇一二三四五六七八九"
TOTAL = 84  # 四卷八十四课，一课六姓，共五百零四姓


def cn_num(n, width=3):
    s = "".join(CN[int(c)] for c in str(n))
    return "〇" * (width - len(s)) + s


def load():
    out = []
    for f in sorted(glob.glob(os.path.join(SPATH, "data_bjx_*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        out.extend(m.LESSONS)
    out.sort(key=lambda d: d["no"])
    return out


VERSION = open(os.path.join(ROOT, "VERSION")).read().strip() or "1.2.0"

CSS = """
<style>
.booktitle{letter-spacing:.2em}
.surname-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:22px 0 10px}
.surname-grid .cell{border:1px solid #e0d6c4;background:#fffdf7;padding:16px 8px 12px;text-align:center;border-radius:3px}
.surname-grid .py{display:block;margin-bottom:4px;font-size:13px;color:#6b4b30;letter-spacing:.02em;font-family:"RunzePinyin","Andika",Georgia,serif}
.surname-grid.two .hz{font-size:40px;letter-spacing:.02em}
.surname-grid .hz{display:block;font-size:62px;line-height:1.1;font-family:"RunzeKai","Kaiti SC",KaiTi,serif;color:#26221d}
.surname-grid .ord{display:block;margin-top:6px;font-size:11px;color:#9a9082;letter-spacing:.08em}
.origin{list-style:none;padding:0;margin:10px 0 0}
.origin li{margin:0 0 14px;padding-left:14px;border-left:2px solid #e7ddcd}
.origin li b{font-family:"RunzeKai",serif;font-size:22px;color:#a6362c;margin-right:10px;letter-spacing:.04em}
.origin li i{font-style:normal;color:#6b6257;font-size:13px;margin-left:6px}
.origin li p{margin:4px 0 0;font-size:15px;line-height:1.95;color:#3b352d}
.origin li em{font-style:normal;display:block;margin-top:2px;font-size:13.5px;color:#7a6f61}
.shufa-svg{width:100%;height:auto;border:1px solid #e3ddd0;border-radius:4px;display:block;background:#f4ecda}
.hero{width:100%;height:auto;display:block;border:1px solid #e3ddd0;border-radius:4px;margin:16px 0 6px}
.audnote{font-size:12.5px;color:#8b8377}
.audio{margin:16px 0 6px;padding:12px 14px;border:1px solid #e3ddd0;background:#fffdf7;border-radius:4px}
.audio h3{margin:0 0 2px;font-size:17px;letter-spacing:.08em;color:#3b352d}
.audio p{margin:2px 0 8px;font-size:12.5px;color:#8b8377}
.audio audio{width:100%;height:38px}
.apk{margin:22px 0 6px;padding:16px 18px;border:1px solid #e0d6c4;background:#fffdf7;border-radius:4px}
.apk h2{margin:0 0 6px;font-size:19px;letter-spacing:.1em}
.apk p{margin:0 0 10px;font-size:14px;color:#5d544a;line-height:1.9}
.apkbtn{display:inline-block;padding:9px 16px;border:1px solid #9b2d20;border-radius:3px;color:#9b2d20;font-size:14px;letter-spacing:.06em}
</style>
"""

TABS = """<div class="tabs">
  <button data-v="kid" class="on">儿童版</button>
  <button data-v="parent">家长版</button>
  <button data-v="both">对读</button>
  <button data-v="print" onclick="window.print()">打印</button>
</div>"""

JS = """<script>
document.querySelectorAll('.tabs button').forEach(function(b){
  b.addEventListener('click',function(){
    if(b.dataset.v==='print'){window.print();return;}
    document.body.className='v-'+b.dataset.v;
    document.querySelectorAll('.tabs button').forEach(function(x){x.classList.remove('on')});
    b.classList.add('on');
    window.scrollTo({top:0,behavior:'smooth'});
  });
});
</script>"""


def shufa_svg(d):
    """页内矢量田字格：六姓各一格，楷体字形取自页面内嵌 RunzeKai。"""
    cols, cell, gap = 3, 300, 26
    rows = (len(d["surnames"]) + cols - 1) // cols
    w = cols * cell + (cols - 1) * gap + 40
    h = rows * cell + (rows - 1) * gap + 74
    parts = [f'<svg class="shufa-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="第{d["no"]:03d}课 六姓书写格">',
             f'<rect width="{w}" height="{h}" fill="#f4ecda"/>',
             f'<text x="20" y="34" font-family="RunzeKai" font-size="17" fill="#8b7d68">第{d["no"]:03d}课　{d["title"]}</text>']
    for i, s in enumerate(d["surnames"]):
        r, c = divmod(i, cols)
        x = 20 + c * (cell + gap)
        y = 52 + r * (cell + gap)
        # 田字格：外框 + 十字虚线
        parts += [f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="#faf4e4" stroke="#cbbca1" stroke-width="1.4"/>',
                  f'<line x1="{x+cell/2}" y1="{y}" x2="{x+cell/2}" y2="{y+cell}" stroke="#dccfb2" stroke-width="1" stroke-dasharray="9 7"/>',
                  f'<line x1="{x}" y1="{y+cell/2}" x2="{x+cell}" y2="{y+cell/2}" stroke="#dccfb2" stroke-width="1" stroke-dasharray="9 7"/>',
                  f'<text x="{x+cell/2}" y="{y+cell*0.5+62}" text-anchor="middle" font-family="RunzeKai" font-size="150" fill="#241f1b">{s[0]}</text>',
                  f'<text x="{x+8}" y="{y+cell-12}" font-family="RunzePinyin" font-size="16" fill="#8b7d68">{s[1]}</text>']
    parts.append('</svg>')
    return "\n".join(parts)


def audio_block(no):
    """有跟读音轨则以 base64 内嵌（手机端 Pages 无 Range，外链会点了没反应）。"""
    p = os.path.join(DOCS, "audio", "lesson%03d.mp3" % no)
    if not os.path.exists(p):
        return ""
    b64 = base64.b64encode(open(p, "rb").read()).decode()
    kb = os.path.getsize(p) // 1024
    return f"""<div class="audio">
<h3>跟读 · 本课六姓</h3>
<p>报题后一字一顿读六个姓，听一遍、跟一遍（{kb} KB，内嵌，离线可播）</p>
<audio controls preload="metadata" src="data:audio/mpeg;base64,{b64}"></audio>
</div>
"""


def lesson_html(d):
    sur = d["surnames"]
    two = " two" if any(len(x[0]) > 1 for x in sur) else ""
    grid = "\n".join(
        f'<div class="cell"><span class="py">{PY[s]}</span><span class="hz">{s}</span>'
        f'<span class="ord">通行本第 {d["no"]*6-5+i} 位</span></div>'
        for i, s in enumerate([x[0] for x in sur]))
    origin = "\n".join(
        f'<li><b>{s}</b><i>{PY[s]}　望出{jun}</i>'
        f'<p>{yuan}</p><em>{ren}</em>'
        f'<em>讲给孩子：{say}</em></li>'
        for s, yuan, jun, ren, say in sur)
    do = "\n".join(f"<li>{x}</li>" for x in d["kid"]["do"])
    zi = "\n".join(f"<li><b>{z}</b>　{t}</li>" for z, t in d["kid"]["zi"])
    return f"""<!doctype html>
<html lang="zh-Hans"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>第{d["no"]:03d}课 {d["title"]} · 润泽说 道可道之百家姓</title>
<meta name="description" content="{d["title"]}：六姓的来路、郡望与人物；儿童版认字，家长版讲得下去。">
<link rel="stylesheet" href="base.css"><link rel="stylesheet" href="theme.css">
{CSS}</head>
<body class="v-kid"><div class="page">

<div class="top"><span class="booktitle">{BOOK}</span><span>第{cn_num(d["no"])}课</span></div>
<h1>{"　".join(d["title"].split("　"))}</h1>
<div class="byline">{"　".join([x[0] for x in sur])}</div>
<div class="tags"><span class="tag">{d["sec"]}</span><span class="tag">六姓</span><span class="tag">十八字</span>
<span class="tag">通行本第 {d["no"]*6-5}–{d["no"]*6} 位</span></div>

<div class="surname-grid{two}">
{grid}
</div>

{audio_block(d["no"])}
{TABS}

<div class="wrap2">
<section class="kid v-kid">
  <h2>这一课在说什么</h2>
  <p>{d["kid"]["say"]}</p>
  <h2>今天做三件</h2>
  <ol>{do}</ol>
  <h2>认三个字</h2>
  <ol class="zi">{zi}</ol>
</section>

<section class="parent v-parent">
  <h2>为什么这一课排在这里</h2>
  <p>{d["parent"]}</p>
  <h2>六姓逐条</h2>
  <ul class="origin">
{origin}
  </ul>
</section>
</div>

<figure class="shufa">
{shufa_svg(d)}
<figcaption>书法栏 · 六姓书写格｜页内矢量，字取楷体，可打印临写</figcaption>
</figure>

<figure>
<img class="hero" src="img/lesson{d["no"]:03d}.png" alt="第{d["no"]:03d}课 {d["title"]} 主图">
<figcaption>主图 · {d["title"]}</figcaption>
</figure>

<footer><span>{BOOK}<img class="sealmark" src="seal.svg" alt="润泽印"></span>
<span><a href="mulu.html" style="color:#9b2d20">目录</a> <a href="suomu.html" style="color:#9b2d20">姓目</a> <a href="index.html" style="color:#9b2d20">卷首</a></span></footer>
</div>
{JS}
</body></html>
"""


def counts(lessons):
    sur = [x[0] for d in lessons for x in d["surnames"]]
    return len(sur), sum(1 for x in sur if len(x) == 1), sum(1 for x in sur if len(x) > 1)


def suomu_html(lessons):
    import unicodedata
    rows = []
    for d in lessons:
        for i, x in enumerate(d["surnames"]):
            py = PY.get(x[0], "")
            key = "".join(c for c in unicodedata.normalize("NFD", py) if c.isalpha()).lower()
            rows.append((key, x[0], py, d["no"] * 6 - 5 + i, d["no"]))
    rows.sort()
    groups = {}
    for key, hz, py, ordn, no in rows:
        groups.setdefault(key[:1].upper() or "·", []).append((hz, py, ordn, no))
    blocks = []
    for g in sorted(groups):
        items = "\n".join(
            f'<a class="sg" href="lesson{no:03d}.html"><b>{hz}</b><i>{py}</i><em>{ordn}</em></a>'
            for hz, py, ordn, no in groups[g])
        blocks.append(f'<div class="sgrp"><h2>{g}</h2><div class="sgrid">{items}</div></div>')
    total, single, comp = counts(lessons)
    return f"""<!doctype html>
<html lang="zh-Hans"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>姓目 · {BOOK}</title>
<link rel="stylesheet" href="base.css"><link rel="stylesheet" href="theme.css">{CSS}
<style>
.sgrp{{margin:26px 0 6px}}
.sgrp h2{{font-size:15px;letter-spacing:.18em;color:#9b2d20;border-bottom:1px solid #e0d6c4;padding-bottom:6px}}
.sgrid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:8px;margin-top:12px}}
.sg{{display:block;border:1px solid #e6ddcb;background:#fffdf7;padding:8px 6px;text-align:center;border-radius:3px;text-decoration:none;color:#26221d}}
.sg b{{display:block;font-family:"RunzeKai","Kaiti SC",KaiTi,serif;font-size:24px;line-height:1.2}}
.sg i{{display:block;font-style:normal;font-size:11px;color:#6b4b30;font-family:"RunzePinyin","Andika",Georgia,serif}}
.sg em{{display:block;font-style:normal;font-size:10px;color:#a89c8b;margin-top:3px}}
</style></head>
<body><div class="page">
<div class="top"><span>{BOOK}</span><span>姓目</span></div>
<h1>姓 目</h1>
<div class="byline">共 {total} 姓 · 单姓 {single} · 复姓 {comp} · 按拼音排</div>
<p class="small">点姓入课。数字是通行本位次。</p>
{"".join(blocks)}
<footer><span>{BOOK}<img class="sealmark" src="seal.svg" alt="润泽印"></span>
<span><a href="index.html" style="color:#9b2d20">卷首</a> <a href="mulu.html" style="color:#9b2d20">目录</a></span></footer>
</div></body></html>
"""


def apk_block(ver=None):
    """首页下载块：docs/dl 下有 apk 才出；包内由 build_apk_assets 剥除。"""
    d = os.path.join(DOCS, "dl")
    cands = sorted(glob.glob(os.path.join(d, "daokedao-baijiaxing-v*.apk")))
    if not cands:
        return ""
    p = cands[-1]
    name = os.path.basename(p)
    ver = name.split("-v")[-1][:-4]
    mb = os.path.getsize(p) / 1024 / 1024
    return f"""<!-- apk-dl:start -->
<div class="apk">
<h2>安卓离线包</h2>
<p>全站离线可读，含八十四课、八十四张主图与八十四条跟读音轨，不联网也放得出声。</p>
<p><a class="apkbtn" href="dl/{name}">下载 APK · {mb:.0f} MB · v{ver}</a></p>
</div>
<!-- apk-dl:end -->
"""


def index_html(lessons):
    total, single, comp = counts(lessons)
    secs = {}
    for d in lessons:
        secs.setdefault(d["sec"], []).append(d)
    blocks = []
    for sec, items in secs.items():
        cards = "\n".join(
            f'<a class="card" href="lesson{d["no"]:03d}.html"><span class="n">{d["no"]:03d}</span>'
            f'<span class="t">{d["title"]}</span><span class="d">{"、".join(x[0] for x in d["surnames"])}</span></a>'
            for d in items)
        blocks.append(f'<div class="sec"><h2>{sec}（<span class="cnt">{len(items)}</span> 课）</h2>'
                      f'<div class="lessons">{cards}</div></div>')
    body = "\n".join(blocks)
    return f"""<!doctype html>
<html lang="zh-Hans"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>润泽说 道可道之百家姓 · 蒙学读本</title>
<meta name="description" content="百家姓四卷八十四课，一课六姓：姓的来路、郡望与人物；儿童版认字，家长版讲得下去。">
<link rel="stylesheet" href="base.css"><link rel="stylesheet" href="theme.css">{CSS}</head>
<body><div class="page">
<div class="top"><span class="booktitle">{BOOK}</span><span>全卷八十四课</span></div>
<h1>百 家 姓</h1>
<div class="byline">润 泽 说 · 道 可 道 · 蒙 学 读 本</div>

<div class="lead">
<p>《百家姓》不是按人口排的。它成于北宋初年，开头「赵钱孙李」四姓，正好是国姓、吴越王、王妃、南唐国姓——一句四姓，背后是五代十国刚刚归于一统。全篇五百零四姓，单姓 {single}、复姓 {comp}；四字一句，读起来像顺口溜，其实是五百零四段搬家史。</p>
<p>这一卷一课六姓，四卷八十四课：卷一至卷三收单姓，卷四收复姓与余姓（两字姓六家一课）。每课六层：原文栏六姓大字带拼音；儿童版说这一课在讲什么、今天做三件、认三个字；家长版六姓逐条——姓从哪来（封国、封邑、官名、王父之字、避讳改姓）、郡望在哪、出过什么人，最后一句「讲给孩子」；书法栏是页内矢量田字格，可打印临写；主图一课一张。</p>
</div>

{apk_block(VERSION)}

<div class="meta chips"><span class="chip-label">已刊</span><span class="chip on">{len(lessons)} 课 · {total} 姓</span></div>
{body}

<footer><span>{BOOK}<img class="sealmark" src="seal.svg" alt="润泽印"></span>
<span>四卷八十四课 · {total} 姓 · <a href="mulu.html" style="color:#9b2d20">目录</a> <a href="suomu.html" style="color:#9b2d20">姓目</a></span></footer>
</div>
</body></html>
"""


def mulu_html(lessons):
    total, single, comp = counts(lessons)
    rows = "\n".join(
        f'<tr><td>{d["no"]:03d}</td><td><a href="lesson{d["no"]:03d}.html">{d["title"]}</a></td>'
        f'<td>{d["sec"]}</td><td>{"、".join(x[0] for x in d["surnames"])}</td></tr>'
        for d in lessons)
    return f"""<!doctype html>
<html lang="zh-Hans"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>目录 · 润泽说 道可道之百家姓</title>
<link rel="stylesheet" href="base.css"><link rel="stylesheet" href="theme.css">{CSS}</head>
<body><div class="page">
<div class="top"><span>{BOOK}</span><span>目录</span></div>
<h1>目 录</h1>
<div class="byline">四卷八十四课 · 五百零四姓</div>
<p class="small">共 {total} 姓：单姓 {single}（卷一至卷三，001–068 课）、复姓 {comp}（卷四，069–084 课，两字姓六家一课）。</p>
<table>
<thead><tr><th>课</th><th>六姓</th><th>卷</th><th>课内姓氏</th></tr></thead>
<tbody>{rows}</tbody>
</table>
<footer><span>{BOOK}</span><span><a href="index.html" style="color:#9b2d20">卷首</a> <a href="suomu.html" style="color:#9b2d20">姓目</a></span></footer>
</div></body></html>
"""


def main():
    os.makedirs(DOCS, exist_ok=True)
    lessons = load()
    for d in lessons:
        open(os.path.join(DOCS, f'lesson{d["no"]:03d}.html'), "w", encoding="utf-8").write(lesson_html(d))
        print("ok", f'{d["no"]:03d}', d["title"])
    open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(index_html(lessons))
    open(os.path.join(DOCS, "mulu.html"), "w", encoding="utf-8").write(mulu_html(lessons))
    open(os.path.join(DOCS, "suomu.html"), "w", encoding="utf-8").write(suomu_html(lessons))
    miss = [f'{d["no"]:03d}' for d in lessons
            if not os.path.exists(os.path.join(DOCS, "img", f'lesson{d["no"]:03d}.png'))]
    print("index:", len(lessons), "课", "| 缺主图:", "无" if not miss else " ".join(miss))


if __name__ == "__main__":
    main()
