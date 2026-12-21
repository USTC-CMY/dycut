from pathlib import Path
import sys,av,numpy as np
from PIL import Image,ImageDraw
ep=int(sys.argv[1]);start=805 if ep==2 else 2400
p=Path(f'{ep}.yuv')
frames=p.stat().st_size//874800
src=np.memmap(p,mode='r',dtype='uint8',shape=(frames,810,1080))
a=list(range(int(sys.argv[2]),min(start+frames//25,int(sys.argv[3])),int(sys.argv[4])))
b=Image.new('RGB',(1000,94*((len(a)+5)//6)))
d=ImageDraw.Draw(b)
for j,t in enumerate(a):
 im=av.VideoFrame.from_ndarray(src[(t-start)*25].copy(),format='yuv420p').to_image().resize((165,82))
 x=j%6*166;y=j//6*94;b.paste(im,(x,y));d.text((x,y+80),str(t))
b.save(f'{a[0]}.jpg',quality=88)
