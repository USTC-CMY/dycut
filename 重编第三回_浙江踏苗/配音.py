import sqlite3,json,io,wave,base64,requests,time,concurrent.futures as cf,sys
from pathlib import Path
k=Path('../混剪库')
name='第三回_浙江踏苗_第二稿'
rows=[l.split(' | ') for l in (k/(name+'白桦分段.md')).read_text('utf8').splitlines() if l[:2].isdigit()]
body=[l for l in (k/(name+'.md')).read_text('utf8').split('## 01')[1].split('## 审稿依据')[0].splitlines()[1:] if l and not l.startswith(('【','>','#'))]
assert body==[r[1] for r in rows] and len(rows)==42
def gen(i):
 p=Path(f'白桦{i:02}.wav' if len(sys.argv)==1 else f'备选{i:02}.wav')
 if p.exists():return True
 num,t,g=rows[i-1]
 prompt='普通话男说书人，声音温厚清晰，像和熟人聊戏，语气自然有起伏。语速紧凑，严格只读正文一遍，不加词。'+g
 for j in range(3):
  try:
   data=dict(model='mimo-v2.5-tts',audio=dict(voice='白桦',format='wav'),messages=[dict(role='user',content=prompt),dict(role='assistant',content=t)])
   r=requests.post('https://api.xiaomimimo.com/v1/chat/completions',headers={'Authorization':'Bearer '+key},json=data,timeout=(12,110),allow_redirects=False)
   if r.status_code!=200:
    print(num,r.status_code,flush=True)
    if r.status_code in [400,401,402,403,404]:return False
   else:
    raw=base64.b64decode(r.json()['choices'][0]['message']['audio']['data'])
    with wave.open(io.BytesIO(raw)) as w:
     dur=w.getnframes()/w.getframerate()
     assert 1<dur<45 and w.getnchannels()==1
    p.write_bytes(raw);print(num,round(dur,2),flush=True);return True
  except Exception as e:print(num,type(e).__name__,flush=True)
  time.sleep(5*(j+1))
 return False
if __name__=='__main__':
 db=sqlite3.connect((Path.home()/'.cc-switch/cc-switch.db').as_uri()+'?mode=ro',uri=True)
 cfg=json.loads(db.execute("select settings_config from providers where name='Xiaomi MiMo' and app_type='codex'").fetchone()[0])
 assert 'api.xiaomimimo.com' in cfg['config']
 key=cfg['auth']['OPENAI_API_KEY']
 if len(sys.argv)>1:
  for i in sys.argv[1:]:gen(int(i))
  sys.exit()
 if not gen(1):sys.exit(1)
 with cf.ThreadPoolExecutor(3) as pool:
  for a in range(2,43,6):
   if not any(list(pool.map(gen,range(a,min(43,a+6))))):break
