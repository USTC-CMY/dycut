'use strict';
const $=id=>document.getElementById(id), esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const ch=c=>+c?'第 '+Number(c)+' 章':'楔子', num=r=>{let [c,i,j]=r.split(/[.-]/).map(Number);return c*1000+(j||i)};
const btn=(txt,act,arg='',cls='')=>'<button class="'+cls+'" data-do="'+act+'" data-arg="'+esc(arg)+'">'+esc(txt)+'</button>';
const time=t=>Math.floor(t/60)+':'+(t%60).toFixed(2).padStart(5,'0'), label=(c,i)=>ch(c)+' 第 '+i+' 段';
let book=[],mode=0,chosen='吕芳',cut=39283,ev=0,q='',page=0,filter='',clipq='',hits=[],full=()=>cut===39283;
const names=Object.fromEntries(people.map(p=>[p.name,p])), clips=Object.fromEntries(cues.map(r=>[r[0],r]));
const rows=p=>p.rows.filter(r=>r.end<=cut).sort((a,b)=>a.end-b.end), visible=()=>events.filter(e=>num(e[0])<=cut);
const refs=s=>s.split(',').map(a=>btn(a,'ref',a,'ref')).join(' ');
function shots(s){return s?'<div class="line">'+s.split(' ').map(k=>btn('▶ '+k+' '+clips[k][4],'play',k,'play')).join('')+'</div>':''}
function card(r,name=''){return '<article><div class="bar">'+(name?btn(name,'who',name,'sel'):'')+'<h3>'+esc(r.t)+'</h3><span class="right">'+refs(r.a)+'</span></div><p><strong>行动　</strong>'+esc(r.f)+'</p><p><span class="em">揣摩　</span>'+esc(r.h)+'</p><p><b>边界　</b>'+esc(r.w)+'</p>'+shots(r.k)+'</article>'}
function setLimit(c,i){c=Math.min(39,Math.max(0,+c));let z=book[c].length-1;i=Math.min(z,Math.max(1,Math.trunc(+i||z)));cut=c*1000+i;$('chapter').value=c;$('cap').value=i===z?'':i;$('cap').max=z;ev=Math.max(0,visible().length-1);if(!full()&&mode===3)mode=0;page=0;filter='';draw()}
function personMenu(){
 const list=people.filter(p=>[p.name,p.group,p.aka].join(' ').includes(filter));
 $('list').innerHTML=[...new Set(list.map(p=>p.group))].map(g=>'<div class="group">'+g+'</div>'+list.filter(p=>p.group===g).map(p=>btn(p.name+'　'+rows(p).length,'who',p.name,p.name===chosen?'sel':'')).join('')).join('')||'可到原著检索查称谓';
}
function timeline(p){
 const word=p.name==='淳安老丈'?'那老丈':p.name;
 const list=book.flatMap((ps,c)=>{
  if(c*1000>=cut||p.name==='淳安老丈'&&c!==12)return [];
  const n=ps.filter((s,i)=>c*1000+i<=cut&&s.includes(word)).length;
  if(!n)return [];
  return [btn((c||'楔')+' · '+n,'chapterHits',c,rows(p).some(r=>r.a.split(',').some(a=>a.startsWith(c+'.')))?'ref':'')];
 });
 return list.length?'<details class="box"><summary>逐章找素材　'+list.length+' 个章节单元提到“'+word+'”</summary><small>章号 · 正文命中段数。绿色表示已有分期卡取证。只认字面，提及可能是转述，别称请另搜。</small><div class="line">'+list.join('')+'</div></details>':'';
}
function chapterHits(c){
 const word=chosen==='淳安老丈'?'那老丈':chosen;
 let found=book[c].flatMap((s,i)=>{
  if(c*1000+i>cut||!s.includes(word))return [];
  const j=Math.max(0,s.indexOf(word)-22);
  return ['<p>'+refs(c+'.'+i)+' '+esc(s.slice(j,j+86)).replaceAll(word,'<mark>'+word+'</mark>')+'</p>']
 });
 pop(chosen+'　'+ch(c)+'　'+found.length+' 段','<p class="hint">点击段号打开上下文。返回本章请重新点章号。</p>'+found.join(''));
}
function draw(){
 let n=people.reduce((s,p)=>s+rows(p).length,0);
 $('stat').textContent='截至'+label(Math.floor(cut/1000),cut%1000)+'　'+n+' 条记录';
 $('tabs').innerHTML=['人物分期','同场对照','原著检索',...(full()?['第一集素材']:[])].map((x,i)=>btn(x,'mode',i,i===mode?'sel':'')).join('');
 const p=names[chosen],side=$('side'),main=$('body'),v=visible();
 if(mode===0){
 side.innerHTML='<input id="filter" placeholder="人名、别称或分组" value="'+esc(filter)+'"><div id="list"></div>';personMenu();
 $('filter').oninput=e=>{filter=e.target.value;personMenu()};
 const rs=rows(p),related=v.map((e,i)=>e[2].split(' ').includes(chosen)?btn(e[1],'event',i):'').join('');
 main.innerHTML='<div class="bar"><h2>'+chosen+'</h2><small>'+p.group+'　按当前事件判断立场</small>'+btn('检索正文','query',chosen==='淳安老丈'?'那老丈':chosen,'right')+'</div><div class="line">'+related+'</div><small>点击段号回看上下文。揣摩是解读，边界提醒哪些话还说不得。'+(full()?'':'只显示证据已齐的记录。剧版另有时序，回放按第一集原序。')+'</small>'+(rs.map(r=>card(r)).join('')||'<div class="box">到此处尚无完整分期卡，可检索原著中已有的线索。</div>');
 main.insertAdjacentHTML('beforeend',timeline(p));
 const details=main.querySelector('details');
 if(details)main.insertBefore(details,main.querySelector('article')||main.querySelector('div.box'));
 }else if(mode===1){
 side.innerHTML=v.map((e,i)=>btn(e[1],'event',i,i===ev?'sel':'')).join('')||'暂无完整对照';
 if(!v.length){main.innerHTML='请调至较后的段落。';return}
 const [a,t,ns,d,k]=v[ev],end=num(a);
 const role=n=>names[n]?btn(n,'who',n):esc(n);
 const arrows=relations[events.indexOf(v[ev])].map(([x,y,z,ref])=>'<div class="flow"><div>'+role(x)+'</div><div class="mid">'+esc(y)+' '+refs(ref)+'</div><div>'+role(z)+'</div></div>').join('');
 main.innerHTML='<h2>'+t+'</h2><div class="box"><div class="bar"><b>揭晓位置</b>'+refs(a)+btn('限定到这里','limit',a,'right')+'</div><p class="big">'+d+'</p>'+arrows+shots(k)+'</div><small>箭头表示话或动作指向谁，可跨场回看。下列是各人截至此处最近的完整记录，人物未必同场。点姓名可看前后变化。</small>'+ns.split(' ').map(n=>{let r=rows(names[n]).filter(r=>r.end<=end).at(-1);return r?card(r,n):btn(n+'　此前暂无完整卡','who',n)}).join('');
 }else if(mode===2){
 side.innerHTML='<h3>查原著</h3><p class="hint">按原文匹配。同段出现两个词，用空格隔开。称谓可能同名，命中不能当作出场或结盟。未建卡的小人物也能搜。</p><div class="line">'+['吕芳 磬','严嵩 爹','父亲 侍郎','主子','那老丈','催','扇','封口','沈一石'].map(w=>btn(w,'query',w)).join('')+'</div>';
 main.innerHTML='<div class="bar"><input type="search" id="search" placeholder="输入原文词句" value="'+esc(q)+'">'+btn('检索','find')+'</div><div id="hits"></div>'; $('search').onkeydown=e=>{if(e.key==='Enter')search()};search(false)
 }else{
 side.innerHTML='<h3>第一集素材</h3><p class="hint">N 为新增定位，R、Y 有独立片段，其余在代理片中定位。时间按第一集，出点不含。选段之间有重叠。</p>'+btn('只看新增','cfilter','N')+btn('全部','cfilter','')+'<p><a class="tag" href="第一集选段.csv">选段 CSV</a></p>';
 main.innerHTML='<input id="search" type="search" placeholder="按编号、人物或字幕检索" value="'+esc(clipq)+'"><div id="result"></div>';$('search').oninput=e=>{clipq=e.target.value;showClips()};showClips()
 }}
function search(reset=true){
 if(reset)page=0;q=$('search').value.trim();const ws=q.split(/\s+/);hits=[];
 if(q)book.forEach((ps,c)=>ps.forEach((s,i)=>{if(i&&c*1000+i<=cut&&ws.every(w=>s.includes(w)))hits.push([c,i,s])}));
 const list=hits.slice(page*18,page*18+18);$('hits').innerHTML='<div class="line">命中 '+hits.length+' 段　'+(page?btn('上页','page',page-1):'')+(hits.length>(page+1)*18?btn('下页','page',page+1):'')+'</div>'+list.map(([c,i,s])=>{let j=Math.max(0,s.indexOf(ws[0])-40);return '<article>'+refs(c+'.'+i)+' '+btn('读到本段','limit',c+'.'+i)+'<p>'+esc(s.slice(j,j+190)).replaceAll(esc(ws[0]),'<mark>'+esc(ws[0])+'</mark>')+'</p></article>'}).join('')
}
const captions=(a,b)=>subs.filter(([t,z])=>z>a&&t<b);
function showClips(){
 const items=cues.filter(([k,a,b,n,t])=>[k,n,t,...captions(a,b).map(r=>r[2])].join(' ').includes(clipq.trim()));
 $('result').innerHTML='<p>'+items.length+' 处</p>'+items.map(([k,a,b,n,t])=>'<div class="line">'+btn('▶ '+k,'play',k,'play')+esc(t)+' <small>'+esc(n)+'　'+time(a)+' 至 '+time(b)+'</small></div>').join('')
}
function pop(t,html){$('dt').textContent=t;$('pane').innerHTML=html;if(!$('dia').open)$('dia').showModal();$('dia').scrollTop=0}
function reference(a){
 let [c,i,j]=a.split(/[.-]/).map(Number);j=j||i;
 const max=Math.min(book[c].length-1,cut-c*1000);if(j>max)return;
 let start=Math.max(1,i-2),end=Math.min(max,j+2);
 pop(ch(c)+' · '+i+(j!==i?' 至 '+j:'')+' 段','<div class="line">'+(start>1?btn('向前读','ref',c+'.'+(start-1)):'')+btn('以此为截止','limit',c+'.'+j)+(end<max?btn('往后读','ref',c+'.'+(end+1)):'')+'</div><div id="textpart">'+book[c].slice(start,end+1).map((s,x)=>'<p class="'+(start+x>=i&&start+x<=j?'now':'')+'"><small>'+(start+x)+'　</small>'+esc(s)+'</p>').join('')+'</div>')
}
function play(k){
 const [,a,b,n,t]=clips[k],solo=/^[RY]/.test(k);
 pop(k+'　'+t,'<video id="player" playsinline controls preload="metadata"></video><div class="bar"><small>'+esc(n)+'　E01　'+time(a)+' 至 '+time(b)+'</small>'+btn('重播','play',k)+(solo?'<a class="tag" href="../御前入场/片段/'+k+'.mp4">独立片段</a>':'')+'</div><p class="hint" id="msg">代理片预览，精剪按母片回核。下列为时间重叠的字幕。</p>'+captions(a,b).map(([t,z,s])=>'<div><small>'+time(t)+'　</small>'+esc(s)+'</div>').join(''));
 const v=$('player');v.onloadedmetadata=()=>{v.currentTime=a;v.play().catch(()=>{if(v.isConnected)$('msg').textContent='点播放器开始预览'})};v.onerror=()=>{$('msg').textContent='请检查混剪库下的素材/E01.mp4'};v.ontimeupdate=()=>{if(v.currentTime>=b)v.pause()};v.src='../素材/E01.mp4#t='+a+','+b
}
$('close').onclick=()=>$('dia').close();$('dia').onclose=()=>{$('pane').innerHTML=''};
document.addEventListener('click',e=>{
 const el=e.target.closest('button[data-do]');if(!el)return;
 const {do:act,arg}=el.dataset;
 if(act==='chapterHits')return chapterHits(+arg);
 if(act==='ref')return reference(arg);if(act==='play')return play(arg);
 if(act==='find')return search();if(act==='limit'){$('dia').close();let [c,i]=arg.split('.');return setLimit(c,i)}
 if(act==='who'){chosen=arg;mode=0;filter=''}
 if(act==='event'){ev=+arg;mode=1}
 if(act==='mode'){mode=+arg;if(mode===2&&!q)q=chosen}
 if(act==='page')page=+arg;
 if(act==='query'){mode=2;page=0;q=arg}
 if(act==='cfilter')clipq=arg;
 draw();scrollTo(0,0);
});
async function init(){
 if(原文包.length!==40)throw Error('底本文件未齐');
 book=await Promise.all(原文包.map(async s=>JSON.parse(await new Response(new Blob([Uint8Array.from(atob(s),x=>x.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).text())));
 let count=book.reduce((n,p)=>n+p.length-1,0);
 if(count!==15119)throw Error('正文数量不符');
 $('chapter').innerHTML=book.map((p,c)=>'<option value="'+c+'">'+ch(c)+'</option>').join('');
 $('chapter').onchange=()=>{$('cap').value='';$('cap').max=book[+$('chapter').value].length-1};
 $('go').onclick=()=>setLimit($('chapter').value,$('cap').value);
 $('cap').onkeydown=e=>{if(e.key==='Enter')$('go').click()};
 $('all').onclick=()=>setLimit(39);$('early').onclick=()=>setLimit(1,185);
 $('status').textContent=people.length+' 人　·　'+events.length+' 组对照　·　'+count.toLocaleString()+' 段正文　·　'+cues.length+' 个选段';
 setLimit(1,185);
}
init().catch(e=>{$('status').textContent='底本打开失败，请用新版 Edge 打开并保留底本目录。'+e.message;console.error(e)})
