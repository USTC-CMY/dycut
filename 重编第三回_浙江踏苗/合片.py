from 时间线 import *
import av
E=json.loads(Path('时间线.json').read_text('utf8'))
for i in [0,1]:
 with av.open(f'段{i}.mp4') as c:assert c.streams.video[0].frames==sum(e[3] for e in E if e[0]//3==i)
Path('分卷.txt').write_text("file '段0.mp4'\nfile '段1.mp4'\n",encoding='utf8')
out='第三回_浙江踏苗_白桦版.mp4'
if '验收' not in sys.argv:
 sp.run([F,'-v','error','-y','-f','concat','-safe','0','-i','分卷.txt','-i','混音.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-16:TP=-1.7:LRA=9,aresample=48000,atrim=end_sample=43320960,asetpts=N/SR/TB','-ar','48000','-c:a','aac','-b:a','160k','-movflags','+faststart',out],check=True)
with av.open(out) as c:
 v=c.streams.video[0];a=c.streams.audio[0]
 stats=dict(frames=v.frames,video=v.duration*float(v.time_base),audio=a.duration*float(a.time_base),fps=float(v.average_rate),size=Path(out).stat().st_size,subtitles=len(ck.srt(Path('成片.srt'))))
 print(stats,flush=True)
 assert abs(stats['video']-stats['audio'])<.08 and stats['frames']==sum(e[3] for e in E)
assert all(e[2]==sum(x[3] for x in E[:j]) and e[3]==sum(x[2] for x in e[4]) for j,e in enumerate(E))
p=sp.run([F,'-nostdin','-xerror','-hide_banner','-nostats','-threads','6','-i',out,'-vf','blackdetect=d=0.8','-af','volumedetect,silencedetect=n=-55dB:d=2','-f','null','-'],stderr=sp.PIPE)
log=p.stderr.decode('utf8','replace')
Path('验收.log').write_text(str(stats)+'\n'+log,encoding='utf8')
print([l for l in log.splitlines() if any(x in l for x in ('volume:','silence_','black_start','frame='))][-12:])
p.check_returncode()
