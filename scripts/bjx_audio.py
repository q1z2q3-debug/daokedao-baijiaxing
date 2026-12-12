# -*- coding: utf-8 -*-
"""《润泽说 道可道之百家姓》跟读音轨装配。

一课一条：报题（「第〇二五课，梅盛林刁，钟徐」）单独合成 → 0.9 秒留白 →
六姓一字一顿（六姓各自单念，字间留白）→ 限峰 −1.4 dBFS → 96 kbps 单声道 mp3。

用法：
    python3 scripts/bjx_audio.py build 025 <报题aka> <正文aka>
产物 docs/audio/lesson025.mp3，并打印时长／峰值／体积，供入库前自检。
"""
import os, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, "音频", ".work")
OUT = os.path.join(ROOT, "docs", "audio")


def sh(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", path], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def mean(path):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "mean_volume" in line:
            return float(line.split("mean_volume:")[1].strip().split()[0])
    return -99.0


def peak(path):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "max_volume" in line:
            return line.split("max_volume:")[1].strip()
    return "?"


def build(no, bao_url, zw_url):
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    tag = str(no).zfill(3)
    bao = os.path.join(WORK, f"{tag}_bao.wav")
    zw = os.path.join(WORK, f"{tag}_zw.wav")
    gap = os.path.join(WORK, "gap09.wav")
    for url, dst in ((bao_url, bao), (zw_url, zw)):
        # aka 链接偶发「upstream connect error」只回 91 字节文本，重试到可解码为止
        for attempt in range(1, 8):
            subprocess.run(["curl", "-sL", url, "-o", dst], check=True)
            if os.path.getsize(dst) > 100_000 and probe(dst) > 1.0:
                break
            if attempt == 7:
                raise SystemExit(f"下载失败（{dst}）：{open(dst,'rb').read(120)!r}")
            time.sleep(2)
        tmp = dst + ".cvt.wav"
        sh("ffmpeg", "-v", "error", "-y", "-i", dst, "-ar", "44100", "-ac", "1", tmp)
        os.replace(tmp, dst)
    if not os.path.exists(gap):
        sh("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
           "-t", "0.9", "-ar", "44100", "-ac", "1", gap)
    lst = os.path.join(WORK, f"{tag}_list.txt")
    with open(lst, "w") as f:
        for p in (bao, gap, zw):
            f.write("file '%s'\n" % p)
    raw = os.path.join(WORK, f"{tag}_raw.wav")
    lim = os.path.join(WORK, f"{tag}_lim.wav")
    sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
       "-ar", "44100", "-ac", "1", raw)
    # 电平先统一到 mean −19.8 dB（与样课 025 齐平），再限峰 −1.4 dBFS
    gain = -19.8 - mean(raw)
    sh("ffmpeg", "-v", "error", "-y", "-i", raw,
       "-af", f"volume={gain:.2f}dB,alimiter=limit=-1.4dB:level=false", lim)
    mp3 = os.path.join(OUT, f"lesson{tag}.mp3")
    sh("ffmpeg", "-v", "error", "-y", "-i", lim, "-codec:a", "libmp3lame",
       "-b:a", "96k", "-ar", "44100", "-ac", "1", mp3)
    print(f"{tag}: {probe(mp3):.2f}s  均值 {mean(lim):.1f} dB  峰值 {peak(lim)}  {os.path.getsize(mp3)//1024} KB")
    return mp3


def again(no):
    """已有 .work 里报题与正文 wav 时，只重做电平/编码（统一响度用）。"""
    tag = str(no).zfill(3)
    bao = os.path.join(WORK, f"{tag}_bao.wav")
    zw = os.path.join(WORK, f"{tag}_zw.wav")
    if not (os.path.exists(bao) and os.path.exists(zw)):
        raise SystemExit(f"{tag}: 缺 .work 素材，须带 URL 重新 build")
    gap = os.path.join(WORK, "gap09.wav")
    lst = os.path.join(WORK, f"{tag}_list.txt")
    with open(lst, "w") as f:
        for p in (bao, gap, zw):
            f.write("file '%s'\n" % p)
    raw = os.path.join(WORK, f"{tag}_raw.wav")
    lim = os.path.join(WORK, f"{tag}_lim.wav")
    sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
       "-ar", "44100", "-ac", "1", raw)
    gain = -19.8 - mean(raw)
    sh("ffmpeg", "-v", "error", "-y", "-i", raw,
       "-af", f"volume={gain:.2f}dB,alimiter=limit=-1.4dB:level=false", lim)
    mp3 = os.path.join(OUT, f"lesson{tag}.mp3")
    sh("ffmpeg", "-v", "error", "-y", "-i", lim, "-codec:a", "libmp3lame",
       "-b:a", "96k", "-ar", "44100", "-ac", "1", mp3)
    print(f"{tag}: {probe(mp3):.2f}s  均值 {mean(lim):.1f} dB  峰值 {peak(lim)}  {os.path.getsize(mp3)//1024} KB")


if __name__ == "__main__":
    if len(sys.argv) >= 5 and sys.argv[1] == "build":
        build(sys.argv[2], sys.argv[3], sys.argv[4])
    elif len(sys.argv) == 3 and sys.argv[1] == "again":
        again(sys.argv[2])
    else:
        print(__doc__)
        sys.exit(1)
