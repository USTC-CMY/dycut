"""只生成送入白桦的文本副本，不修改原稿。"""
import re
from pathlib import Path


def 合成文本(正文):
    对照 = {}
    for 行 in Path(__file__).with_name("配音读音表.md").read_text("utf8").splitlines():
        if not 行.startswith("| 第"):
            continue
        _, 原词, _, 替读, 状态, _ = (项.strip() for 项 in 行.strip("|").split("|"))
        if 状态 not in ("试用", "已听准"):
            continue
        if len(原词) < 2 or not 替读 or 对照.setdefault(原词, 替读) != 替读:
            raise ValueError(f"请复核替读词组：{原词}")
    命中 = []
    def 替换(m):
        词 = m.group()
        命中.append((m.start(), 词, 对照[词]))
        return 对照[词]
    if not 对照:
        return 正文, 命中
    模式 = "|".join(map(re.escape, sorted(对照, key=len, reverse=True)))
    return re.sub(模式, 替换, 正文), 命中
