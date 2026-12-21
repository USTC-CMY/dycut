import os,sys,re,wave,json,subprocess as sp,math
from pathlib import Path
import numpy as np,imageio_ffmpeg as ff
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,'..')
import 审片 as ck
F=ff.get_ffmpeg_exe()
parts=ck.sections(Path('../混剪库/第三回_浙江踏苗_第二稿.md'))
subs={i:ck.srt(Path(f'../混剪库/素材/E0{i}.srt')) for i in [1,2]}
starts={1:2400,2:805}
shots=[
[1003,820,807],[828,848,856],[865,881,892],[942,952,998],[946,966,894],[929,840,936,951],[955,981,995,1017],
[1044,1063,1070,1091],[1123,1133,1141],[1073,1156,1216],[1157,838,857,1017],[1193,1201,1194],[1188,1213,1226],
[1227,1231,1237,1246],[1259,1252,1239,815,833,842],[1250,1279,1016,823],
[1281,1314,1471,1656],[1681,1700,1718],[1670,1690,1680],[1743,1754,1265,1759],[1752,1767,1774],[1783,1791],
[1811,1817,1823],[1820,1834,1863],[1817,1855,1860,1959],[1831,1856,1845],[1835,1858,1861,1866],
[932,1858,1867],[1834,1864,1873,1880],[1893,1901,1839],[1840,1665,1015,835],[2469,2484,1889],[1785,1243,1884,1894],[1017,834,1427,1934],
[1861,1870,1935],[1216,1075,820,1940],[1927,1863,2454,2487],[1677,1858,1874,2483],[2497,1669,1871,1910,1932],[1942,1020,1944],[1259,1948],[1214,1953,839,818,813]]
assert len(shots)==42
shots[16]=[1279,1641,1430,1650]
shots[18]=[1655,1699,1679]
shots[22]=[1800,1783,1794]
shots[23]=[1430,1795,1863]
shots[24]=[1793,1871,1959,1812]
shots[26]=[1840,1857,1658,1863]
shots[28]=[1834,1864,1873,1884]
shots[33]=[843,1438,1426,1934]
shots[41]=[1214,1953,842,833,825]
def source(t):return 1 if t>=2400 else 2
def voice(n):
 p=('备选' if n in (24,35,38) else '白桦')+f'{n:02}.wav'
 t=json.loads(Path(p).with_suffix('.json').read_text(encoding='utf8'))[-1]
 s=sp.check_output([F,'-v','error','-i',p,'-af','highpass=f=72,equalizer=f=3600:t=q:w=1.25:g=-1.7,atempo=1.095','-ar','48000','-ac','1','-f','s16le','-'])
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
 a=np.memmap(f'声{i}.pcm' if Path(f'声{i}.pcm').exists() else f'{i}.pcm',mode='r',dtype='<i2')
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
     count=math.ceil(len(v)/1920)+(10 if n in [24,25,40] else 3)
     if n==42:count+=42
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
     idx=e
     # keep adjacent dialogue continuous
     left=max([q for p,q,_ in subs[e] if q<=a]+[0]);right=min([p for p,q,_ in subs[e] if p>=b]+[9999])
     begin=round((a-min(.15,(a-left)*.53))*25)
     end=round((b+min({3:.45,5:.63,9:.68,15:.43,26:1.35,27:.88,32:0}.get(k,.22),(right-b)*.57))*25)
     if k==32:end=round(1965.6*25);b=1961.95
     count=end-begin
     vs=[[idx,begin/25,count]]
     audio=normal(read(idx,begin/25,count*1920),.105)
     cap=[[max(0,p-begin/25),q-begin/25,s] for p,q,s in subs[e] if p>=a and q<=b]
     assert ck.clean(''.join(c[2] for c in cap))==ck.clean(x['text'])+('去是' if k==32 else '')
    assert len(audio)==count*1920
    for aa,bb,t in cap:
     assert bb>aa and t
     srt.append(f'{len(srt)+1}\n{stamp(pos/25+aa)} --> {stamp(pos/25+bb)}\n{t}\n')
    out.writeframes((audio*32767).astype('<i2').tobytes())
    events.append([ch,tag,pos,count,vs,cap]);pos+=count
    print(tag,round(pos/25,2),flush=True)
 assert n==42 and k==32
 Path('成片.srt').write_text('\n'.join(srt),encoding='utf8')
 Path('时间线.json').write_text(json.dumps(events,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':make()
