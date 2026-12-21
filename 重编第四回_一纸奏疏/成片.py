from 排片 import *
from PIL import Image as I,ImageDraw as D,ImageFont as T
from functools import lru_cache
import 两路入京 as g
events=json.loads(Path('时间线.json').read_text('utf8'))
total=sum(e[3] for e in events)
edges=[min(e[2] for e in events if e[0]==j) for j in range(6)]+[total]
mem={}
def frame(i,t):
 if i not in mem:mem[i]=np.memmap(f'临时{i}.yuv',dtype='uint8',mode='r').reshape(-1,810,1080)
 k=round((t-ranges[i][0])*25);assert 0<=k<len(mem[i]),(i,t)
 return mem[i][k]
def rgb(i,t):return av.VideoFrame.from_ndarray(frame(i,t).copy(),format='yuv420p').to_image()
def yuv(im):return av.VideoFrame.from_image(im).reformat(format='yuv420p').to_ndarray()
def fill(z,y,f):
 h=f.shape[0]*2//3
 z[y:y+h]=f[:h]
 for i in [0,1]:
  k=1920+i*480+y//4
  z[k:k+h//4]=f[h+h//4*i:h+h//4*(i+1)]
avatar=I.open('../说书人/说书人_卡通主头像.png').convert('RGBA');avatar.thumbnail((124,124))
def title(im,x,y,s,size,col=g.silk,face=0,maxw=920):
 while g.font(size,face).getlength(s)>maxw:size-=1
 g.txt(im,x,y,s,size,col,face)
who={-1:'严世蕃  ·  严嵩',-2:'严世蕃读奏疏',-3:'裕王的老师  ·  张居正',-4:'裕王',-5:'严嵩  ·  胡汝贞即胡宗宪',-6:'严家谋士  ·  罗龙文',-7:'严嵩嘱咐严世蕃',-8:'司礼监掌印  ·  吕芳',-9:'嘉靖  ·  吕芳',-10:'回看第一回  ·  嘉靖问粮',-11:'回看第一回  ·  嘉靖再问',-12:'嘉靖  ·  裕王',-13:'严世蕃  ·  给郑、何写信',-14:'严世蕃  ·  备粮买田',-15:'罗龙文  ·  严世蕃',-16:'浙江总督  ·  胡宗宪',2:'回看上回  ·  浙江',19:'回看第一回  ·  御前议事',25:'原著补叙  ·  第二章',33:'回看  ·  淳安田头',34:'回看  ·  淳安田头'}
who.update({30:'京城  ·  浙江',31:'胡宗宪  ·  谭纶',32:'回看  ·  这一道奏疏'})
@lru_cache(6)
def header(ch,n):
 im=g.bg.copy();d=D.Draw(im,'RGBA')
 d.rectangle((55,185,1025,530),fill='#0d2226')
 title(im,540,272,heads[ch],80,g.silk,1)
 title(im,540,390,'一纸奏疏   两家父子   九县生民',35,g.gold)
 for y in [485,1030]:d.line((0,y,1080,y),g.gold,3)
 d.rectangle((0,1032,1080,1480),fill=(3,16,21,190))
 if n>0:im.paste(avatar,(78,1090),avatar)
 title(im,540,1154,who.get(n,'说书人   ·   '+['严府','裕王府','严府','裕王府','严府','浙江'][ch]),40,g.gold,3)
 d.line((245,1229,835,1229),'#705d42',2)
 return im
def bar(im,ch):
 d=D.Draw(im)
 for j,s in enumerate(labels):
  x=76+j*150
  d.line((x,1662,x+136,1662),g.gold if j<ch else '#495754',5)
  title(im,x+68,1728,s,31,g.gold if j==ch else '#adbbb3',2)
def subtitle(im,s,anim):
 if s:title(im,525,1528 if anim else 1350,s,59,'#fff4db',2,913)
def render(ch):
 path=f'场{ch}精调.mp4' if ch in [3,5] else f'场{ch}.mp4'
 p=sp.Popen([F,'-v','error','-nostdin','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1080x1920','-r','25','-i','-','-an','-c:v','h264_qsv','-preset','veryfast','-global_quality','19','-g','50','-bf','0',path],stdin=sp.PIPE)
 for _,n,pos,N,vs,c in [e for e in events if e[0]==ch]:
  k=0;last=None;base=None
  for i,t,L in vs:
   for j in range(L):
    line=next((z for a,b,z in c if a<=k/25<b),'')
    if i:
     if last!=line or base is None:
      pic=header(ch,n).copy();subtitle(pic,line,False);bar(pic,ch);base=yuv(pic);last=line
     z=base.copy();fill(z,488,frame(i,t+j/25))
    else:
     if n==4:pic=g.graph(np.interp(k/25,[2.52,3.74,5.87,8.44,10.28,12.4,14.76],[2.85,4.44,6.43,8.69,11.57,14.38,16.6]))
     else:
      from 动画 import draw
      pic=draw(n,k/25,rgb)
     subtitle(pic,line,True);bar(pic,ch);z=yuv(pic)
    x=76+ch*150;w=round(136*(pos+k-edges[ch])/(edges[ch+1]-edges[ch]))
    z[1660:1665,x:x+w]=223
    p.stdin.write(z);k+=1
  assert k==N
  print(n,pos/25,flush=True)
 p.stdin.close();assert p.wait()==0
 with av.open(path) as c:assert c.streams.video[0].frames==edges[ch+1]-edges[ch]
if __name__=='__main__':
 for j in sys.argv[1:]:render(int(j))
