"""第四回第04段 • 独立视觉样片，运行时只读剧集视频流。"""
from PIL import Image as I, ImageDraw as D, ImageFilter as F, ImageFont as T, ImageEnhance as E
from pathlib import Path
from functools import lru_cache
import math as m, numpy as np, av, subprocess, imageio_ffmpeg,sys
P=Path(__file__).resolve().parent
W,H=1080,1920
gold='#ebc88a'; silk='#fff0cb'; jade='#92dacc'; ink='#0b2124'
def sat(n):return min(1,max(0,n))
def ease(x):
    x=sat(x);return x*x*(3-2*x)
def put(im,a,x,y,k=1):
    if k<=0:return
    mask=a.getchannel('A')
    if k<1:mask=mask.point(lambda z:int(z*k))
    im.paste(a,(int(x-a.width/2),int(y-a.height/2)),mask)
@lru_cache(None)
def font(n,f):
    return T.truetype('C:/Windows/Fonts/'+['STZHONGS.TTF','STXINGKA.TTF','msyhbd.ttc','simkai.ttf'][f],n)
def txt(im,x,y,s,n,col=silk,f=0,w=0):
    D.Draw(im).text((x,y),s,fill=col,font=font(n,f),anchor='mm',stroke_width=w,stroke_fill='#071717')
def sheet(w,h):return I.new('RGBA',(w,h))
def frame(ep,at):
    c=av.open(str(next(P.parent.parent.glob('*S01E0%d*.mkv'%ep))))
    v=c.streams.video[0];v.codec_context.thread_type='AUTO';c.seek(int(at*1e6))
    for a in c.decode(v):
        if a.time>=at-0.001:yield a
def portrait(t,coords,x):
    src=next(frame(3,t)).to_image()
    mask=I.new('L',src.size)
    D.Draw(mask).polygon([(int(a*3.84),int(b*3.84)) for a,b in coords],255)
    src=E.Brightness(src).enhance(1.16)
    src.putalpha(mask.filter(F.GaussianBlur(3)))
    return src.crop((int((x-320)*3.84),0,int((x+320)*3.84),1920)).resize((426,333),I.Resampling.LANCZOS)
tan=portrait(622,[(323,500),(356,372),(404,332),(474,302),(491,298),(497,269),(514,260),(511,247),(493,235),(481,212),(367,237),(355,221),(354,174),(369,162),(477,148),(488,107),(499,51),(518,19),(541,7),(572,8),(597,20),(616,43),(626,96),(647,125),(704,119),(718,130),(720,180),(708,190),(643,201),(643,244),(625,294),(681,312),(724,340),(748,393),(852,500)],553)
hu=portrait(652,[(49,500),(158,371),(229,330),(322,300),(350,272),(336,217),(334,168),(345,92),(369,60),(361,48),(380,41),(420,32),(433,24),(470,29),(493,54),(538,67),(536,71),(507,67),(524,110),(526,169),(517,216),(496,241),(480,256),(484,307),(574,332),(654,374),(683,463),(711,500)],424)
rng=np.random.default_rng(72)
Y,X=np.ogrid[:H,:W]
v=np.clip(1.0-((X-410)/880)**2-((Y-770)/1190)**2,0,1)
r=np.hypot(X-541,Y-614)
noise=rng.normal(0,3.4,(H,W))+rng.normal(0,1,(H,1))+rng.normal(0,1,(1,W))
for sc in [30,130,270]:
    noise+=np.array(I.fromarray(rng.normal(0,2.0,(H//sc,W//sc)).astype('f')).resize((W,H),I.Resampling.BICUBIC))
rgb=np.array([6,15,20])+v[:,:,None]*[23,52,53]+np.exp(-r[:,:,None]/220)*[73,50,16]+noise[:,:,None]
bg=I.fromarray(np.clip(rgb,0,255).astype('uint8'))
d=D.Draw(bg,'RGBA')
for j in range(4):
    rr=176+j*8
    d.ellipse((540-rr,574-rr,540+rr,574+rr),outline=(252,199,115,160 if j==0 else 55),width=2)
sun=I.fromarray(np.clip([233,179,100]+noise[398:750,364:716,None]*1.5,0,255).astype('uint8'))
mask=I.new('L',sun.size);D.Draw(mask).ellipse((0,0,351,351),195);bg.paste(sun,(364,398),mask)
for j in range(7):
    off=480+129*j
    edge=rng.normal(10,58,13);edge[5:8]+=102
    ys=np.interp(np.arange(W),np.linspace(0,W,13),edge)+off
    for f in (7,18,42,160,460):
        ys+=np.interp(np.arange(W),np.linspace(0,W,f),rng.normal(0,109/f**.54,f))
    ys=np.maximum(ys,365)
    pts=list(enumerate(map(int,ys)))
    d.polygon(pts+[(W,H),(0,H)],(5,24,29,100+j*19))
    for z in range(32):
        d.line([(x,y+z*4+int(z*2*m.sin(x/97+z/27))) for x,y in pts[::3]],(205,181,117,135 if z==0 else max(4,32-z)),1)
    for k in range(1250):
        x=int(rng.uniform(0,W));y=int(ys[x]+rng.exponential(21));d.point((x,y),(248,198,117,90))
for j in range(650):
    y=int(rng.uniform(740,1460));x=int(rng.normal(540,85+(y-740)*.18));d.line((x,y,x+rng.integers(3,62),y),(191,173,114,int(rng.uniform(11,63))))
for y in range(1190,H):d.line((0,y,W,y),(3,13,18,int(235*sat((y-1190)/370))))
for i in (42,51):
    d.rectangle((i,i,W-i,H-i),outline=(225,190,122,86 if i==42 else 43),width=2)
for x,y in [(42,42),(1038,42),(42,1878),(1038,1878)]:
    sx=1 if x<500 else -1;sy=1 if y<800 else -1
    d.line([(x+a*sx,y+b*sy) for a,b in [(0,103),(0,39),(56,39),(56,56),(39,56),(39,0),(103,0)]],gold,3)
for x in [260,820]:d.line((x-94,151,x+94,151),'#967847',2)
txt(bg,540,150,'大 明 王 朝    ·    第 四 回',29,gold)
txt(bg,540,257,'一 疏 一 书',90,silk,1)
txt(bg,540,347,'浙 江     入     京',31,gold)
def gate():
    a=sheet(378,202);d=D.Draw(a)
    for j in range(3):
        w=156-12*j;d.rectangle((189-w,188-7*j,189+w,194-7*j),fill='#233033',outline='#b79a62',width=2)
    for jj,(y,w) in enumerate([(80,105),(133,164)]):
        d.rectangle((189-w+29,y-12,189+w-29,y+38),fill='#321f1b',outline=gold,width=2)
        for x in range(189-w+35,189+w-27,18):
            d.line((x,y,x,y+38),'#ab6647',5)
            for k in range(3):d.line((x+5,y+10+k*8,x+12,y+10+k*8),'#d5a863',1)
        d.rectangle((166,y,212,y+38),fill=ink,outline=gold)
        pts=[(189+i,y-20*(abs(i)/w)**5) for i in range(-w,w+1)]
        d.polygon([(x,int(z)) for x,z in pts]+[(189+w//3,y-44),(189-w//3,y-44)],fill='#102429')
        for x,z in pts[::6]:d.line((189+(x-189)*.33,y-44,x,z),'#947749',1)
        d.line(pts,gold,4)
        d.line([(x,z-6) for x,z in pts],gold,1)
        for s in (-1,1):
            d.line([(189,y-44),(189+s*(w//3),y-44),(189+s*(w//3+12),y-53)],gold,4)
            d.ellipse((189+s*w-3,y-26,189+s*w+3,y-20),fill=gold)
    return a
palace=gate()
def bust(pic,name,title):
    a=sheet(438,468);d=D.Draw(a)
    for rad in (161,168,176):
        d.ellipse((219-rad,201-rad,219+rad,201+rad),fill='#765e40' if rad==161 else None,outline=gold if rad!=176 else '#706443',width=2)
    for j in range(175):
        b=2*m.pi*j/175
        d.line([(219+k*m.cos(b),201+k*m.sin(b)) for k in (168,175)],gold,1)
    put(a,pic,219,193)
    d.polygon([(83,336),(355,336),(369,353),(355,403),(83,403),(69,353)],fill='#11282b',outline=gold,width=2)
    txt(a,219,367,name,54,silk,3)
    txt(a,219,434,title,29,gold)
    return a
busts=[bust(tan,'谭 纶','裕 王 心 腹'),bust(hu,'胡宗宪','浙 江 总 督')]
def note(j):
    a=sheet(164,122);d=D.Draw(a)
    d.rectangle((13,20,156,112),fill='#050e12')
    if j:
        for n in [2,1,0]:
            d.rectangle((9-n*3,12+n*4,151-n*3,100+n*4),fill='#a73d2a',outline='#ffce83',width=2)
        txt(a,80,55,'奏 疏',33,silk,3)
    else:
        d.rectangle((6,15,150,104),fill='#f8dfaa',outline=gold,width=3)
        d.line([(7,16),(78,65),(150,16)],'#ad8250',2)
        d.ellipse((65,51,91,77),fill='#a93c28',outline=gold)
    return a
letters=[note(0),note(1)]
cues=[(0,'严世蕃起这个疑心'),(1.65,'还有个缘故'),(2.85,'裕王身边的谭纶'),(4.44,'跟胡宗宪是老交情'),(6.43,'偏巧这阵子就到了浙江'),(8.69,'胡宗宪的奏疏到了严家'),(11.57,'谭纶的信也送到了裕王府'),(14.38,'你听裕王的老师张居正'),(16.59,'看完信头一句夸的是谁'),(19,'谭纶是国士'),(20.6,'居然能从铁板一块的浙江'),(22.87,'说动胡宗宪上这道奏疏'),(26,'大事尚可为')]
specks=[(rng.uniform(76,990),rng.uniform(400,1400),rng.uniform(2,13)) for _ in range(60)]
def graph(t):
    im=bg.copy();d=D.Draw(im,'RGBA')
    for x,y,v in specks:
        y=y-4*t*v/8;x=x+8*m.sin(t+v)
        d.ellipse((x,y,x+3,y+3),(252,213,151,int(85+75*m.sin(t*v/5))))
    for j,x in enumerate([288,762]):
        p=ease((t-[2.46,4.12][j])/.82)
        put(im,busts[j],x,632+48*(1-p),p)
    if t>5:
        a=ease((t-5)/.9)
        d.line((452,600,452+146*a,600),'#62321c',3)
        if a>.55:
            d.rounded_rectangle((462,572,588,628),6,'#963522',gold,2)
            txt(im,525,600,'老交情',34,silk,3)
    for j,x in enumerate([288,762]):
        u=t-[11.57,8.69][j];p=ease(u/2.15)
        if j:p=.5*ease(u/.88)+.5*ease((u-1.27)/.88)
        col=[jade,gold][j]
        a=ease((t-6.42-j*.25)/1.1)
        put(im,palace,x,1256+24*(1-a),a*(1 if u>0 else .55))
        if t>7+j*.2:
            txt(im,x,1390,['裕王府','严 府'][j],52,col if u>0 else '#b0ac98',0,1)
        if u<0:continue
        side=1-2*j
        path=[(x+side*63*m.sin(k/100*m.pi*2),870+k*3.35) for k in range(101)]
        d.line(path,(*([149,225,212] if j==0 else [234,193,124]),60),3)
        d.line(path[:int(p*100)+1],col,5)
        if u>.24:txt(im,x-119*side,962,['私信','奏疏'][j],35,col,3,1)
        if j and p>.24:
            txt(im,x-137,1056,'内阁',38,gold,0,1);txt(im,x-137,1100,'徐阶转送',26,silk)
            d.line((x-77,1055,x,1040),gold,2)
        px,py=path[round(p*100)]
        scale=.52+.38*m.sin(p*m.pi)
        let=letters[j].resize((round(164*scale),round(122*scale)),I.Resampling.LANCZOS).rotate(-side*9*m.sin(p*2*m.pi),I.Resampling.BICUBIC,expand=True)
        put(im,let,px,py,ease(u/.25)*(1-ease((u-2.08)/.35)))
        if u>2.1:
            d.ellipse((x-7,1199,x+7,1213),col)
    push=ease((t-14.38)/2.22)
    if push:
        d.rectangle((0,0,W,1470),(3,14,17,int(218*push)))
        paper=sheet(840,516);pen=D.Draw(paper)
        pen.rectangle((14,10,825,505),fill='#eddbb9',outline='#b79156',width=5)
        pen.rectangle((28,24,811,490),outline='#bb8449',width=2)
        for y in range(44,490,6):pen.line((33,y,806,y),'#ead7b4')
        txt(paper,420,191,'裕 王 府',90,ink,1)
        txt(paper,420,330,'谭 纶   寄',54,'#73432d',3)
        pen.rectangle((622,293,710,376),outline='#a6482d',width=4)
        txt(paper,666,332,'缄',58,'#a6482d',3)
        k=.1+.95*push
        put(im,paper.resize((int(840*k),int(516*k)),I.Resampling.LANCZOS).rotate(8+23*push,I.Resampling.BICUBIC,expand=True),288+248*push,1240-355*push,ease(push*3))
    return im
def caption(im,t):
    d=D.Draw(im,'RGBA')
    line=[s for v,s in cues if v<=t][-1]
    txt(im,540,1560,line,57,'#fff4db',2,2)
    for i,word in enumerate(['退路','两封信','布局','诉苦','回批','归田']):
        x=108+i*145
        d.line((x,1730,x+130,1730),'#596060',4)
        if i==1:d.line((x,1730,x+130*min(t/19,1),1730),gold,5)
        txt(im,x+65,1785,word,30,gold if i==1 else '#a1aba6')
    return im
def cut(src,mid,label):
    im=bg.copy()
    im.paste(src.crop((mid-882,0,mid+882,1920)).resize((1080,1176),I.Resampling.LANCZOS),(0,280))
    d=D.Draw(im);d.rectangle((0,0,W,279),fill='#09191c');txt(im,540,159,'一纸奏疏  ·  两家父子  ·  九县生民',41,gold)
    d.line((0,1456,W,1456),gold,3)
    txt(im,220,1365,label,48,silk,0,2)
    return im
if __name__=='__main__':
    if 'test' in sys.argv:
        caption(graph(12.64),12.64).resize((540,960)).save(P/'校样.jpg',quality=95)
        sys.exit()
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    out=P/'一纸奏疏_两路入京_无声样片02.mp4'
    proc=subprocess.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','25','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-threads','5','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
    start=frame(2,2047.8);end=frame(2,2199.72)
    if 'reuse' in sys.argv:
        cache=av.open(str(P/'一纸奏疏_两路入京_无声样片01.mp4'))
        cache.streams.video[0].codec_context.thread_type='AUTO'
        old=cache.decode(video=0)
    for i in range(682):
        t=i/25
        if 'reuse' in sys.argv:
            old_frame=next(old)
            if not 415<=i<454:
                proc.stdin.write(old_frame.to_ndarray(format='rgb24').tobytes())
                continue
        if t<2.84:im=cut(next(start).to_image(),1660,'严世蕃')
        elif t<16.6:im=graph(t)
        else:
            if t<19:
                if i==415:lead=frame(2,2197.32)
                src=next(lead)
            else:src=next(end)
            im=cut(src.to_image(),1920 if i<454 else int(2400+210*ease((t-16.6)/3)),'' if i<454 else '张居正')
        caption(im,t)
        proc.stdin.write(im.tobytes())
    proc.stdin.close()
    assert proc.wait()==0

