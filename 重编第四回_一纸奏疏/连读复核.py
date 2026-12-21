from pathlib import Path
import wave, numpy as np, subprocess as sp, imageio_ffmpeg, sys
def pcm(name):
 with wave.open(name+'.wav') as f:return f.readframes(f.getnframes())
old,new=pcm('留拍'),pcm('连读')
i=9658*960
assert old[:i]+old[i+88*960:]==new and not any(old[i:i+88*960])
def subs(tag):
 return [r.splitlines() for r in Path(tag+'版.srt').read_text('utf8').strip().split('\n\n')]
a,b=subs('留拍'),subs('连读')
assert len(a)==len(b)==314 and all(u[2:]==v[2:] for u,v in zip(a,b))
assert b[38][1].endswith('00:01:36,640') and b[39][1].startswith('00:01:36,640')
assert all(u[1].split(' --> ')[1]<=v[1][:12] for u,v in zip(b,b[1:]))
print('314 条字幕正文相同，句中无字幕间隔。混音仅移除 42240 个零值采样。')
if 'pcm' in sys.argv:sys.exit()
def measure(tag):
 f=next(Path('.').glob('第四回*_'+tag+'版.mp4'))
 buf=sp.check_output([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-ss','95.8','-i',str(f),'-t','2.4','-vn','-ac','1','-ar','48000','-f','f32le','-'])
 active=np.mean(np.frombuffer(buf,'<f4').reshape(-1,480)**2,axis=1)>1e-4
 return (np.argmax(active[78:])+np.argmax(active[:78][::-1]))/100
x,y=measure('留拍'),measure('连读')
print('成片 -40 dBFS 低电平时长',x,y)
assert abs(x-y-.88)<.04 and y<.3
with Path('连读验收.log').open('a',encoding='utf8') as f:
 f.write(f'\n314条字幕正文一致，句中字幕连续。仅移除42240个零值采样。成片句间低电平（-40 dBFS，10 ms窗）{x} 秒缩至 {y} 秒。\n')
