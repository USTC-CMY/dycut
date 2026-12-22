"""按派工清单读本地交付，避免把采集、校订、验收混算。"""
import csv
import re
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parent


def table(name):
    return list(csv.DictReader((root/name).read_text('utf-8-sig').splitlines(),delimiter='\t'))


def read(p):
    return p.read_text('utf-8-sig').strip() if p.is_file() else ''


def 时间块(raw):
    return [int(m)*60+int(s) for m,s in re.findall(r'^\[(\d+):(\d\d)\]\s*\S',raw,re.M)]


def 复核定位(raw,词):
    return [m for m,t in re.findall(r'^\[(\d+:\d\d)\]\s*(.*?)(?=^\[\d+:\d\d\]|\Z)',raw,re.M|re.S)
            if 词 in ''.join(t.split())]


def check():
    issues=[]
    videos=table('WorkBuddy清单.tsv')+table('TeleAgent清单.tsv')
    if len({r['地址'] for r in videos})!=204 or len(videos)!=204:
        issues.append('清单规模或重复地址有变化，请对照合集核查')
    folders={'谢玄1991':'谢玄研究','尘隐清悟':'尘隐研究','一条闲木鱼':'闲木鱼研究'}
    for author,folder in folders.items():
        base=root/folder
        stats=Counter()
        pending=[]
        for r in videos:
            if r['作者']!=author:
                continue
            stats['计划']+=1
            num=r['序号'].zfill(2)
            if author=='谢玄1991':
                raw=read(base/'转写稿'/f'谢玄_{num}.md')
                note=read(base/'校订笔记'/f'谢玄{num}_校订.md')
                if note:
                    stats['有校订稿']+=1
            else:
                ds=list(base.glob(num+'_*'))
                if len(ds)!=1:
                    issues.append((author,num,'目录数量',len(ds)))
                    continue
                raw=read(ds[0]/'转写稿.md')
                note=read(ds[0]/'研究笔记.md')
                if read(ds[0]/'整理稿.md'):
                    stats['有整理稿']+=1
                if note:
                    stats['自标深读' if '深读笔记' in note[:320] and '自动初稿' not in note[:320] else '其余笔记']+=1
            if note and not raw:
                issues.append((author,num,'有笔记缺本地转写'))
            if not raw:
                pending.append(num)
                continue
            if r['地址'].rstrip('/') not in raw or not re.search(r'\[\d+:\d\d(?::\d\d)?\]\s*\S',raw):
                issues.append((author,num,'来源或时间戳待查'))
            else:
                stats['有来源和时间戳']+=1
            times=时间块(raw)
            if times and times!=sorted(set(times)):
                issues.append((author,num,'重复或倒序时间块'))
            if raw and not note:
                stats['有转写待笔记']+=1
            if author=='谢玄1991' and int(num)>=7 and note:
                if not all(k in note for k in ('博主说法','剧中事实','整理者判断')) and not all(k in note for k in ('博主','转述','整理者判断')):
                    issues.append((author,num,'分栏待核'))
        print(author,dict(stats),'缺转写',len(pending),','.join(pending))
    articles=table('廖诗琴研究/完成情况.tsv')
    stats=Counter()
    if len(articles)!=50 or len({r['原链接'] for r in articles})!=50:
        issues.append('文章规模或链接重复待查')
    for r in articles:
        d=root/'廖诗琴研究'/r['落脚目录']
        if read(d/'原文.md'):
            stats[r['系列']]+=1
        else:
            issues.append(('缺原文',r['标题']))
        note=read(d/'研究笔记.md')
        if note:
            stats['自动初稿' if '自动初稿' in note[:320] else '其他笔记']+=1
    print('廖诗琴',dict(stats))
    print('异常',len(issues),issues[:10],'只核文件和标记，未核语义')
    return bool(issues)


if __name__=='__main__':
    raise SystemExit(int(check()))
