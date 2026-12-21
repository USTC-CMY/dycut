from 排片 import *
import csv
events=json.loads(Path('时间线.json').read_text('utf8'))
out=Path('第四回_一纸奏疏，两家父子，九县生民_白桦版.mp4')
paths=[f'场{ch}精调.mp4' if ch in [3,5] else f'场{ch}.mp4' for ch in range(6)]
N=sum(e[3] for e in events)
for j,name in enumerate(paths):
 with av.open(name) as f:
  assert f.streams.video[0].frames==sum(e[3] for e in events if e[0]==j)
with Path('备剪表.tsv').open('w',encoding='utf-8-sig',newline='') as o:
 w=csv.writer(o,delimiter='\t');w.writerow(['场','段','成片入','成片出','原集','原入','原出','声音','画面','字幕','听校'])
 for ch,n,p,l,vs,c in events:
  u=0
  for i,t,k in vs:
   w.writerow([heads[ch],n,stamp((p+u)/25),stamp((p+u+k)/25),i if i<=3 else 2,stamp(t) if i else '',stamp(t+k/25) if i else '','白桦' if n>0 else '原声',('原片' if i else {4:'两封信',10:'桑田与田契',12:'严嵩布局',13:'严嵩布局',27:'票拟批红',28:'两份文书'}[n]),' '.join(z for a,b,z in c if b>u/25 and a<(u+k)/25),'待听'])
   u+=k
  assert u==l
Path('拼接.txt').write_text(''.join("file '"+p+"'\n" for p in paths),encoding='utf8')
if 'check' not in sys.argv:
 sp.run([F,'-v','error','-y','-f','concat','-safe','0','-i','拼接.txt','-i','混音.wav','-map','0:v','-map','1:a','-c:v','copy','-af',f'loudnorm=I=-16:TP=-1.7:LRA=9,aresample=48000,atrim=end_sample={N*1920},asetpts=N/SR/TB','-ar','48000','-c:a','aac','-b:a','160k','-movflags','+faststart',str(out)],check=True)
with av.open(str(out)) as f:
 v=f.streams.video[0];a=f.streams.audio[0]
 stats=dict(frames=v.frames,size=out.stat().st_size,video=v.duration*float(v.time_base),audio=a.duration*float(a.time_base),fps=float(v.average_rate),format=[v.codec_context.name,a.codec_context.name],resolution=[v.codec_context.width,v.codec_context.height],subtitles=len(ck.srt(Path('成片.srt'))))
 print(stats,flush=True);assert abs(stats['audio']-stats['video'])<.05 and v.frames==N
r=sp.run([F,'-nostdin','-xerror','-hide_banner','-nostats','-threads','6','-i',str(out),'-vf','blackdetect=d=0.5,freezedetect=n=-55dB:d=3','-af','ebur128=peak=true:framelog=verbose,silencedetect=n=-55dB:d=1.4','-f','null','-'],stderr=sp.PIPE)
log=r.stderr.decode('utf8','replace')
Path('验收.log').write_text(str(stats)+'\n'+log,encoding='utf8')
print([l for l in log.splitlines() if any(x in l for x in ('Peak:','silence_','black_start','freeze_start','frame=','I: '))][-16:])
r.check_returncode()
