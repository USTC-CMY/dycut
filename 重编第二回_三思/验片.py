from 时间线 import *
import av
from PIL import Image, ImageDraw
p=Path('第二回_做官要三思_白桦版.mp4')
e=json.loads(Path('剪辑决策.json').read_text('utf8'))
sub=ck.srt(Path('成片.srt'))
c=av.open(str(p));v=c.streams.video[0];a=c.streams.audio[0]
assert (v.width,v.height,v.average_rate,v.frames)==(1080,1920,25,19945)
assert abs(a.duration*float(a.time_base)-797.8)<.1
assert all(a[1]<=b[0] for a,b in zip(sub,sub[1:]))
summary=[f'{p.name}  {p.stat().st_size} bytes',f'{v.width}x{v.height}  {v.average_rate} fps  {v.frames} frames  {c.duration/1e6:.3f}s  {v.codec_context.name}  {a.codec_context.name} {a.rate} Hz',f'{len(sub)} captions, no overlaps, min {min(b-a for a,b,t in sub):.3f}s']
board=Image.new('RGB',(1080,1536))
samples=[0,7,67,131,279,337,352,414,484,570,654,690,713,762,790,795]
for j,t in enumerate(samples):
 c.seek(int(t*1000000))
 for frame in c.decode(video=0):
  if frame.time>=t:break
 im=frame.to_image().resize((216,384))
 board.paste(im,(216*(j%5),384*(j//5)))
board.crop((0,0,1080,1536)).save('抽查.jpg',quality=92)
print(summary,flush=True)
cmd=[F,'-hide_banner','-nostats','-xerror','-i',str(p),'-af','ebur128=peak=true:framelog=verbose','-f','null','-']
r=sp.run(cmd,stderr=sp.PIPE)
s=r.stderr.decode('utf8','replace')
print(s[-800:],flush=True)
assert not r.returncode and re.search(r'frame=\s*19945',s)
audio=np.frombuffer(sp.check_output([F,'-v','error','-i',str(p),'-vn','-ar','16000','-ac','1','-f','s16le','-']),dtype='<i2').astype('f')/32768
summary.append(s[-850:])
for _,n,pos,l,vs,cap in e:
 z=audio[pos*640:(pos+l)*640]
 rms=20*np.log10(np.mean(z*z)**.5+1e-9)
 assert rms>-40
 summary.append(f'{pos/25:7.2f}s   {n:3}   {rms:.2f} dBFS')
Path('成片核验.txt').write_text('\n'.join(summary),encoding='utf8')
print('PASS',len(e))
