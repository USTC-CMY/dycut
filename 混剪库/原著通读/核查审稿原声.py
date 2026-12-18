"""核对同名 HTML 和 Markdown 审稿文件的原声、时间及字数。"""
import json
import re
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
path = Path(sys.argv[1]) if len(sys.argv) > 1 else folder / "第一回_谁替百姓答应_第七稿.md"
md = path.read_text(encoding="utf-8-sig")
page = path.with_suffix(".html").read_text(encoding="utf-8-sig")
matches = re.findall(r"【原声 (.*?) · (.*?)】\n\n((?:> [^\n]+\n)+)", md)
speech = md.split("## 01　", 1)[1].split("## 审稿依据", 1)[0]
text = "".join(x for x in speech.splitlines()[1:] if not x.startswith(("!", "#", "【", ">")))
cues = json.JSONDecoder().raw_decode(page.split("const cues=", 1)[1])[0]
srt = (folder.parent / "素材/E01.srt").read_text(encoding="utf-8-sig")
lines = re.findall(r"(\d\d:\d\d:\d\d,\d+) --> (\d\d:\d\d:\d\d,\d+)\n([^\n]+)", srt)

def seconds(value):
    hour, minute, sec = value.replace(",", ".").split(":")
    return int(hour)*3600 + int(minute)*60 + float(sec)

def words(value):
    return re.sub(r"[^一-鿿0-9a-zA-Z]", "", value.replace("〔停住〕", ""))

used = [item for item in cues if item["group"] >= 0]
assert len(used) == len(matches) > 0
for item in cues:
    rows = lines[item["i"]-1:item["j"]]
    assert abs(seconds(rows[0][0])-item["a"]) < .011, item
    assert abs(seconds(rows[-1][1])-item["b"]) < .011, item
    assert words(item["s"]) == words("".join(t[2] for t in rows)), item
for item, (stamp, who, quote) in zip(used, matches):
    assert (stamp, who, words(quote)) == (item["stamp"], item["w"], words(item["s"])), item
n = len(re.findall("[一-鿿]", text))
duration = sum(x["b"]-x["a"] for x in used)
assert f"解说 {n} 个汉字" in md and f"{duration:.2f} 秒" in md
print(f"字幕 {len(lines)} 条，拟用 {len(used)} 处，备选 {len(cues)-len(used)} 处。台词与时间核对通过，忽略标点和停顿标注。")
print(f"解说 {n} 个汉字，原声 {duration:.2f} 秒，按每秒 5.5 字估算 {n/5.5+duration:.1f} 秒。")
