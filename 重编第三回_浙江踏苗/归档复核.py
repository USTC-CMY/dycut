"""只读核验，并由标准输出提供逐镜索引。"""
import csv
import json
import sys
from pathlib import Path

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base.parent))
from 审片 import seconds, srt, clean, read


def stamp(frame):
    return f"{frame//1500:02}:{frame//25%60:02}.{frame%25*40:03}"


def build():
    rows = list(csv.reader(read(base/'备剪表.tsv').splitlines(), delimiter='\t'))[1:]
    events = json.loads(read(base/'时间线.json'))
    sub = srt(base/'成片.srt')
    assert len(events)==len(rows)==74 and len(sub)==373
    pos = count = 0
    clips = set()
    lines = ['章节\t声音\t成片入\t成片出\t原集\t原片入\t原片出(不含)\t帧数\t声音文件或来源\t所在段字幕']
    for row, (ch,tag,start,dur,shots,caps) in zip(rows,events):
        chapter,label,a,b,raw,subtitle = row
        assert tag not in clips and start==pos and int(chapter)==ch+1
        clips.add(tag)
        assert label == ('解说' if tag>0 else '原声')+str(abs(tag))
        assert round(seconds(a)*25)==start and round(seconds(b)*25)==start+dur
        assert shots==json.loads(raw) and sum(s[2] for s in shots)==dur
        assert clean(subtitle)==clean(''.join(t for _,_,t in caps))
        for x,y,t in caps:
            sa,sb,st=sub[count]
            assert abs(sa-start/25-x)<.0011 and abs(sb-start/25-y)<.0011 and t.strip()==st
            count+=1
        voice='随原片'
        if tag>0:
            voice=('备选' if tag in (24,35,38) else '白桦')+f'{tag:02}.wav'
            assert (base/voice).stat().st_size>44
            assert clean(json.loads(read(base/voice.replace('.wav','.json')))[-1])==clean(subtitle)
        for ep,sec,frames in shots:
            src=round(sec*25)
            assert ep in (1,2) and frames>0 and abs(src-sec*25)<.001
            lines.append('\t'.join(map(str,[chapter,label,stamp(pos),stamp(pos+frames),ep,stamp(src),stamp(src+frames),frames,voice,subtitle])))
            pos+=frames
    assert count==373 and pos==22563 and clips==set(range(-32,43))-{0}
    return '\n'.join(lines)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("请勿关闭断言")
    data=build()
    if '--print' in sys.argv:
        print(data)
    else:
        assert data==read(base/'逐镜索引.tsv').rstrip('\n')
        print(len(data.splitlines())-1,'镜头，74 段，373 条字幕，22563 帧一致')
