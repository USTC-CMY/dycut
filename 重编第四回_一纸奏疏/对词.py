from 白桦合成 import *
import numpy as np,sherpa_onnx,tempfile,imageio_ffmpeg,subprocess,difflib
d=Path(tempfile.gettempdir())/'ming_baihua_models'
p=d/'model.int8.onnx'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='3ef6c19369b912f7caf3cef8e545c5ccd1a33d9d7ec792a46668dc41c4b229ec'
rec=sherpa_onnx.OfflineRecognizer.from_paraformer(paraformer=str(p),tokens=str(d/'tokens.txt'),num_threads=3)
for i,(_,g,_,t) in enumerate(rows,1):
 w=wav(i);out=w.with_suffix('.json')
 if not w.exists() or (out.exists() and out.stat().st_mtime>w.stat().st_mtime):continue
 a=np.frombuffer(subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',str(w),'-f','f32le','-ar','16000','-ac','1','-']),'<f4')
 s=rec.create_stream();s.accept_waveform(16000,a);rec.decode_stream(s)
 v=s.result.text;plain=re.sub('[^一-鿿]','',t)
 sm=difflib.SequenceMatcher(None,plain,v)
 diff=[(plain[a:b],v[c:d]) for op,a,b,c,d in sm.get_opcodes() if op!='equal']
 out.write_text(json.dumps([v,s.result.timestamps,round(sm.ratio(),3),t,diff],ensure_ascii=False),encoding='utf8')
 print(i,round(sm.ratio(),2),diff,flush=True)
