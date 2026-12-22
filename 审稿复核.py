"""离线找出应当回看的稿件位置。只作提示，不能代替读戏。"""
import re
import sys
from pathlib import Path
from 审片 import LINE, read, sections
from 配音替读 import 合成文本


def 策划回读(正文, 策划):
    段落 = []
    for 行号, 行 in enumerate(正文.splitlines(), 1):
        行 = 行.strip()
        if 行.startswith(("## 审稿依据", "## 核对与剪辑说明")):
            break
        if re.match(r"## \d+\s", 行):
            段落.append([])
        elif 段落 and 行 and not 行.startswith(("#", ">", "【", "![", "[")):
            段落[-1].append((行号, 行))
    for 行 in 策划.splitlines():
        if not 行.startswith("| ") or 行.startswith("| 核对项 "):
            continue
        名称, 词组, 问题 = (项.strip() for 项 in 行.strip("|").split("|"))
        候选 = []
        for 段 in 段落:
            命中 = [[n for n, text in 段 if any(w in text for w in 组.split("/"))]
                    for 组 in 词组.split()]
            if 命中 and all(命中):
                候选.extend(n for 组 in 命中 for n in 组)
        位置 = ",".join(map(str, sorted(set(候选)))) or "未定位"
        yield 位置, "策划回读", 名称 + "　" + 问题


def 检查(path):
    sections(path)
    active = False
    ep = None
    narration = []
    seen = set()
    last = None
    for n, line in enumerate(read(path).splitlines(), 1):
        line = line.strip()
        if line.startswith(("## 审稿依据", "## 核对与剪辑说明")):
            break
        if re.match(r"## \d+\s", line):
            active = True
        if not active or not line or line.startswith(("#", ">", "![", "[")):
            continue
        match = LINE.fullmatch(line)
        if match:
            who = match[3]
            source = re.match(r"第(\d+)集\s*(.*)", who)
            if source:
                if ep and ep != source[1]:
                    yield n, "跨集", f"{ep}→{source[1]}，核对切前引入及回场。前句 " + (narration[-1][-32:] if narration else "无解说")
                ep = source[1]
                who = source[2]
            for person in re.split("[、，]", who):
                if person and person not in seen:
                    seen.add(person)
                    yield n, "首次原声", person + "，复核此前侧提、身份和本场利害"
            narration.clear()
        elif not line.startswith("【"):
            narration.append(line)
            last = (n, line)
            if re.search("您怎么|您倒是|您猜|替.{1,6}说句|替.{1,6}问一句|[？?]$", line):
                yield n, "追问", line[-46:] + "　答案在哪，哪一步发生了变化？"
            if re.search("刘和平(?!老师)",line):
                yield n, "尊称", "刘和平老师"
            for _, word, alt in 合成文本(line)[1]:
                yield n, "替读", word + " → " + alt + "，只改合成副本"
    if last:
        yield last[0], "收尾", last[1][-55:] + "　脱离开头暗示，能听懂人名、决定和后果吗？"
    正文 = read(path)
    回目 = re.search(r"^#\s*(第[一二三四五六七八九十百零〇0-9]+回)", 正文, re.M) or re.match(r"(第[^_]+回)_", path.name)
    if 回目:
        方案 = Path(__file__).parent / "混剪库" / (回目[1] + "_导演策划.md")
        if 方案.is_file():
            yield from 策划回读(正文, read(方案))


if __name__ == "__main__":
    for item in 检查(Path(sys.argv[1])):
        print(*item, sep="\t")
