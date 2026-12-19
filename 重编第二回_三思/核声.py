import os,sys,tempfile,json,wave,difflib,re,runpy,hashlib
from pathlib import Path
import numpy as np,sherpa_onnx,imageio_ffmpeg,subprocess
os.chdir(Path(__file__).resolve().parent)
d=Path(tempfile.gettempdir())/'ming_baihua_models'
p=d/'model.int8.onnx'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='3ef6c19369b912f7caf3cef8e545c5ccd1a33d9d7ec792a46668dc41c4b229ec'
rec=sherpa_onnx.OfflineRecognizer.from_paraformer(paraformer=str(p),tokens=str(d/'tokens.txt'),num_threads=2)
rows=runpy.run_path('../混剪库/第二回_白桦指令02.py')['preview']()
def plain(s):return re.sub('[^一-鿿]','',s)
for i,r in enumerate(rows,1):
 w=Path(f'白桦{i:02}.wav')
 if not w.exists():print('missing',i);continue
 out=w.with_suffix('.json')
 if out.exists() and out.stat().st_mtime>w.stat().st_mtime:continue
 a=np.frombuffer(subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',str(w),'-f','f32le','-ar','16000','-ac','1','-']),'<f4')
 s=rec.create_stream();s.accept_waveform(16000,a);rec.decode_stream(s)
 t=r['messages'][1]['content'];v=s.result.text
 score=difflib.SequenceMatcher(None,plain(t),plain(v)).ratio()
 out.write_text(json.dumps([v,s.result.timestamps,round(score,3),t],ensure_ascii=False),encoding='utf8')
 print(i,round(score,2),v if score<.91 else '',flush=True)
