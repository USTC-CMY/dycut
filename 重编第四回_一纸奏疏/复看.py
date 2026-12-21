from pathlib import Path
from PIL import Image
import av
v=next(Path('.').glob('第四回*白桦版.mp4'))
f=av.open(str(v));s=f.streams.video[0];s.codec_context.thread_type='AUTO'
for j,times in enumerate([[.1,15,39,91,95,100,145,193,219,286,292,305],[348,377,436,447,458,533,615,651,660,673,719,786]]):
 im=Image.new("RGB",(912,1215))
 for k,t in enumerate(times):
  f.seek(int(t*1e6))
  for x in f.decode(video=0):
   if x.time>=t:
    im.paste(x.to_image().resize((228,405)),(228*(k%4),405*(k//4)));break
 im.save(f'成片抽检{j+1}.jpg',quality=95)
