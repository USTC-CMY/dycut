from 时间线 import *
from PIL import Image,ImageDraw,ImageFont,ImageOps
import av,functools
E=json.loads(Path('时间线.json').read_text('utf8'))
for _,n,_,_,vs,_ in E:
 if n==42:vs[-1][1]=561
 if n==42:
  vs[-1][2]-=59
  vs.append([2,568,59])
 if n==36:vs[1][1]=540
 if n==37:vs[1][1]=529
 if n==3:vs[1][1]=272
 if n==25:vs[1][1]=192
 if n==40:vs[-1][1]=557
Path('剪辑决策.json').write_text(json.dumps(E,ensure_ascii=False),encoding='utf8')
total=sum(e[3] for e in E)
src={i:np.memmap(f'{i}.yuv',dtype='uint8',mode='r').reshape(-1,810,1080) for i in (1,2,3)}
def rgb(i,t):
 return av.VideoFrame.from_ndarray(np.array(src[i][round((t-starts[i])*25)]),format='yuv420p').to_image()
if '图' in sys.argv:
 board=Image.new('RGB',(900,660))
 for j,(i,t) in enumerate([(1,398),(1,389),(1,404),(1,430),(1,352),(1,299),(1,500),(1,511),(1,525),(1,545),(1,171),(1,190),(2,451),(2,555),(2,565),(2,570),(2,135),(3,2174)]):
  board.paste(rgb(i,t).resize((220,108)),(j%4*225,j//4*110))
 board.save('图.jpg',quality=95);quit()
cream='#f9edd2';gold='#e6bd77';dim='#a5b8af';red='#ac4230'
kai='STKAITI.TTF';bold='msyhbd.ttc'
@functools.lru_cache(None)
def font(size,face):
 return ImageFont.truetype('C:/Windows/Fonts/'+face,size)
def txt(d,x,y,t,size,col=cream,face='msyh.ttc',anchor='mm',maxw=920):
 while d.textlength(t,font=font(size,face))>maxw:size-=1
 d.text((x,y),t,fill=col,font=font(size,face),anchor=anchor)
def yuv(pic):
 return av.VideoFrame.from_image(pic).reformat(format='yuv420p').to_ndarray()
def paste(dst,y,a):
 h=len(a)*2//3
 dst[y:y+h]=a[:h]
 for k in (0,1):
  off=1920+480*k+y//4
  dst[off:off+h//4]=a[h+k*h//4:h+(k+1)*h//4]
def med(i,t,x,y,r,sz):
 pic=rgb(i,t).crop((x-r,y-r,x+r,y+r)).resize((sz,sz),Image.Resampling.LANCZOS).convert('RGBA')
 m=Image.new('L',pic.size);d=ImageDraw.Draw(m);d.ellipse((0,0,sz-1,sz-1),fill=255);pic.putalpha(m)
 return pic
avatar=Image.open('../说书人/说书人_卡通主头像.png').convert('RGBA');avatar.thumbnail((144,144))
title=['往哪儿退？','谁去报喜','陈洪替谁说话','两件差事','今儿元宵','干爹能替谁做主','退到谁跟前']
loc=['议事后   /   司礼监','议事前   /   宫中报雪','议事前   /   司礼监门外','御前议事   /   周案与皇孙','散会后   /   司礼监门外','散会后   /   司礼监值房','散会后   /   司礼监值房']
labels=['三思','报喜','交锋','领命','元宵','训子','去处']
rng=np.random.default_rng(11)
yy,xx=np.mgrid[:1920,:1080]
v=1.1-.38*xx/1080-.16*np.cos(yy/400)+rng.normal(0,.033,xx.shape)
base=Image.fromarray((v[:,:,None]*[17,39,40]).astype('uint8'))
del xx,yy,v
d=ImageDraw.Draw(base)
for j in range(4):
 pts=[(x,1535+j*16+int(32*math.sin(x/110+j*.9)+10*math.sin(x/39))) for x in range(1080)]
 d.line(pts,fill='#29413e',width=2)
for r in range(106,153,9):d.arc((899-r,307-r,899+r,307+r),190,411,fill='#39504a',width=2)
d.line((64,225,950,225),fill='#697264',width=2)
d.rounded_rectangle((65,121,205,187),radius=5,fill=red)
txt(d,135,154,'第二回',35,cream,kai)
txt(d,242,155,'大 明 王 朝  1 5 6 6',33,gold,'msyh.ttc','lm')
txt(d,933,155,'说书人',36,dim,kai,'rm')
for y in (508,1062):d.line((0,y,1080,y),fill='#bd985f',width=2)
def header(ch,n):
 pic=base.copy();d=ImageDraw.Draw(pic)
 txt(d,62,322,'做官要三思' if n==-1 else title[ch],88,cream,kai,'lm')
 sub=loc[ch] if n!=3 else '几个时辰前   /   御前议事之前'
 if n in [24,25,26]:sub='散会后   /   司礼监值房'
 txt(d,70,436,sub,34,dim,'msyh.ttc','lm')
 for k,name in enumerate(labels):
  txt(d,114+k*128,1658,name,31,gold if k==ch else dim,bold if k==ch else 'msyh.ttc')
  d.rectangle((54+128*k,1588,173+128*k,1593),fill='#55615b')
 if n>0:pic.paste(avatar,(53,1105),avatar)
 else:
  d.rounded_rectangle((68,1143,193,1201),radius=6,outline=gold,width=2)
  txt(d,130,1172,'原声',30,gold)
 return pic
def caption_image(pic,s,n):
 b=pic.crop((0,1080,1080,1264))
 txt(ImageDraw.Draw(b),217,92,s,53,cream if n>0 else gold,bold,'lm',707)
 return yuv(b)
lf=med(1,398,415,205,193,154);fb=med(1,299,483,215,189,154);hj=med(3,2174,612,153,146,154)
def node(im,d,x,y,face,name):
 im.paste(face,(x-77,y-77),face)
 d.ellipse((x-79,y-79,x+79,y+79),outline=gold,width=3)
 d.rounded_rectangle((x-72,y+55,x+72,y+101),radius=6,fill=red)
 txt(d,x,y+77,name,29,cream,kai)
def panel(pic,n,p):
 im=pic.crop((0,1264,1080,1544));d=ImageDraw.Draw(im)
 if n in (-1,-18,30,31,41):
  for j,(a,b) in enumerate(zip('危退变',['看清处境','避开锋芒','另寻出路'])):
   if p<[0,.38,.72][j] and n in (-18,30):continue
   x=204+290*j
   d.ellipse((x-70,28,x+70,168),outline=gold,width=2)
   txt(d,x,97,'思'+a,58,gold,kai)
   if n!=-1:txt(d,x,211,b,33)
 elif n in (8,9,11,13):
  node(im,d,150,119,lf,'吕芳')
  node(im,d,840,119,fb,'冯保')
  d.rounded_rectangle((280,34,699,232),radius=19,outline=gold,width=2)
  txt(d,490,81,'陈洪口中的「我们」',38,gold,kai)
  for j in range(4):
   x=351+j*92
   if n!=8 or p>.13*j:
    d.ellipse((x-18,125,x+18,161),fill=gold if not j else dim)
    d.rounded_rectangle((x-29,163,x+29,199),radius=15,fill=gold if not j else dim)
  d.line((229,114,280,114),fill=gold,width=3)
  d.line((699,114,761,114),fill=red,width=5)
 elif n in [16,17,18,19,36,-20]:
  node(im,d,144,124,lf,'吕芳')
  for i,(a,b) in enumerate([('查掌刑人','冯保'),('派人入府','冯保 · 皇孙大伴' if n==36 or n==-20 and p>.5 else '人选未明')]):
   if i and n in (16,17):continue
   y=70+125*i
   d.line([(223,125),(270,125),(270,y),(320,y)],fill=gold,width=3)
   txt(d,443,y,a,40,gold,kai)
   d.line((556,y,620,y),fill=dim,width=3)
   d.polygon([(620,y-7),(633,y),(620,y+7)],fill=dim)
   txt(d,791,y,b,36,cream)
 elif n==5:
  for j in range(3):
   x=115+84*j;y=119+int(6*math.sin(p*18+j))
   d.ellipse((x-32,y-32,x+32,y+32),fill='#e4b08b')
   d.rounded_rectangle((x-36,y-44,x+36,y-8),8,fill='#111517',outline=dim)
   for a in [-11,11]:d.ellipse((x+a-3,y,x+a+3,y+6),fill='black')
   d.arc((x-10,y+14,x+11,y+34),190,350,fill=red,width=3)
   d.polygon([(x-23,y+26),(x+23,y+26),(x+39,y+83),(x-38,y+83)],fill='#765473')
  txt(d,215,32,'谁也不许喊！',36,gold,kai)
  x=int(415+min(p*1.35,1)*378)
  d.line((337,55,337,218),fill=red,width=7)
  for j in range(3):d.line((x-82-50*j,90+31*j,x-81,90+31*j),fill=dim,width=2)
  node(im,d,x,120+int(math.sin(p*45)*9),fb,'冯保')
  txt(d,840,36,'报喜',32,gold,kai)
 elif n in [33,34,35,37,38,39,40,42,6,14,15,21,22,27]:
  node(im,d,174,114,lf,'吕芳');node(im,d,830,114,fb,'冯保')
  text={33:'明日见裕王',34:'将来见皇帝',35:'让裕王重新认识他',37:'照料皇孙',38:'替干爹',39:'干爹还得靠你',40:'一份托付',42:'干爹先信了他',6:'咱们去   ·   我去',14:'当众惩戒',15:'独跪雪中',21:'留下当值',22:'我来吧',27:'我不计较你'}[n]
  d.line((282,164,720,164),fill='#87765b',width=2)
  txt(d,502,112,text,43,gold,kai)
 return yuv(im)
def render(test=False):
 if not test:
  proc=sp.Popen([F,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1080x1920','-r','25','-i','-','-i','混音.wav','-af','loudnorm=I=-16:TP=-1.7:LRA=9','-ar','48000','-c:a','aac','-b:a','160k','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','第二回_做官要三思_白桦版.mp4'],stdin=sp.PIPE)
 picks=[-1,5,9,15,19,20,25,-18,36,42]
 board=Image.new('RGB',(1350,960))
 for ch,n,pos,count,vs,cap in E:
  if test and n not in picks:continue
  basepic=header(ch,n)
  a=yuv(basepic)
  chunks=[(round(l*25),round(r*25),caption_image(basepic,s,n)) for l,r,s in cap]
  blank=caption_image(basepic,'',n)
  j=0
  for i,t,length in vs:
   shift=round((t-starts[i])*25)
   for u in range(length):
    p=j/count
    if test and j!=int(count*.61):j+=1;continue
    if test or j==0 or (n in (5,8,-18,30,-20) and j%3==0):paste(a,1264,panel(basepic,n,p))
    paste(a,516,src[i][shift+u])
    if test or any(j==l or j==r for l,r,_ in chunks):
     paste(a,1080,next((b for l,r,b in chunks if l<=j<r),blank))
    for g in range(ch+1):
     w=120 if g<ch else int(120*(pos+j-min(e[2] for e in E if e[0]==ch))/sum(e[3] for e in E if e[0]==ch))
     a[1588:1594,54+g*128:54+g*128+w]=208
    if pos+j>=total-22:
     frac=(total-pos-j)/22
     a[:1920]=a[:1920]*frac+16*(1-frac);a[1920:]=a[1920:]*frac+128*(1-frac)
    if test:
     k=picks.index(n);board.paste(av.VideoFrame.from_ndarray(a,format='yuv420p').to_image().resize((270,480)),(k%5*270,k//5*480))
    else:proc.stdin.write(a.data)
    j+=1
  assert j==count
  print(n,pos+count,flush=True)
 if test:board.save('预览.jpg',quality=91)
 else:proc.stdin.close();assert proc.wait()==0
render('预览' in sys.argv)

