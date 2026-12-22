"""只读原素材，输出连读版画面索引和校验清单。"""
import csv,hashlib,json,re,sys,wave
from pathlib import Path
import av
assert Path.cwd()==Path(__file__).resolve().parent
sys.argv.append('连读')
import 留拍 as edit
def clock(f):
    return edit.stamp(f*40)
def fnum(t):
    h,m,s,ms=map(int,re.split('[:,]',t))
    return round(((h*60+m)*60+s+ms/1000)*25)
with open('备剪表.tsv',encoding='utf-8-sig') as f:
    data=list(csv.DictReader(f,delimiter='\t'))
rows=[]
for r in data:
    a,b=map(fnum,[r['成片入'],r['成片出']])
    assert not any(a<p<b for p in edit.extra)
    start=edit.shifted(a)
    end=edit.shifted(b)
    rows.append([r['场'],r['段'],clock(start),clock(end),r['原集'] if r['原入'] else '',r['原入'],r['原出'],r['画面'],edit.extra.get(b,0)])
rows.append(['沈一石的账','尾',clock(end),clock(edit.N),3,'00:18:13,800','00:18:19,600','预告，织机声另取E03 14:22起6.6秒',0])
assert all(x[3]==y[2] for x,y in zip(rows,rows[1:]))
assert sum(r[-1] for r in rows)==sum(edit.extra.values())==176
with open('连读版逐镜索引.tsv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,delimiter='\t')
    w.writerow('场 段 入 出 原集 原入 原出 画面 额外留帧'.split())
    w.writerows(rows)
with av.open(str(edit.out)) as f:
    v=f.streams.video[0];a=f.streams.audio[0]
    assert v.frames==edit.N==20046 and v.average_rate==25 and abs(float(a.time_base*a.duration)-801.84)<.04
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
paths=[edit.out,Path('第四回_两家父子.png'),Path('连读版.srt'),Path('连读版逐镜索引.tsv'),Path('时间线.json')]
for i in range(1,35):
    p=Path(f'白桦{i:02}.wav')
    with wave.open(str(p)) as w:assert w.getnframes()>0
    assert json.loads(p.with_suffix('.json').read_text('utf8'))[3]
    paths.extend([p,p.with_suffix('.json'),p.with_suffix('.sha256')])
Path('发布归档.sha256').write_text(''.join(f'{digest(p)}  {p}\n' for p in paths),'utf8')
print(len(rows),len(paths),rows[-1],digest(edit.out))
