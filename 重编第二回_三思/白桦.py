from pathlib import Path
import os
import runpy,sqlite3,json,requests,base64,wave,io,time,concurrent.futures as cf
out=Path(__file__).resolve().parent
rows=runpy.run_path(str(out.parent/'混剪库/第二回_白桦指令02.py'))['preview']()
db=sqlite3.connect((Path.home()/'.cc-switch/cc-switch.db').as_uri()+'?mode=ro',uri=True)
cfg=json.loads(db.execute("select settings_config from providers where name='Xiaomi MiMo' and app_type='codex'").fetchone()[0])
assert 'api.xiaomimimo.com' in cfg['config']
key=cfg['auth']['OPENAI_API_KEY']
def create(i):
 p=out/f'白桦{i:02}.wav'
 if p.exists():
  if str(i) not in os.getenv('REDO','').split():return True
  rows[i-1]['messages'][0]['content']='自然温厚男说书人，普通话，语速紧凑，清晰克制，严格按正文读一遍，禁止添加字词，末尾立即停止。'
 for j in range(3):
  try:
   r=requests.post('https://api.xiaomimimo.com/v1/chat/completions',headers={'Authorization':'Bearer '+key},json=rows[i-1],timeout=(10,90),allow_redirects=False)
   if r.status_code!=200:
    print(i,r.status_code,flush=True)
    if r.status_code in [400,401,402,403,404]:return False
   else:
    raw=base64.b64decode(r.json()['choices'][0]['message']['audio']['data'])
    with wave.open(io.BytesIO(raw)) as w:
     t=w.getnframes()/w.getframerate()
     assert 1<t<35 and w.getnchannels()==1
    p.write_bytes(raw)
    print(i,round(t,2),flush=True)
    return True
  except Exception as e:print(i,type(e).__name__,flush=True)
  time.sleep(4+j*5)
 return False
if create(1):
 with cf.ThreadPoolExecutor(3) as pool:
  for a in range(2,43,6):
   if not any(list(pool.map(create,range(a,min(a+6,43))))):break
