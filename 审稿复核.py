"""离线找出应当回看的稿件位置。只作提示，不能代替读戏。"""
import re
import sys
from pathlib import Path
from 审片 import LINE, read, sections
from 配音替读 import 合成文本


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


if __name__ == "__main__":
    for item in 检查(Path(sys.argv[1])):
        print(*item, sep="\t")
