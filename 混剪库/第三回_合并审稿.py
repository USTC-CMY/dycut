"""在本地合并第三回主稿、镜头提示与分段，不调用配音或读取媒体。"""
from pathlib import Path
import html,re,sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
import 审片 as check
stem=root/'第三回_浙江踏苗_第二稿'
script=stem.with_suffix('.md').read_text('utf8')
voices=[line.split(' | ') for line in stem.with_name(stem.name+'白桦分段.md').read_text('utf8').splitlines() if line[:2].isdigit()]
subs={i:check.srt(root/f'素材/E0{i}.srt') for i in (1,2)}
clips=[x for _,items in check.sections(stem.with_suffix('.md')) for x in items if isinstance(x,dict)]
for x in clips:
    z=[u for u in subs[int(x['who'][1])] if x['a']<=u[0] and u[1]<=x['b']]
    assert z and z[0][0]==x['a'] and z[-1][1]==x['b'] and check.clean(x['text'])==check.clean(''.join(q[2] for q in z)),x
out=['''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>第三回 · 第二稿审阅</title>
<style>body{margin:0;background:#f5f1e7;color:#282824;font:18px/1.85 "Microsoft YaHei",sans-serif}main,nav{max-width:850px;margin:auto;padding:0 5vw}header{position:sticky;top:0;background:#173c39;color:#fae7bc;padding:12px 0}nav{display:flex;align-items:center;gap:14px;flex-wrap:wrap;font-size:15px}a{color:inherit}h1,h2{font-family:STKaiti,serif;line-height:1.5}h1{font-size:34px}h2{border-top:1px solid #c9beaa;padding-top:28px;margin-top:46px;scroll-margin-top:115px}aside,small{font-size:15px;color:#50605b}article{background:#fffdf7;border-left:4px solid #aa462f;padding:14px 20px;margin:18px 0}b{font-size:14px;color:#9d3925}blockquote{color:#1c5149;margin:14px 0 20px;padding:0 20px;border-left:2px solid #468275}details{font-size:15px;color:#76533a}summary{cursor:pointer}button{color:inherit;background:transparent;border:1px solid #ab966c;padding:6px 10px;cursor:pointer}main{padding-bottom:100px}</style>
<header><nav>第三回　第二稿 '''+''.join(f'<a href="#s{i:02}">{i:02}</a>' for i in range(1,7))+'''<button onclick="document.querySelectorAll('details').forEach(d=>d.open=!this.show);this.show=!this.show">展开或收起读法</button></nav></header><main>''']
n=0
for paragraph in script.split('## 审稿依据')[0].strip().split('\n\n'):
    t=html.escape(paragraph.strip())
    if not t:continue
    if t.startswith('# '):out.append(f'<h1>{t[2:]}</h1>')
    elif t.startswith('## '):out.append(f'<h2 id="s{t[3:5]}">{t[3:]}</h2>')
    elif t.startswith('【原声'):out.append(f'<small>{t}</small>')
    elif t.startswith('&gt;'):out.append('<blockquote>'+t.replace('&gt; ','').replace('\n','<br>')+'</blockquote>')
    elif t.startswith(('【画面】','第二稿','【声音】')):out.append(f'<aside>{t}</aside>')
    else:
        for line in paragraph.strip().splitlines():
            num,body,style=voices[n]
            assert line==body and int(num)==n+1, (line,num)
            out.append(f'<article><b>解说 {num}</b><br>{html.escape(body)}<details><summary>白桦读法</summary>{html.escape(style)}</details></article>')
            n+=1
assert n==len(voices)
out.append('<footer>审稿依据<br>'+html.escape(script.split('## 审稿依据，不入配音')[-1])+'</footer></main></html>')
dest=stem.with_name(stem.name+'合并审阅.html')
dest.write_text('\n'.join(out),'utf8')
print(n,len(clips),dest.stat().st_size)
