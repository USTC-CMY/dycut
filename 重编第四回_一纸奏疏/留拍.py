"""按原版帧号补停顿，沿用六段无声母版和未压缩混音。"""
from pathlib import Path
import json,wave,subprocess as sp,sys
import av,numpy as np,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
F=imageio_ffmpeg.get_ffmpeg_exe()
src=next(Path('../..').glob('*1566*S01E03*.mkv'))
events=json.loads(Path('时间线.json').read_text('utf8'))
out=Path('第四回_一纸奏疏，两家父子，九县生民_留拍版.mp4')
ends={n:s+l for _,n,s,l,v,c in events}
extra={ends[n]:k for n,k in [(-1,8),(-3,7),(-4,10),(-6,8),(-7,9),(-8,9),(-10,8),(-11,8),(-12,12),(-13,12),(-14,9),(-15,13),(27,25),(28,16)]}
tag='连读' if '连读' in sys.argv else '留拍'
if tag=='留拍':extra[2408]=22
else:out=out.with_name(out.name.replace('留拍版','连读版'))
extra[5527]=13
extra[7685]=9
tail=145
def shifted(i):return i+sum(k for p,k in extra.items() if p<=i)
N=shifted(19725)+tail
def stamp(ms):
 m,r=divmod(round(ms),60000)
 return f'00:{m:02}:{r//1000:02},{r%1000:03}'
def audio():
 with wave.open('混音.wav') as w:x=np.frombuffer(w.readframes(w.getnframes()),'<i2')
 assert len(x)==19725*1920
 y=np.zeros(N*1920,'<i2');j=0
 for i,k in sorted(extra.items()):
  # 桑田问话的实际换气在画面切走后约0.4秒，声音独立落刀
  p=i*1920+int({5527:.52,2408:-.06,7685:.08}.get(i,0)*48000)
  if i not in ends.values():assert np.max(np.abs(x[p-200:p+200].astype(float)))<300
 j=b=0;y.fill(0)
 for i,k in sorted(extra.items()):
  p=i*1920+int({5527:.52,2408:-.06,7685:.08}.get(i,0)*48000)
  y[b+j:p+j]=x[b:p];j+=k*1920;b=p
 y[b+j:len(x)+j]=x[b:]
 raw=sp.check_output([F,'-v','error','-ss','862','-i',str(src),'-t','6.6','-ac','1','-ar','48000','-f','f32le','-'])
 a=np.frombuffer(raw,'<f4').astype(float)
 a*=min(.035/np.sqrt(np.mean(a*a)),.38/abs(a).max())
 a[:38400]*=np.linspace(0,1,38400);a[-62400:]*=np.linspace(1,0,62400)
 y[-len(a):]+=np.round(a*32767).astype('<i2')
 with wave.open(tag+'.wav','wb') as w:
  w.setparams((1,2,48000,0,'NONE',''));w.writeframes(y.tobytes())
 lines=[]
 for _,n,s,l,v,c in events:
  for a,b,z in c:
   u=shifted(s+round(a*25,4))*40
   e=(s*40+b*1000)+sum(k*40 for p,k in extra.items() if p<s+b*25-.01)
   if n==10 and a>=14.68 and a<15:u+=400
   if n==10 and b==14.68:e+=900
   lines.append(f'{len(lines)+1}\n{stamp(u)} --> {stamp(e)}\n{z}\n')
 assert len(lines)==314
 Path(tag+'版.srt').write_text('\n'.join(lines),'utf8')
def endcard():
 bg=Image.new('RGB',(1080,1920),'#09191c')
 d=ImageDraw.Draw(bg)
 def text(y,s,f,size,col):d.text((540,y),s,font=ImageFont.truetype('C:/Windows/Fonts/'+f,size),anchor='mm',fill=col)
 gold='#e7c88c'
 text(302,'一纸奏疏   两家父子   九县生民','STZHONGS.TTF',42,gold)
 text(416,'第 四 回   ·   完','STZHONGS.TTF',35,'#b6beb0')
 text(1214,'下 回   ·   沈 一 石 的 账','STZHONGS.TTF',42,gold)
 text(1390,'二十万亩，','STXINGKA.TTF',92,'#fff1d0')
 text(1518,'怎么算成了五十万亩？','STXINGKA.TTF',86,'#fff1d0')
 for y in (505,1048):d.line((0,y,1080,y),gold,3)
 with av.open(str(src)) as f:
  f.seek(1093800000);s=f.streams.video[0];s.thread_type='AUTO'
  j=0
  for v in f.decode(s):
   if v.time<1093.799:continue
   im=bg.copy();im.paste(v.reformat(1080,540,'rgb24').to_image(),(0,508))
   if j==65 and tag=='留拍':im.resize((432,768)).save('留拍片尾.jpg')
   if j>=122:im=Image.blend(im,Image.new('RGB',im.size,'#061013'),.88*(j-122)/22)
   yield av.VideoFrame.from_image(im).reformat(format='yuv420p').to_ndarray()
   j+=1
   if j==tail:return
def run():
 audio()
 p=sp.Popen([F,'-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1080x1920','-r','25','-i','-','-i',tag+'.wav','-c:v','h264_qsv','-preset','veryfast','-global_quality','17','-g','50','-bf','0','-af',f'loudnorm=I=-16:TP=-1.7:LRA=9,aresample=48000,atrim=end_sample={N*1920},asetpts=N/SR/TB','-c:a','aac','-b:a','160k','-movflags','+faststart',str(out)],stdin=sp.PIPE)
 i=0
 for ch in range(6):
  with av.open(f'场{ch}精调.mp4' if ch in [3,5] else f'场{ch}.mp4') as f:
   for v in f.decode(video=0):
    i+=1;z=v.to_ndarray()
    for _ in range(1+extra.get(i,0)):p.stdin.write(z)
  print(ch,i,flush=True)
 assert i==19725
 for z in endcard():p.stdin.write(z)
 p.stdin.close();assert p.wait()==0
def check():
 with av.open(str(out)) as f:
  v=f.streams.video[0];a=f.streams.audio[0]
  print(v.frames,N,float(a.duration*a.time_base),flush=True)
  assert v.frames==N and abs(float(a.duration*a.time_base)-N/25)<.04
 r=sp.run([F,'-hide_banner','-nostats','-xerror','-i',str(out),'-vf','blackdetect=d=0.5,freezedetect=n=-55dB:d=3','-af','ebur128=peak=true:framelog=verbose,silencedetect=n=-55dB:d=1.4','-f','null','-'],stderr=sp.PIPE)
 log=r.stderr.decode('utf8','replace')
 Path(tag+'验收.log').write_text(f'{N} frames {N/25}s\n'+str(sorted(extra.items()))+'\n'+log,'utf8')
 print([l for l in log.splitlines() if any(x in l for x in ('Peak:','silence_','black_start','freeze_start','frame=','I: '))][-16:])
 r.check_returncode()
if __name__=='__main__':
 if 'check' not in sys.argv:run()
 check()
