from 白桦合成 import *
from 取材 import *
import av,numpy as np,math,difflib
import 审片 as ck
shots=[[],[2172,2130,2010,2039],[1947,804,828,1990,2013,2035],[2144,2240,2290,2121,2174],
[2147,0,2200],[2100,2208,2228,585],[2220,2251,2262,2321],[2301,2336,2350,2388],[2387],
[2403,2411,2452],[0,2499],[2533,2418,2478,2543],[0],[0,432],[295,369,384,346,402],[2520,424,428,438],
[432,440,448],[2550,456,476,340],[454,1711,1986,2018,2470],[2469],[2462,2472,437,2010,2040],
[448,459,441,468,453,472],[825,1998,2542,2310,463],[294,333,402],[2345,472,2552,394],
[2544,2581,2536,2567,489],[1676,1685,490],[0],[0],[516,468,2008,535],
[550,2075,2213,580],[618,2389,668,731,812],[2473,459,2425,539],[838,851,812],[817,828,500+0,834,804]]
shots[34]=[817,828,850,833,803]
heads=['谁有退路','同一天，两种盼头','严嵩要讨一道旨','皇帝要留下吃饭','两份文书','谁还等得起']
labels=['退路','两封信','布局','诉苦','回批','归田']
def source(t):return 1 if t>=2456 and t in [2462,2469,2470,2472,2473] else 2 if t>=1990 else 6 if t>=1943 else 5 if t>=1660 else 7 if t>=798 and t in [803,804,812,817,828,833,834] else 4 if t in [8250] else 3
def process(i):
 w=wav(i)
 assert json.loads(w.with_suffix('.json').read_text('utf8'))[3]==rows[i-1][3]
 a=np.frombuffer(sp.check_output([F,'-v','error','-i',str(w),'-af','highpass=f=72,equalizer=f=3550:t=q:w=1.3:g=-1.8,atempo=1.095','-ar','48000','-ac','1','-f','f32le','-']),'<f4')
 env=envelope(a);ind=np.where(env>max(.002,env.max()*.028))[0]
 a=a[max(0,ind[0]-4)*480:(ind[-1]+9)*480]
 if 14<=i<=24 or i>=30:
  ix=np.where(envelope(a)>.0025)[0]
  for l,r in reversed(list(zip(ix[:-1],ix[1:]))):
   if r-l>80:
    a=np.concatenate([a[:(l+25)*480],a[(r-27)*480:]])
 return a
def envelope(a):return np.sqrt((a[:len(a)//480*480].reshape(-1,480)**2).mean(1))
def normalize(a,target):
 rms=np.sqrt(np.mean(a**2))
 assert rms>.0002
 a=a*min(20,target/rms)
 a[:480]*=np.linspace(0,1,480);a[-720:]*=np.linspace(1,0,720)
 return .94*np.tanh(a/.94)
def split(t):
 if '让郑、何' in t:return ['刘和平老师在小说里写得很清楚','奏疏退回来，上头没有朱批','另有一份内阁的驳文','咱们再看严世蕃办的这两份文书','私信交给罗龙文写','让郑、何撇开总督','趁端午涨水毁堤淹田','回总督的公文，他自己拟']
 out=[]
 for z in re.findall('[^，。？！、]+[，。？！、]?',t):
  if len(z)>18:
   q=len(z)//2
   q=min(range(q-3,q+4),key=lambda k:abs(k-len(z)/2)-(3 if z[k-1] in '的了是把就有' else 0))
   out.append(z[:q]);z=z[q:]
  if out and len(out[-1]+z)<=16 and out[-1][-1] not in '。？！':out[-1]+=z
  else:out.append(z)
 return out
def cap(a,t):
 v=envelope(a);phr=split(t)
 wt=.12+np.clip(v/(np.percentile(v,80)+1e-6),0,1)**.45
 c=np.cumsum(wt);cuts=[0]
 L=[len(re.sub('[，。？！、]','',s))+.45 for s in phr]
 for k in np.cumsum(L)[:-1]:
  q=int(np.searchsorted(c,k/sum(L)*c[-1]))
  lo=max(cuts[-1]+34,q-38);hi=min(len(v)-28,q+38)
  j=lo+np.argmin(v[lo:hi]/v.max()+np.abs(np.arange(lo,hi)-q)*.0012) if hi>lo else q
  cuts.append(int(j))
 cuts.append(len(v))
 return [[cuts[i]/100,cuts[i+1]/100,s.rstrip('，。、')] for i,s in enumerate(phr)]
def subs(i):
 f=av.open(str(src(i)));st=f.streams.subtitles[0];f.seek((ranges[i][0]-3)*1000000)
 res=[]
 for p in f.demux(st):
  if p.pts is None:continue
  a=p.pts*float(st.time_base)
  if a>ranges[i][1]+2:break
  res.append((round(a,3),round(a+p.duration*float(st.time_base),3),bytes(p).decode()))
 return res
def stamp(s):
 m,r=divmod(round(s*1000),60000);return f'00:{m:02}:{r//1000:02},{r%1000:03}'
def build():
 ss={i:subs(i) for i in (1,2,3)}
 events=[];srt=[];pos=k=n=0
 with wave.open('混音.wav','wb') as out:
  out.setparams((1,2,48000,0,'NONE',''))
  for ch,(_,items) in enumerate(ck.sections(srcfile),0):
   for item in items:
    if type(item)==int:
     n+=1;tag=n
     v=process(n);t=rows[n-1][-1];c=cap(v,t)
     tail=float(rows[n-1][2])
     count=math.ceil((len(v)/48000+max(.05,tail-.1))*25)
     audio=np.pad(normalize(v,.106),(0,count*1920-len(v)))
     seq=shots[n]
     if n==4:seq=[2147,0,2197.52]
     if n==18:seq=[454,1700,1991,2021,437]
     if n==19:seq=[2469]
     if n==20:seq=[2465,438,448,2010,2040]
     if n==32:seq=[694,2474,459,2425,535]
     if n==33:seq=[838,847,812]
     if n==34:seq=[817,828,851,832,813.52]
     if n in [4,10,13]:
      def cue(word):
       return next((round(25*q) for q,b,z in c if word in z),int(count*.81))
      cuts={4:[0,cue('裕王身边'),cue('看完'),count],10:[0,cue('罗龙文'),count],13:[0,cue('现在'),count]}[n]
     else:cuts=[round(count*j/len(seq)) for j in range(len(seq)+1)]
     vs=[]
     for j,x in enumerate(seq):
      l=cuts[j+1]-cuts[j];i=source(x) if x else 0
      if x==812 and n==31:i=3
      if x in [825,813.52]:i=7
      if x in [2465,2474]:i=1
      if x==850:i=3
      assert l>0,(n,c,cuts)
      if i:x=min(x,ranges[i][1]-l/25-.04)
      vs.append([i,x,l])
    else:
     k+=1;tag=-k;i=int(item['who'][1]);a=item['a'];b=item['b']
     prev=max([q for p,q,s in ss[i] if q<=a]+[0])
     nxt=min([p for p,q,s in ss[i] if p>=b]+[9999])
     x=round((a-min(.11,(a-prev)*.44))*25)/25
     count=round((b+min(.32,(nxt-b)*.52)-x)*25)
     vs=[[i,x,count]]
     pcm=np.memmap(f'临时{i}.pcm',dtype='<i2',mode='r');off=round((x-ranges[i][0])*48000)
     audio=normalize(pcm[off:off+count*1920].astype('f')/32768,.096)
     c=[[max(0,p-x),q-x,s] for p,q,s in ss[i] if p>=a and q<=b]
     assert ck.clean(''.join(z[2] for z in c))==ck.clean(item['text']),(k,c,item)
    if n==19 and tag==19:
     c[0][1]=c[1][0]=3.43
    for a,b,s in c:
     assert b>a and s,(tag,c)
     srt.append(f'{len(srt)+1}\n{stamp(pos/25+a)} --> {stamp(pos/25+b)}\n{s}\n')
    assert len(audio)==count*1920
    out.writeframes((audio*32767).astype('<i2').tobytes())
    events.append([ch,tag,pos,count,vs,c]);pos+=count
    print(tag,round(pos/25,2),flush=True)
 Path('时间线.json').write_text(json.dumps(events,ensure_ascii=False),'utf8')
 Path('成片.srt').write_text('\n'.join(srt),'utf8')
srcfile=P.parent/'混剪库/第四回_奏疏第三稿.md'
if __name__=='__main__':build()
