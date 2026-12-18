"""本地只读。支持第七稿格式的解说稿及竖版发布片。"""
import argparse
import math
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
FF = ROOT / "本地试训_A01/bin/ffmpeg.exe"
STAMP = r"(?:\d+:)?\d{1,2}:[0-5]\d(?:[.,]\d{1,3})?"
LINE = re.compile(rf"【原声 ({STAMP}) 至 ({STAMP}) · (.+?)】")


def read(file):
    return file.read_text(encoding="utf-8-sig")


def current(label):
    match = re.search(rf"^{label}　\[.*?\]\(([^)]+)\)", read(ROOT / "剪辑工作台.md"), re.M)
    if not match:
        raise ValueError(f"剪辑工作台缺少{label}，请指定路径")
    return ROOT / unquote(match[1])


def seconds(stamp):
    t = 0
    for value in stamp.replace(",", ".").split(":"):
        t = t * 60 + float(value)
    return round(t, 3)


def clock(t):
    minutes, seconds_left = divmod(round(t * 10), 600)
    return f"{minutes:02}:{seconds_left/10:04.1f}"


def srt(file):
    rows = []
    for i, block in enumerate(re.split(r"\n\s*\n", read(file).strip()), 1):
        lines = block.splitlines()
        m = re.fullmatch(rf"({STAMP})\s+-->\s+({STAMP})", lines[1].strip()) if len(lines) >= 3 else None
        if not m or not lines[0].strip().isdigit():
            raise ValueError(f"{file.name} 第 {i} 块字幕格式异常")
        a, b = map(seconds, m.groups())
        if b <= a or (rows and a < rows[-1][0]):
            raise ValueError(f"{file.name} 第 {i} 块字幕起止或顺序异常")
        rows.append((a, b, "".join(lines[2:]).strip()))
    return rows


def clean(value):
    return re.sub(r"[^一-鿿0-9a-zA-Z]", "", re.sub(r"〔[^〕]*〕", "", value))


def sections(file):
    parts = []
    clip = None
    for n, line in enumerate(read(file).splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        if re.match(r"^## \d+\s+", line):
            parts.append((line[3:], []))
            clip = None
            continue
        if not parts:
            continue
        if line.startswith(("## 审稿依据", "## 核对与剪辑说明")):
            break
        items = parts[-1][1]
        if line.startswith(">"):
            if clip is None:
                raise ValueError(f"第 {n} 行引用缺原声时间")
            clip["text"] += line[1:].strip()
            continue
        clip = None
        if m := LINE.fullmatch(line):
            a, b, who = m.groups()
            if seconds(a) >= seconds(b):
                raise ValueError(f"第 {n} 行原声出点须晚于入点")
            clip = dict(at=n, a=seconds(a), b=seconds(b), stamp=a, who=who, text="")
            items.append(clip)
        elif line.startswith(("【画面】", "【声音】", "![", "[")):
            continue
        elif line.startswith(("#", "【")):
            raise ValueError(f"第 {n} 行标记未识别，请检查稿件格式")
        else:
            items.append(len(re.findall("[一-鿿]", line)))
    if not parts or any(not items for _, items in parts):
        raise ValueError("需要有正文的编号章节，如 ## 01　开场")
    return parts


def draft(file, source, rate):
    if not math.isfinite(rate) or rate <= 0:
        raise ValueError("语速须为正数")
    rows = srt(source)
    total = voice = 0
    clips, warnings, errors = [], [], []
    print(f"{file.name}  对照 {source.name}  每秒 {rate:g} 个汉字")
    print("预计入点  段长      解说字数   原声处数/秒    分段")
    for title, items in sections(file):
        words = sum(x for x in items if isinstance(x, int))
        cuts = [x for x in items if isinstance(x, dict)]
        duration = sum(x["b"] - x["a"] for x in cuts)
        print(f"{clock(total/rate+voice)}  {clock(words/rate+duration)}  {words:5} 字    {len(cuts):2} / {duration:6.2f}   {title}")
        for x in items:
            if isinstance(x, int):
                total += x
                continue
            a, b = x["a"], x["b"]
            x["start"] = total / rate + voice
            target = [r for r in rows if a <= r[0]+.011 and r[1] <= b+.011]
            msg = f"第{x['at']}行 {x['stamp']} {x['who']}"
            if not target or abs(target[0][0]-a) > .011 or abs(target[-1][1]-b) > .011:
                errors.append(f"{msg} 出入点与字幕边界不符，请回听")
            elif not clean(x["text"]) or clean(x["text"]) != clean("".join(r[2] for r in target)):
                errors.append(f"{msg} 引文与字幕有差异，原字幕为 {''.join(r[2] for r in target)}")
            if clips and a < clips[-1]["b"] - .001:
                warnings.append(f"预计 {clock(x['start'])}，原片从 {clips[-1]['stamp']} 转到 {x['stamp']}，检查倒叙或重用的提示")
            clips.append(x)
            voice += b-a
    print(f"合计 {total} 字，原声 {len(clips)} 处共 {voice:.2f} 秒，估计 {clock(total/rate+voice)}。未加额外反应、环境声、停顿和转场。")
    if clips:
        print(f"首段标注对白预计在 {clock(clips[0]['start'])} 进入。最长的三处供回听")
        for x in sorted(clips, key=lambda c: c["a"]-c["b"])[:3]:
            print(f"  预计 {clock(x['start'])}，原片 {x['stamp']}，{x['b']-x['a']:.2f} 秒，{x['who']}")
    for msg in warnings + errors:
        print(msg)
    print(f"原声文本或时间待核 {len(errors)} 处。只比字幕，忽略标点和〔表演标注〕，未核声音、人物或画面。")
    return int(bool(errors))


def film(file, subtitle):
    if not file.is_file():
        raise FileNotFoundError(file)
    cmd = [str(FF), "-nostdin", "-hide_banner", "-nostats", "-xerror",
           "-protocol_whitelist", "file", "-i", str(file.resolve()),
           "-map", "0:v:0", "-map", "0:a:0", "-af", "ebur128=peak=true:framelog=verbose",
           "-f", "null", "-"]
    proc = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace")
    log = proc.stderr
    if proc.returncode:
        raise ValueError("音视频解码未完成\n" + log[-700:])
    info, _, _ = log.partition("Stream mapping:")
    video = re.search(r"Video: (\w+).*? (\d{2,5})x(\d{2,5})[ ,\[].*?([\d.]+) fps", info)
    audio = re.search(r"Audio: (\w+).*?(\d+) Hz", info)
    frames = re.search(r"frame=\s*(\d+).*?time=([\d:.]+)", log)
    loud = re.search(r"\bI:\s+(\S+) LUFS", log)
    peak = re.search(r"Peak:\s+(\S+) dBFS", log)
    if not all([video, audio, frames, loud, peak]):
        raise ValueError("未能完整读取音视频参数或响度，请复核 FFmpeg 输出")
    codec, w, h, fps = video.groups()
    duration = seconds(frames[2])
    print(f"{file.name}  解码 {frames[1]} 帧，{duration:.2f} 秒，{w}×{h}，{fps} fps，{codec}，{audio[1]} {audio[2]} Hz")
    print(f"综合响度 {loud[1]} LUFS，真峰值 {peak[1]} dBFS。")
    issues = []
    if (w, h) != ("1080", "1920"):
        issues.append("与系列发布版 1080×1920 不同")
    if not int(frames[1]) or duration <= 0 or not math.isfinite(float(peak[1])):
        issues.append("画面为空或音轨无有效峰值")
    if subtitle:
        rows = srt(subtitle)
        print(f"{subtitle.name}  {len(rows)} 条字幕")
        for i, (a, b, line) in enumerate(rows, 1):
            if b > duration + .01:
                issues.append(f"字幕 {i} 超出片尾")
            if i > 1 and a < rows[i-2][1]:
                issues.append(f"字幕 {i} 与前一条重叠")
            if not line:
                issues.append(f"字幕 {i} 空白")
    else:
        print("未提供成片 SRT，未查字幕")
    for issue in issues:
        print(issue)
    print(f"待核 {len(issues)} 项。仍须人工复看烧录字幕、表演、声音衔接和封面。")
    return int(bool(issues))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    d = modes.add_parser("稿", help="分段估时并检查单集原声")
    d.add_argument("file", nargs="?", type=Path)
    d.add_argument("--srt", type=Path, help="原剧字幕，默认按工作台")
    d.add_argument("--rate", type=float, default=5.5, help="每秒口播汉字数")
    f = modes.add_parser("片", help="解码并检查发布版")
    f.add_argument("file", type=Path)
    f.add_argument("--srt", type=Path, help="成片字幕")
    args = parser.parse_args()
    if args.mode == "稿":
        return draft(args.file or current("当前稿"), args.srt or current("原剧字幕"), args.rate)
    return film(args.file, args.srt)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as e:
        print(f"检查中止，{e}", file=sys.stderr)
        sys.exit(2)
