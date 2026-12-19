from 时间线 import *
import av
srcfile=Path('第二回_做官要三思_白桦版.mp4')
def run(*args):sp.run([F,'-v','error','-y',*map(str,args)],check=True)
run('-i',srcfile,'-an','-c:v','copy','-f','segment','-segment_times','60,100,280,300,508.88,518.88','-reset_timestamps','1','切%d.mp4')
exec(Path('成片.py').read_text(encoding='utf8').split('E=json.loads')[0])
s=Path('成片.py').read_text(encoding='utf8')
exec(s[s.index("cream="):s.index("lf=med")])
ev=json.loads(Path('剪辑决策.json').read_text(encoding='utf8'))
cut=[(1721,1733),(1783,1791)]
def adj(t):return t-sum(max(0,min(b,t)-a) for a,b in cut)
cap={n:[(round(a*25)+pos,round(b*25)+pos,t) for a,b,t in arr] for ch,n,pos,c,v,arr in ev}
cap[5]=[(1599,1656,'先去给皇上报喜'),(1656,1727,'然后才去司礼监告诉干爹'),(1727,1787,'冯保把先后都排好了'),(1787,1864,'再听听他干爹吕芳是怎么排的')]
for n,j,shift,w,z in [(6,2,-7,'吕芳打算让身边四位','秉笔太监人人都沾点儿光'),(16,1,-6,'去参加的就是上一回','咱们讲的那场御前议事'),(27,4,-10,'更不能替裕王','和周云逸的同僚原谅冯保')]:
 a,b,_=cap[n][j];_,c,_=cap[n][j+1];cap[n][j:j+2]=[(a,b+shift,w),(b+shift,c,z)]
st=[]
for ch,n,pos,c,vs,arr in ev:
 for l,r,t in cap[n]:
  st.append(f'{len(st)+1}\n{stamp(adj(l)/25)} --> {stamp(adj(r)/25)}\n{t}\n')
Path('修订版.srt').write_text('\n'.join(st),encoding='utf8')
def ease(q):return (1-math.cos(math.pi*min(1,max(0,q))))/2
def graphic(pic,f):
 t=(adj(f)-1599)/25
 im=pic.crop((0,1264,1080,1544))
 b=im.copy();d=ImageDraw.Draw(b)
 if t>=6.6:return yuv(im)
 txt(d,146,122,'冯保',51,cream,kai)
 d.line((220,122,220+int(112*ease(t/.45)),122),fill=gold,width=3)
 for j,(x,h,k) in enumerate([(466,'先','向皇上报喜'),(814,'再','告诉干爹')]):
  q=ease((t-[.14,2.28][j])/.36)
  if not q:continue
  if j:d.line((605,122,605+int(74*q),122),fill=gold,width=3)
  y=122+round((1-q)*19)
  d.ellipse((x-31,y-87,x+31,y-25),fill=red)
  txt(d,x,y-55,h,38,cream,kai)
  txt(d,x,y+23,k,42,cream,bold)
  w=round(109*ease((t-[.4,2.64][j])/[1.35,1.5][j]))
  d.line((x-109,y+70,x-109+w*2,y+70),fill=gold,width=3)
 return yuv(Image.blend(im,b,ease((6.6-t)/.32)*ease((t+.04)/.2)))
board=Image.new('RGB',(1080,768))
picks=[1624,1685,1751,1834,2286,7175,12703,12742]
for seg,first in [(1,1500),(3,7000),(5,12722)]:
 c=av.open(f'切{seg}.mp4');c.streams.video[0].thread_type='AUTO'
 proc=sp.Popen([F,'-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1080x1920','-r','25','-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p',f'改{seg}.mp4'],stdin=sp.PIPE)
 for i,fr in enumerate(c.decode(video=0)):
  f=i+first
  if any(l<=f<r for l,r in cut):continue
  a=fr.to_ndarray()
  for ch,n,pos,count,vs,arr in ev:
   if pos<=f<pos+count:break
  if n in (5,6,16,27):
   if f==pos or not i:pic=header(ch,n)
   text=next((t for l,r,t in cap[n] if l<=f<r),'')
   paste(a,1080,caption_image(pic,text,n))
   if n==5:paste(a,1264,graphic(pic,f))
  if f in picks:
   j=picks.index(f);board.paste(av.VideoFrame.from_ndarray(a,format='yuv420p').to_image().resize((216,384)),(216*(j%5),384*(j//5)))
  proc.stdin.write(a.data)
 proc.stdin.close();assert proc.wait()==0
board.save('修订抽查.jpg',quality=95)
names=[('改' if i%2 else '切')+str(i)+'.mp4' for i in range(7)]
Path('拼接.txt').write_text(''.join('file '+n+'\n' for n in names),encoding='utf8')
run('-f','concat','-safe','0','-i','拼接.txt','-i',srcfile,'-filter_complex','[1:a]atrim=end=68.84,asetpts=PTS-STARTPTS[a];[1:a]atrim=start=69.32:end=71.32,asetpts=PTS-STARTPTS[b];[1:a]atrim=start=71.64:end=797.8,asetpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=0:a=1[m]','-map','0:v','-map','[m]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','第二回_做官要三思_修订版.mp4')
