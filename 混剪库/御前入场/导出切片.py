"""默认从第一集代理片生成看片素材。加 --hd 直接读用户 MKV，导出 1920x960。已有文件不覆盖。"""
import csv, subprocess, sys
from pathlib import Path
root = Path(__file__).resolve().parent
ff = root.parents[1] / '本地试训_A01/bin/ffmpeg.exe'
hd = '--hd' in sys.argv
src = (root.parents[2] / '[大明王朝1566].Ming.Dynasty.in.1566.S01E01.2007.V2.2160p.WEB-DL.H265.10bit.AAC-OurTV.mkv') if hd else (root.parent / '素材/E01.mp4')
out = root / ('高清' if hd else '片段')
out.mkdir(exist_ok=True)
with (root / '选段.csv').open(encoding='utf-8-sig') as f:
    rows = list(csv.reader(f))[1:]
for code, start, end, i, j, who, title in rows:
    if sys.argv[1:] and code not in sys.argv and any(x[0] in sys.argv for x in rows):
        continue
    dest = out / (code+'.mp4')
    if dest.exists():
        print('已存在', dest.name)
        continue
    n = int(j)-int(i)
    assert round(float(start)*25)==int(i) and round(float(end)*25)==int(j)
    temp = dest.with_suffix('.part.mp4')
    subprocess.run([str(ff),'-nostdin','-v','error','-n','-ss',start,'-i',str(src),'-t',str(n/25),
        '-map','0:v:0','-map','0:a:0','-vf',('scale=1920:960,' if hd else '')+'format=yuv420p',
        '-c:v','libx264','-threads','6','-preset','veryfast','-crf','16','-c:a','aac','-b:a','160k',
        '-movflags','+faststart',str(temp)],check=True)
    temp.rename(dest)
    print(code,n,title,flush=True)
