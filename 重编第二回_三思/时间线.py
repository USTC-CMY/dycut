import os,sys,re,wave,json,subprocess as sp,math
from pathlib import Path
import numpy as np,imageio_ffmpeg as ff
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,'..')
import 审片 as ck
F=ff.get_ffmpeg_exe()
parts=ck.sections(Path('../混剪库/第二回_吕芳_完整审稿02.md'))
subs={i:ck.srt(Path(f'../混剪库/素材/E0{i}.srt')) for i in [1,2]}
starts={1:130,2:95,3:2150,4:1995}
# Negative values denote the second episode.
shots=[[-430,-370],[-405,-423],[2166,370,269],[267,280,296],[308,319,342],[358,372,384],[390,394],
[400,390,408],[385,397,416],[411,448],[403,432],[418,437,445],[309,456,464],[465,480,490],[295,537,503],
[493,2172,2160],[170,194,2173],[-112,-139,-161],[-188,-202,-215],[-278,-289,-305],[-289,-296],[-287,-295,-310],[-305,-310],
[-320,-332],[-359,190,-366],[-351,-371,-377],[-390,-397,-405],[-407,-412],[-424,-431],[402,458,-294],[485,-300,-343],[-455,-474],
[-490,-502],[-510,-516],[-507,-525,-533],[-535,-177,-540],[311,-160,-545],[416,478,-542],[-550,-555],[-548,-555,-562],[-517,-534,-554],[-559,-563]]
def source(t):
 return 2 if t<0 else 3 if t>2150 else 4 if t>1995 else 1
def voice(n):
 p=f'白桦{n:02}.wav'
 t=json.loads(Path(p).with_suffix('.json').read_text(encoding='utf8'))[-1]
 s=sp.check_output([F,'-v','error','-i',p,'-af','highpass=f=72,equalizer=f=3600:t=q:w=1.25:g=-1.7,atempo=1.09','-ar','48000','-ac','1','-f','s16le','-'])
 v=np.frombuffer(s,dtype='<i2').astype('f')/32768
 env=np.sqrt((v[:len(v)//480*480].reshape(-1,480)**2).mean(1))
 idx=np.where(env>max(.002,env.max()*.035))[0]
 v=v[max(0,idx[0]-7)*480:(idx[-1]+18)*480]
 return v,t
def split(t):
 a=re.findall(r'[^。？！？，、；：]+[。？！？，、；：]?',t)
 b=[]
 for x in a:
  while len(x)>17:
   k=len(x)//2 if len(x)<=32 else 14
   x1=x[:k];x=x[k:];b.append(x1)
  if b and len(b[-1]+x)<=16 and b[-1][-1] not in '。？！':b[-1]+=x
  else:b.append(x)
 return b
def caption(v,t):
 a=split(t);env=np.sqrt((v[:len(v)//480*480].reshape(-1,480)**2).mean(1))
 weights=np.full(len(env),.12)+np.clip(env/(np.percentile(env,72)+1e-6),0,1)
 w=weights.cumsum();points=[0]
 for x in np.cumsum([len(ck.clean(x))+.6 for x in a])[:-1]:
  q=np.searchsorted(w,w[-1]*x/(len(ck.clean(t))+.6*len(a)))
  lo=max(points[-1]+34,q-32);hi=min(len(env)-25,q+32)
  j=lo+np.argmin(env[lo:hi]/max(.01,env.max())+abs(np.arange(lo,hi)-q)*.002) if hi>lo else q
  points.append(int(j))
 points.append(len(env))
 return [[points[j]/100,points[j+1]/100,x.rstrip('，。')] for j,x in enumerate(a)]
def normal(v,rms):
 v=v.copy()
 q=np.sqrt(np.mean(v**2))
 assert q>.0005
 v*=min(9,rms/q)
 k=min(len(v)//2,720)
 v[:k]*=np.linspace(0,1,k)
 v[-k:]*=np.linspace(1,0,k)
 return .95*np.tanh(v/.95)
def read(i,t,d):
 a=np.memmap(f'{i}.pcm',mode='r',dtype='<i2')
 p=round((t-starts[i])*48000)
 return a[p:p+d].astype('f')/32768
def stamp(s):
 m,r=divmod(round(s*1000),60000)
 return f'00:{m:02}:{r//1000:02},{r%1000:03}'
def make():
 n=pos=0;events=[];srt=[];k=0
 with wave.open('混音.wav','wb') as out:
  out.setparams((1,2,48000,0,'NONE',''))
  for ch,(_,items) in enumerate(parts):
   for j,x in enumerate(items):
    if isinstance(x,int):
     n+=1;v,t=voice(n)
     cap=caption(v,t)
     if n==37 and cap[2][2]=='往后':
      cap[2:4]=[[cap[2][0],cap[3][1],'往后，'+cap[3][2]]]
     count=math.ceil(len(v)/1920)+(10 if n in [24,25,40] else 3)
     if n==42:count+=34
     audio=np.pad(normal(v,.117),(0,count*1920-len(v)))
     seq=shots[n-1]
     vs=[]
     for u,s in enumerate(seq):
      l=round(count*(u+1)/len(seq))-round(count*u/len(seq))
      vs.append([source(s),abs(s),l])
     tag=n
    else:
     k+=1;tag=-k
     e=int(x['who'][1]);a=x['a'];b=x['b']
     idx=3 if a>2150 else e
     # keep adjacent dialogue continuous
     begin=round((a-(.12 if k==8 else .17))*25)
     end=round((b+({7:.64,21:1.34,15:.68,18:.55}.get(k,.23)))*25)
     count=end-begin
     vs=[[idx,begin/25,count]]
     audio=normal(read(idx,begin/25,count*1920),.107)
     cap=[[max(0,p-begin/25),q-begin/25,s] for p,q,s in subs[e] if p>=a and q<=b]
     assert ck.clean(''.join(c[2] for c in cap))==ck.clean(x['text'])
    assert len(audio)==count*1920
    for aa,bb,t in cap:
     assert bb>aa and t
     srt.append(f'{len(srt)+1}\n{stamp(pos/25+aa)} --> {stamp(pos/25+bb)}\n{t}\n')
    out.writeframes((audio*32767).astype('<i2').tobytes())
    events.append([ch,tag,pos,count,vs,cap]);pos+=count
    print(tag,round(pos/25,2),flush=True)
 assert n==42 and k==21
 Path('成片.srt').write_text('\n'.join(srt),encoding='utf8')
 Path('时间线.json').write_text(json.dumps(events,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':make()
