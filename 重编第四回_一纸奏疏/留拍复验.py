from 留拍 import *
def lines(file):
 data=Path(file).read_text('utf8').strip().split('\n\n')
 times=[l.splitlines()[1].split(' --> ') for l in data]
 assert all(a<b for a,b in times) and all(b<=c for (_,b),(c,_) in zip(times,times[1:]))
 return [l.splitlines()[2:] for l in data]
assert lines('成片.srt')==lines('留拍版.srt')
def gaps(file):
 with wave.open(file) as w:a=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,480).astype(float)
 return np.mean(a*a,1)>32768**2*1e-4
x,y=gaps('混音.wav'),gaps('留拍.wav')
report=['原版秒\t新版秒\t增加秒\t原混音低电平秒\t新混音低电平秒']
def gap(a,i):
 return (np.argmax(a[i:])+np.argmax(a[i-1::-1]))/100
for p,k in sorted(extra.items()):
 i=p*4+{5527:52,2408:-6,7685:8}.get(p,0)
 a=gap(x,i);b=gap(y,i+4*(shifted(p)-p))
 assert abs(b-a-k/25)<.011
 report.append(f'{p/25}\t{(shifted(p)-k)/25}\t{k/25}\t{a}\t{b}')
Path('留拍检查.tsv').write_text('\n'.join(report),'utf-8-sig')
pic=Image.new('RGB',(1080,1440))
with av.open(str(out)) as f:
 for j,t in enumerate([97,223.2,310.6,645.6,664,686.1,795.6,797.6,799.6,802]):
  f.seek(int(t*1e6))
  v=next(v for v in f.decode(video=0) if v.time>=t-.001)
  pic.paste(v.reformat(270,480,'rgb24').to_image(),(j%4*270,j//4*480))
pic.save('留拍复验.jpg',quality=92)
