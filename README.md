# 润泽说 道可道之百家姓

蒙学读本。四卷八十四课，一课六姓，共五百零四姓（单姓四百四十四、复姓六十）。

- 在线阅读：https://q1z2q3-debug.github.io/daokedao-baijiaxing/
- 目录（可查姓／课号／拼音）：https://q1z2q3-debug.github.io/daokedao-baijiaxing/mulu.html
- 姓目：https://q1z2q3-debug.github.io/daokedao-baijiaxing/suomu.html
- 安卓离线包：https://q1z2q3-debug.github.io/daokedao-baijiaxing/dl/daokedao-baijiaxing-v1.2.2.apk

## 体例

一课六姓，六层：

1. **原文栏**：六姓大字，逐字拼音，标通行本位次；
2. **儿童版**：这一课在说什么、今天做三件、认三个字；
3. **家长版**：六姓逐条——得姓之由（封国／封邑／官名／王父之字／避讳改姓）、郡望、人物，末附「讲给孩子」一句；
4. **书法栏**：页内矢量田字格，楷体字形来自内嵌 woff2，可打印临写；
5. **主图**：一课一张，Pillow 分层所作「六姓木牌挂架」，不依赖生图模型；
6. **跟读音轨**：每课一条（出声先报题，再一字一顿读六姓），base64 内嵌页内，离线可播；卷一 001–025 二十五条全出（`docs/audio/`），卷二 026–050 全出；卷三 051–068 全出；卷四 069–084 全出。

## 卷次

| 卷 | 课 | 姓 | 状态 |
|---|---|---|---|
| 卷一 | 001–025 | 单姓 001–150 | **全收** |
| 卷二 | 026–050 | 单姓 151–300 | **全收** |
| 卷三 | 051–068 | 单姓 301–408 | **全收** |
| 卷四 | 069–084 | 复姓 60 + 余下单姓 36 | **全收** |

## 构建

```bash
python3 scripts/scene_bjx.py     # 主图 → docs/img/lessonNNN.png
python3 scripts/build_bjx.py     # 课页 / 首页 / 目录
python3 scripts/embed_fonts.py   # 用字子集化，内嵌 docs/fonts
```

数据在 `scripts/data_bjx_*.py`，每课一条 dict；`scripts/bjx_pinyin.py` 是逐字核定的读音表（多音姓按姓氏读法）。

## 许可

文本 CC BY-NC-SA 4.0；构建代码 MIT；字体 AR PL UKai（Arphic Public License）、SIL Andika（OFL），见 `assets/`。
