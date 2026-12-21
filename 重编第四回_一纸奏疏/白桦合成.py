import sqlite3,json,io,wave,base64,requests,time,concurrent.futures as cf,sys,re,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from 配音替读 import 合成文本
src=P.parent/'混剪库/第四回_奏疏第三稿.md'
text=src.read_text('utf8')
rows=re.findall(r'【声音】(\d+)　([^｜]+)｜尾留([0-9.]+)秒\n([^\n]+)',text)
assert len(rows)==34 and [int(i) for i,*_ in rows]==list(range(1,35))
def wav(i):return P/f'白桦{i:02}.wav'
def gen(i):
 num,g,pause,t=rows[i-1]
 t=合成文本(t)[0]
 prompt='普通话男说书人，声音温厚清晰，像和熟人聊戏，语气自然有起伏。语速紧凑，严格只读正文一遍，不加词。'+g
 p=wav(i)
 h=hashlib.sha256((t+prompt).encode()).hexdigest()
 if p.exists() and p.with_suffix('.sha256').read_text()==h:return True
 for j in range(3):
  try:
   data=dict(model='mimo-v2.5-tts',audio=dict(voice='白桦',format='wav'),messages=[dict(role='user',content=prompt),dict(role='assistant',content=t)])
   r=requests.post('https://api.xiaomimimo.com/v1/chat/completions',headers={'Authorization':'Bearer '+key},json=data,timeout=(12,105),allow_redirects=False)
   if r.status_code!=200:
    print(num,r.status_code,flush=True)
    if r.status_code in [400,401,402,403,404]:return False
   else:
    raw=base64.b64decode(r.json()['choices'][0]['message']['audio']['data'])
    with wave.open(io.BytesIO(raw)) as w:
     dur=w.getnframes()/w.getframerate()
     assert 1<dur<48 and w.getnchannels()==1
    p.write_bytes(raw);p.with_suffix('.sha256').write_text(h)
    print(num,round(dur,2),flush=True);return True
  except Exception as e:print(num,type(e).__name__,flush=True)
  time.sleep(4*(j+1))
 return False
if __name__=='__main__':
 db=sqlite3.connect((Path.home()/'.cc-switch/cc-switch.db').as_uri()+'?mode=ro',uri=True)
 cfg=json.loads(db.execute("select settings_config from providers where name='Xiaomi MiMo' and app_type='codex'").fetchone()[0])
 assert 'api.xiaomimimo.com' in cfg['config']
 key=cfg['auth']['OPENAI_API_KEY']
 if len(sys.argv)>1:
  for i in map(int,sys.argv[1:]):
   for suffix in ['.wav','.sha256','.json']:
    p=wav(i).with_suffix(suffix)
    if p.exists():p.rename(p.with_name(p.stem+str(time.time_ns())+'.bak'+suffix))
   gen(i)
  sys.exit()
 if not gen(1):sys.exit(1)
 with cf.ThreadPoolExecutor(3) as pool:
  for a in range(2,35,6):
   if not any(list(pool.map(gen,range(a,min(35,a+6))))):break
