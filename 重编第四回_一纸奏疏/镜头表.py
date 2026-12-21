from 取材 import *
from PIL import Image,ImageDraw
import av,numpy as np,math
if __name__=='__main__':
 for i in ranges:
  p=Path(f'临时{i}.yuv')
  if not p.exists():continue
  a,b=ranges[i]
  ts=list(range(a,min(b,a+p.stat().st_size//874800//25),10 if i in [2,3] else 6))
  im=Image.new('RGB',(960,math.ceil(len(ts)/8)*74));d=ImageDraw.Draw(im)
  with p.open('rb') as f:
   for k,t in enumerate(ts):
    f.seek((t-a)*25*874800);pic=av.VideoFrame.from_ndarray(np.frombuffer(f.read(874800),'uint8').reshape(810,1080),format='yuv420p').to_image()
    x=k%8*120;y=k//8*74;im.paste(pic.resize((120,60)),(x,y));d.text((x+42,y+59),str(t))
  im.save(f'素材{i}.jpg',quality=94)
