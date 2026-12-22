"""从本机高清第三集抽取候选镜头，不输出声音。"""
from pathlib import Path
from PIL import Image, ImageDraw
import av,csv
root=Path(__file__).resolve().parent
src,=root.parent.parent.glob('*1566*S01E03*.mkv')
marks=[918,968,996,1033,1069,1085,1097,1102,1116,1127,1152,1212,1255,1287,1305,1310,1324,1329,1368,1390,1404,1421,1437,1453]
def tc(t):return f'{int(t//60):02}:{t%60:05.2f}'
sheet=Image.new('RGB',(1200,8*230),'#102229')
d=ImageDraw.Draw(sheet)
with av.open(str(src)) as f:
    v=f.streams.video[0];v.codec_context.thread_type='AUTO'
    print(v.codec_context.width,v.codec_context.height,v.average_rate)
    for j,t in enumerate(marks):
        f.seek(t*1000000)
        z=next(a for a in f.decode(v) if a.time>=t-.001)
        assert abs(z.time-t)<.05
        x,y=j%3*400,j//3*230
        sheet.paste(z.reformat(400,200,'rgb24').to_image(),(x,y))
        d.text((x+10,y+206),'E03   '+tc(z.time),fill='#f2cf93')
sheet.save(root/'素材/第五回_E03_账与参.jpg',quality=92)
sheet.thumbnail((720,1200));sheet.save(root.parent/'本地复盘/第五回选镜.jpg')
with av.open(str(src)) as f, (root/'素材/第五回_E03_核词.tsv').open('w',encoding='utf-8-sig',newline='') as o:
    s=f.streams.subtitles[0];f.seek(860000000)
    w=csv.writer(o,delimiter='\t');w.writerow(['入','出','剧版内嵌字幕原样，非听校'])
    for p in f.demux(s):
        if p.pts is None:continue
        t=float(p.pts*s.time_base)
        if t>1461:break
        if t>=874:w.writerow([tc(t),tc(t+float(p.duration*s.time_base)),bytes(p).decode()])
