from pathlib import Path
import imageio_ffmpeg,subprocess as sp,sys
F=imageio_ffmpeg.get_ffmpeg_exe()
for i,start,d in [(2,805,1170),(1,2400,120)]:
 p,=Path('../..').glob(f'*1566*S01E0{i}*.mkv')
 out=Path(str(i)+'.yuv')
 if out.exists() and out.stat().st_size==d*25*874800:continue
 print(i,start,d,flush=True)
 sp.run([F,'-nostdin','-loglevel','error','-y','-threads','7','-ss',str(start),'-t',str(d),'-i',str(p),'-map','0:v','-vf','scale=1080:540:flags=bicubic','-pix_fmt','yuv420p','-f','rawvideo',str(out),'-map','0:a:0','-ac','1','-ar','48000','-f','s16le',f'{i}.pcm'],check=True)
 print(out.stat().st_size/(25*874800),flush=True)
