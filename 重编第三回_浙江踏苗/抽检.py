from 时间线 import *
from PIL import Image,ImageDraw
import av
E=json.loads(Path('时间线.json').read_text('utf8'))
p=Path('第三回_浙江踏苗_白桦版.mp4')
c=av.open(str(p))
v=c.streams.video[0]
v.thread_type='AUTO'
board=Image.new('RGB',(1350,1440))
for j,t in enumerate([.25,6,18,31,93,246,329,437,531,599,666,756,863,873,899.8]):
 c.seek(int(t/v.time_base),stream=v)
 fr=next(f for f in c.decode(video=0) if f.time>=t)
 im=fr.to_image().resize((270,480))
 board.paste(im,(j%5*270,j//5*480))
board.save('成片抽检.jpg',quality=92)
with Path('备剪表.tsv').open('w',encoding='utf-8-sig') as f:
 print('章节','声音','成片起','成片止','集号/镜头起秒/帧数','字幕',sep='\t',file=f)
 for ch,n,pos,count,vs,cap in E:
  print(ch+1,('解说' if n>0 else '原声')+str(abs(n)),stamp(pos/25),stamp((pos+count)/25),vs,' '.join(x[2] for x in cap),sep='\t',file=f)
print('抽样15帧',len(E))
