from 时间线 import *
from PIL import Image,ImageDraw,ImageFont,ImageOps
import av,functools
E=json.loads(Path('时间线.json').read_text('utf8'))
total=sum(e[3] for e in E)
src={}
def frame(i,k):
 import time
 if i not in src or len(src[i])<=k:
  p=Path(f'{i}.yuv')
  while p.stat().st_size//874800<=k:time.sleep(2)
  src[i]=np.memmap(p,dtype='uint8',mode='r',shape=(p.stat().st_size//874800,810,1080))
 return src[i][k]
def rgb(i,t):
 return av.VideoFrame.from_ndarray(np.array(frame(i,round((t-starts[i])*25))),format='yuv420p').to_image()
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
title=['谁替百姓答应了？','当兵的吃谁的粮','马知府没走','谁在拆谁的台','胡宗宪的两难','再跑一趟']
loc=['淳安田头   /   改稻为桑','淳安田头   /   撤兵','淳安田头   /   以命相陪','杭州   /   总督衙门','后堂   /   调兵与调粮','后堂   /   放人放水']
labels=['踏苗','皇粮','赌命','问责','粮账','放水']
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
txt(d,135,154,'第三回',35,cream,kai)
txt(d,242,155,'大 明 王 朝  1 5 6 6',33,gold,'msyh.ttc','lm')
txt(d,933,155,'说书人',36,dim,kai,'rm')
for y in (508,1062):d.line((0,y,1080,y),fill='#bd985f',width=2)
def header(ch,n):
 pic=base.copy();d=ImageDraw.Draw(pic)
 txt(d,62,322,'上利国家，下利你们' if n==-1 else '全浙江的人死绝了也得改' if n==-2 else title[ch],88,cream,kai,'lm')
 sub={-1:'浙江淳安   /   杭州知府马宁远',-2:'稍后   /   仍是这位马知府',1:'回到踏苗之前   /   浙江淳安',-4:'回看第一回   /   御前议事',-29:'回看第一回   /   严嵩答天子',37:'原著补叙   /   第三章',38:'原著补叙   /   三年之议',39:'原著补叙   /   师生与故交',40:'回到当日   /   总督衙门',-32:'杭州   /   总督衙门'}.get(n,loc[ch])
 txt(d,70,436,sub,34,dim,'msyh.ttc','lm')
 for k,name in enumerate(labels):
  txt(d,128+k*150,1658,name,31,gold if k==ch else dim,bold if k==ch else 'msyh.ttc')
  d.rectangle((58+150*k,1588,199+150*k,1593),fill='#55615b')
 if n>0:pic.paste(avatar,(53,1105),avatar)
 else:
  d.rounded_rectangle((68,1143,193,1201),radius=6,outline=gold,width=2)
  txt(d,130,1172,'原声',30,gold)
 return pic
def caption_image(pic,s,n):
 b=pic.crop((0,1080,1080,1264))
 txt(ImageDraw.Draw(b),217,92,s,53,cream if n>0 else gold,bold,'lm',707)
 return yuv(b)
def node(im,d,x,y,face,name):
 im.paste(face,(x-77,y-77),face)
 d.ellipse((x-79,y-79,x+79,y+79),outline=gold,width=3)
 d.rounded_rectangle((x-72,y+55,x+72,y+101),radius=6,fill=red)
 txt(d,x,y+77,name,29,cream,kai)
faces={'马宁远':(2,962,464,211,190),'戚继光':(2,1179,545,216,203),'齐大柱':(2,944,540,181,180),'严嵩':(1,2456,510,213,200),'嘉靖':(1,2464,605,201,196),'杨金水':(2,1430,472,190,180)}
@functools.lru_cache(None)
def face(name):return med(*faces[name],154)
def panel(pic,n,p):
 im=pic.crop((0,1264,1080,1544));d=ImageDraw.Draw(im)
 if n in (10,11):
  d.rounded_rectangle((74,4,923,268),radius=8,fill='#e9d9b6')
  d.rectangle((84,13,913,259),outline='#997c50',width=2)
  txt(d,493,47,'诗 经   ·   小 雅   ·   北 山',29,'#8d3926',kai)
  for i,s in enumerate(['溥天之下，莫非王土。','率土之滨，莫非王臣。','大夫不均，我从事独贤。']):
   txt(d,500,102+61*i,s,45,'#952f24' if i==2 and (n==11 or p>.58) else '#292f2c',kai)
  d.line((268,251,268+454*min(1,max(0,(p-.52)*3) if n==10 else 1),251),fill=red,width=3)
 elif n in (34,-30,31,32,33):
  pairs=[['一季稻','秋收','舂米','口粮'],['新桑','养蚕','卖丝','买米']] if n in (34,-30) else [['本省','拟借百万石','借到很少'],['外省','需要增调','不肯多给']]
  for row,line in enumerate(pairs):
   y=71+132*row
   for j,w in enumerate(line):
    k=740/(len(line)-1);x=138+j*k
    done=p*2>=row+j/len(line)
    if j:
     d.line((x-k+81,y,x-86,y),fill=gold if done else '#526966',width=3)
     d.polygon([(x-91,y-6),(x-79,y),(x-91,y+6)],fill=gold)
    d.rounded_rectangle((x-79,y-37,x+79,y+37),radius=7,outline=gold if done else '#617671',fill=red if done and j==len(line)-1 and row==1 else '#183634',width=2)
    txt(d,x,y,w,37,cream if done else dim,kai,'mm',148)
 elif n in maps:
  people,words=maps[n];step=700/(len(people)-1)
  for j,name in enumerate(people):
   x=round(155+j*step)
   if j:
    x0=x-step+90;w=step-180;y=98
    k=min(1,max(0,p*len(people)-j+1))
    d.line((x0,y,x0+w,y),fill='#53665d',width=2)
    d.line((x0,y,x0+w*k,y),fill=gold,width=4)
    if k>.96:d.polygon([(x0+w-12,y-7),(x0+w+1,y),(x0+w-12,y+7)],fill=gold)
   node(im,d,x,96,face(name),name)
  txt(d,505,243,words,33,gold,kai)
 else:
  phrase=lines.get(n)
  if phrase:
   d.line((88,129,187,129),fill=gold,width=2);d.line((823,129,922,129),fill=gold,width=2)
   txt(d,505,127,phrase,48,gold,kai,'mm',600)
  else:
   for j in range(4):
    d.line([(x,172+j*11+int(20*math.cos(x/97+j*.5)+12*math.sin(x/45))) for x in range(75,924,3)],fill='#365550',width=2)
   d.ellipse((462,40,550,128),outline='#907f5b',width=2)
 return yuv(im)
maps={4:(['齐大柱','马宁远'],'桑农为稻农说话'),5:(['马宁远','齐大柱'],'一句不平，怎么牵出了王直？'),8:(['马宁远','戚继光'],'调兵令与军纪'),9:(['戚继光','马宁远'],'皇粮从哪儿来？'),12:(['马宁远','戚继光'],'同在胡部堂手下办差'),13:(['戚继光','马宁远'],'回营是令，放人是劝')}
lines={-1:'改稻为桑',-2:'同一个人，两句话',-4:'此前  ·  御前议事',-6:'拼了',-7:'反了？',3:'一字之差',6:'心中不平',7:'他还没说完',-15:'吃谁的粮，踏谁的苗？',14:'兵走了，他没走',15:'他把自己的命也算进去了',16:'今年秋后，吃什么？',17:'杭州  ·  江南织造局',18:'总督衙门外',20:'原著  ·  第二章',22:'内阁催办，年底交绸',-24:'年底交货  ·  五十万匹',-26:'谁下的调令？',-27:'是我',28:'两声「是我」',-28:'本省借粮，外省调粮',-29:'此前  ·  御前议事',-31:'每年增产  ·  三十万匹',35:'谁担得起？',36:'东南海防',37:'原著  ·  第三章',39:'三年之议',40:'当日  ·  总督后堂',41:'来时踏苗，回去放水',42:'先保住这一季'}
faces.update({'杨金水':(2,1872,602,191,183),'郑泌昌':(2,1888,450,209,199),'何茂才':(2,1830,715,220,210),'谭纶':(2,1680,554,229,214),'胡宗宪':(2,1868,411,186,184)})
maps.update({
 19:(['谭纶','胡宗宪'],'裕王府与浙江总督  ·  两位旧友'),
 21:(['马宁远','郑泌昌'],'知府诉苦，布政使接话'),
 23:(['郑泌昌','杨金水'],'说的是皇上，看的却是杨金水'),
 24:(['郑泌昌','杨金水','胡宗宪'],'交绸的压力  ·  郑泌昌的盘算'),
 25:(['杨金水','郑泌昌'],'追交货，不追撤兵'),
 26:(['何茂才','杨金水'],'请宫里的人听着'),
 27:(['何茂才','谭纶'],'问调令  ·  等谁接话？'),
 29:(['胡宗宪','郑泌昌'],'不追调令，先问借粮'),
 30:(['郑泌昌','胡宗宪','何茂才'],'一人答完，一人坐下'),
 38:(['谭纶','胡宗宪','严嵩'],'一边是旧友，一边是恩师')})
lines.update({-25:'织造局   ›   吕芳   ›   嘉靖',-23:'四个月  ·  还不到两成',-22:'谁在前面卖命？',-32:'亲自去办'})
def render(test=False):
 cut=int(sys.argv[1]) if not test else -1
 if not test:
  out=av.open(f'段{cut}.mp4','w')
  stream=out.add_stream('libx264',rate=25)
  stream.width=1080;stream.height=1920;stream.pix_fmt='yuv420p'
  stream.options={'preset':'superfast','crf':'17','threads':'6','g':'75'}
  frames=0
 if False:
  proc=sp.Popen([F,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1080x1920','-r','25','-i','-','-i','混音.wav','-af','loudnorm=I=-16:TP=-1.7:LRA=9','-ar','48000','-c:a','aac','-b:a','160k','-c:v','libx264','-threads','6','-preset','superfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','第三回_浙江踏苗_白桦版.mp4'],stdin=sp.PIPE)
 picks=[-1,4,9,10,14,17,21,24,34,38]
 board=Image.new('RGB',(1350,960))
 for ch,n,pos,count,vs,cap in E:
  if not test and ch//3!=cut:continue
  if test and (n not in picks or ('前' in sys.argv and ch>=3)):continue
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
    if test or j==0 or ((n in maps or n in (10,34,-30,31,32,33)) and j%5==0 and p<.98):paste(a,1264,panel(basepic,n,p))
    paste(a,516,frame(i,round((825-starts[2])*25)+min(38,round(u*.57)) if n==42 and t==825 else shift+u))
    if test or any(j==l or j==r for l,r,_ in chunks):
     paste(a,1080,next((b for l,r,b in chunks if l<=j<r),blank))
    for g in range(ch+1):
     w=142 if g<ch else int(142*(pos+j-min(e[2] for e in E if e[0]==ch))/sum(e[3] for e in E if e[0]==ch))
     a[1588:1594,58+g*150:58+g*150+w]=208
    if pos+j>=total-22:
     frac=(total-pos-j)/22
     a[:1920]=a[:1920]*frac+16*(1-frac);a[1920:]=a[1920:]*frac+128*(1-frac)
    if test:
     k=picks.index(n);board.paste(av.VideoFrame.from_ndarray(a,format='yuv420p').to_image().resize((270,480)),(k%5*270,k//5*480))
    else:
     vf=av.VideoFrame.from_ndarray(a,format='yuv420p')
     vf.pts=frames;frames+=1
     for pkt in stream.encode(vf):out.mux(pkt)
    j+=1
  assert j==count
  print(n,pos+count,flush=True)
 if test:board.save('预览.jpg',quality=91)
 else:
  for pkt in stream.encode():out.mux(pkt)
  out.close();print('frames',frames,flush=True)
if __name__=='__main__':render('预览' in sys.argv)
