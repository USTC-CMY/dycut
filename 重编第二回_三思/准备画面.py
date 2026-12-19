"""重新生成原片中间文件，需本地两集 2160p MKV。"""
from 时间线 import *
for k,i,a,b in [(1,1,130,595),(2,2,95,575),(3,1,2150,2210)]:
 p,=Path('../..').glob(f'*S01E0{i}*.mkv')
 m=f'源{i}_{a}.mkv'
 if not Path(m).exists():
  sp.run([F,'-v','error','-ss',str(a),'-i',str(p),'-t',str(b-a),'-vf','scale=1440:720:flags=bicubic','-c:v','libx264','-preset','veryfast','-crf','15','-c:a','pcm_s16le','-ar','48000','-sn',m],check=True)
 if not Path(f'{k}.pcm').exists():
  sp.run([F,'-v','error','-i',m,'-vn','-ac','1','-ar','48000','-f','s16le',f'{k}.pcm'],check=True)
 if not Path(f'{k}.yuv').exists():
  sp.run([F,'-v','error','-threads','5','-i',m,'-an','-vf','scale=1080:540:flags=bicubic','-pix_fmt','yuv420p','-f','rawvideo',f'{k}.yuv'],check=True)
 assert Path(f'{k}.yuv').stat().st_size==874800*(b-a)*25
