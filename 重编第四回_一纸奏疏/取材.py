from pathlib import Path
import imageio_ffmpeg,subprocess as sp,os,time
F=imageio_ffmpeg.get_ffmpeg_exe()
ranges={1:(2456,2480),2:(1990,2610),3:(280,866),4:(846,917),5:(1660,1720),6:(1943,1980)}
ranges[1]=(2456,2500)
ranges[7]=(798,846)
def src(i):return next(Path('../..').glob(f'*1566*S01E0{min(i,3) if i<4 else 2}*.mkv'))
def extract(i):
 a,b=ranges[i];n=b-a
 path=Path(f'临时{i}.yuv')
 if path.exists() and path.stat().st_size==n*25*874800:return
 for hw in [True,False]:
  flags=['-hwaccel','qsv','-hwaccel_output_format','qsv','-c:v','hevc_qsv'] if hw else ['-threads','7']
  vf='scale_qsv=w=1080:h=540:format=nv12,hwdownload,format=nv12,format=yuv420p' if hw else 'scale=1080:540,format=yuv420p'
  st=time.time()
  r=sp.run([F,'-nostdin','-loglevel','error','-y',*flags,'-ss',str(a),'-t',str(n),'-i',str(src(i)),'-map','0:v:0','-vf',vf,'-f','rawvideo',str(path),'-map','0:a:0','-ac','1','-ar','48000','-f','s16le',f'临时{i}.pcm'])
  print(i,hw,path.stat().st_size/874800,n*25,time.time()-st,flush=True)
  if r.returncode==0 and path.stat().st_size==n*25*874800:return
 raise ValueError(i)
if __name__=='__main__':
 for i in [2,3,1,4,5,6,7]:extract(i)
