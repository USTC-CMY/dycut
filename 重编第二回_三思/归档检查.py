"""离线重建修订版镜头表及文件指纹。默认校验，首次归档用 --生成。"""
from pathlib import Path
import csv, json, re, hashlib, sys, io, wave, ast
from PIL import Image
import av

base = Path(__file__).resolve().parent
def read(name):
    return (base / name).read_text(encoding="utf-8-sig")

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def output(name, data):
    if sys.argv[1:] == ["--生成"]:
        (base / name).write_text(data, encoding="utf8", newline="\n")
    check(read(name) == data, name + " 与当前材料不一致")

events = json.loads(read("剪辑决策.json"))
cuts = next(ast.literal_eval(x.value) for x in ast.parse(read("简版修订.py")).body
            if isinstance(x, ast.Assign) and getattr(x.targets[0], "id", "") == "cut")
def new(f):
    return f - sum(max(0, min(f,b)-a) for a,b in cuts)

def tc(f):
    return f"{f//1500:02}:{f//25%60:02}.{f%25*40:03}"

def frame(s):
    h,m,sec,ms = map(int,re.split("[:,]",s))
    check(ms % 40 == 0, s)
    return ((h*60+m)*60+sec)*25+ms//40

subs = []
for block in read("修订版.srt").strip().split("\n\n"):
    i,t,*words = block.splitlines()
    a,b = map(frame,t.split(" --> "))
    check(int(i)==len(subs)+1 and 0<=a<b<=19925 and (not subs or a>=subs[-1][1]), block)
    subs.append((a,b,"".join(words)))
check(len(subs)==299, "字幕数")
check([n for _,n,*_ in events if n>0]==list(range(1,43)), "配音序号")
check([n for _,n,*_ in events if n<0]==list(range(-1,-22,-1)), "原声序号")
chapters = re.findall(r"^## \d+\s+(.+)$",read("../混剪库/第二回_吕芳_完整审稿02.md"),re.M)
table = io.StringIO()
w = csv.writer(table, delimiter="|", lineterminator="\n")
w.writerow(["章节","声音","成片入","成片出","集","原片入","原片出","帧数","相交字幕"])
pos = total = voice = 0
for ch,n,start,dur,shots,_ in events:
    check(pos==start and sum(x[2] for x in shots)==dur, str(n))
    for src,t,length in shots:
        end = pos+length
        for a,b in cuts:
            check(a<b, "剪口顺序")
        edges = sorted({pos,end}|{k for pair in cuts for k in pair if pos<k<end})
        for l,r in zip(edges,edges[1:]):
            a,b = new(l),new(r)
            if a==b:
                continue
            check(a==total and b-a==r-l, "剪口")
            src_in = round(t*25)+l-pos
            text = " / ".join(s for x,y,s in subs if x<b and y>a)
            w.writerow([chapters[ch],f"白桦{n:02}" if n>0 else f"原声{-n:02}",tc(a),tc(b),
                        "E02" if src==2 else "E01",tc(src_in),tc(src_in+r-l),r-l,text])
            total=b
            if n>0:
                voice+=r-l
        pos=end
check(total==19925, "帧数")
video="第二回_做官要三思_修订版.mp4"
with av.open(str(base/video)) as c:
    v=c.streams.video[0]
    check((v.codec_context.width,v.codec_context.height,v.frames,v.average_rate)==(1080,1920,total,25) and len(c.streams.audio)==1, video)
    check(abs(c.duration/1e6-total/25)<0.1,"时长")
files=[video,"报喜_26秒.mp4"]
for orient,size in [("竖",(1086,1448)),("横",(1448,1086))]:
    f=f"第二回_精装{orient}封面.png"
    with Image.open(base/f) as im:
        check(im.size==size,f)
        im.verify()
    files.append(f)
for i in range(1,43):
    f=f"白桦{i:02}.wav"
    with wave.open(str(base/f)) as audio:
        check(audio.getnchannels()==1 and audio.getnframes()>audio.getframerate(),f)
    files.append(f)
hashes=[]
for f in files:
    with (base/f).open("rb") as fp:
        hashes.append(hashlib.file_digest(fp,"sha256").hexdigest()+"  "+f+"\n")
output("修订镜头索引.psv",table.getvalue())
output("交付与分轨.sha256","".join(hashes))
print(f"OK frames={total} shots={len(table.getvalue().splitlines())-1} voice={voice/25:.2f}s original={(total-voice)/25:.2f}s subs={len(subs)} hashes={len(hashes)}")
