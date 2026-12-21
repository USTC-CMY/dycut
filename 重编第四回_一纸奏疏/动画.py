from 两路入京 import *
red='#ae422b'
@lru_cache(None)
def page(s,sub):
 a=bg.copy();d=D.Draw(a,'RGBA')
 d.rectangle((54,187,1026,375),fill=ink)
 txt(a,540,259,s,82,silk,1);txt(a,540,339,sub,31,gold)
 d.rectangle((53,380,1027,1445),fill=(2,18,22,88))
 return a
@lru_cache(None)
def paper(w,h,word):
 a=sheet(w+42,h+48);d=D.Draw(a)
 d.rectangle((28,32,w+28,h+32),fill=(0,0,0,140))
 a=a.filter(F.GaussianBlur(6));d=D.Draw(a)
 d.rectangle((14,16,w+14,h+16),fill='#ddc69d',outline=gold,width=3)
 for y in range(17,h+16,3):d.line((15,y,w+12,y),fill=['#dcc397','#e6cfa4','#e1caa0'][y%7%3])
 d.rectangle((25,27,w+3,h+5),outline='#9a6447',width=2)
 txt(a,w/2+15,h/2+10,word,min(56,int((w-45)/len(word))),ink,3)
 return a
def drawpath(im,pts,t,col=gold):
 d=D.Draw(im);v=sat(t)*(len(pts)-1)
 q=int(v)
 if v<=0:return
 line=pts[:q+1]
 if q<len(pts)-1:line=line+[tuple((np.array(pts[q])+(v-q)*(np.array(pts[q+1])-pts[q])).astype(int))]
 if len(line)>1:d.line(line,col,5)
 x,y=line[-1];d.ellipse((x-8,y-8,x+8,y+8),col)
def words(im,x,y,s,size,z,col=silk):
 if z<=0:return
 b=sheet(size*(len(s)+2),size*2)
 txt(b,b.width//2,size,s,size,col,0,1)
 put(im,b,x,y+16*(1-ease(z)),ease(z))
def farm(t):
 a=page('桑田与田契','严 家 的 主 张   ·   示 意').copy();d=D.Draw(a,'RGBA')
 for k in range(40):
  x=180+((k*81+int(20*t))%710);y=757+k*10
  d.line((x,y,x+36,y),(170,220,194,80),2)
 for i in range(3):
  for j in range(3):
   x=535+(i-j)*141;y=622+(i+j)*79
   d.polygon([(x-131,y),(x,y-72),(x+131,y),(x+131,y+10),(x,y+87),(x-131,y+10)],'#422f25')
   d.polygon([(x-131,y),(x,y-72),(x+131,y),(x,y+72)],['#54735e','#537955','#456953'][(i+j)%3],outline=gold,width=2)
   for r in range(-3,4):d.line((x-72+16*r,y-32-9*r,x+53+16*r,y+39-9*r),'#789679',2)
   g=ease((t-7.72-.21*(i+j))/.89)
   for h in range(3):
    X=x+(h-1)*57;Y=y+13*(h%2);hh=int(9+43*g)
    d.line((X,Y+10,X,Y-hh),'#452b1d',5)
    for f in range(6):
     X1=X+int((8+11*g)*m.cos(f*2)+3*m.sin(t*2+h));Y1=Y-hh+int(12*m.sin(f*2))
     rr=int(4+12*g)
     d.ellipse((X1-rr,Y1-rr,X1+rr,Y1+rr),['#8fb364','#3f784a','#b7bc66'][f%3],outline='#bfd17e')
 for x in [243,832]:
  put(a,palace.resize((246,130)),x,1110)
  txt(a,x,1222,'农户' if x<500 else '丝绸大户',43,silk)
  d.ellipse((x-8,1274,x+8,1290),gold)
 d.line((246,1282,830,1282),gold,2)
 z=ease((t-11.2)/2.75)
 put(a,paper(210,100,'田  契').rotate(10*m.sin(z*6.28),expand=True),243+589*z,1355-57*m.sin(z*m.pi))
 if t<5:
  words(a,536,466,'散户的丝  →  小作坊',(42),1-ease((t-4)/.8))
 elif t<10.4:words(a,536,466,'改种桑树',50,(t-5)*1.6)
 else:words(a,536,466,'田归谁？',52,(t-10.4)*1.8,gold)
 return a
@lru_cache(None)
def face(rgb,i,t,x,y,r):
 a=rgb(i,t).crop((x-r,y-r,x+r,y+r)).resize((232,232),I.Resampling.LANCZOS)
 b=sheet(254,254);d=D.Draw(b);d.ellipse((2,2,251,251),ink,outline=gold,width=2)
 mask=I.new('L',(232,232));D.Draw(mask).ellipse((0,0,231,231),255)
 b.paste(a,(11,11),mask);d.ellipse((10,10,244,244),outline=gold,width=4)
 return b
def plan(n,t,rgb):
 a=page('当面 · 当时','严 嵩 的 盘 算   ·   两 种 可 能').copy();d=D.Draw(a,'RGBA')
 t+=17.96 if n==13 else 0
 for j,(x,title,idx,sec,cx,cy,r) in enumerate([(537,'严嵩',2,2390,645,220,168),(260,'嘉靖',3,463,554,166,154),(813,'裕王',2,2241,604,181,141)]):
  y=530 if j==0 else 869
  k=ease((t-j*.55+.4)/.8)
  put(a,face(rgb,idx,sec,cx,cy,r),x,y+38*(1-k),k)
  words(a,x,y+163,title,46,k)
 drawpath(a,[(403,544),(260,544),(260,725)],ease((t-1.2)/2.4))
 drawpath(a,[(673,544),(813,544),(813,725)],ease((t-1.8)/2.4))
 put(a,paper(211,112,'奏 疏'),537,890,1)
 if t<4.4:words(a,539,1225,'请皇上当场给旨意',52,t)
 elif t<23.8:
  for x,start,label,desc in [(293,4.4,'若准缓办','今年的绸子怎么交'),(777,11.6,'若仍照办','裕王此时可进言')]:
   p=ease((t-start)/.8)
   if p==0:continue
   hot=(x<500)==(t<11.6)
   d.rounded_rectangle((x-213,1111,x+213,1350),14,fill=(17,48,47,int(215*p)) if not hot else (101,40,28,int(235*p)),outline=gold,width=2)
   words(a,x,1185,label,48,p,gold)
   if x>500 and t>=17.96:desc='日后再拦就难了'
   words(a,x,1284,desc,38,(t-start-1.25)*1.6)
 else:
  drawpath(a,[(536,955),(536,1112)],ease((t-23.8)/1.2))
  words(a,537,1201,'有个前提',52,(t-24)*1.6,gold)
  words(a,537,1305,'得让皇上听完这道奏疏',42,(t-25.7)*1.3)
 return a
def brush(im,x,y,c):
 d=D.Draw(im)
 d.polygon([(x,y),(x+8,y-56),(x+48,y-33)],'#efe0bd',outline=gold)
 d.polygon([(x,y),(x+4,y-30),(x+24,y-16)],c)
 d.line((x+29,y-44,x+163,y-278),'#321f16',29)
 d.line((x+20,y-47,x+154,y-281),'#945638',6)
 for k in (0,1,7):
  d.line((x+15+16*k,y-54-28*k,x+43+16*k,y-38-28*k),gold,8)
def pens(n,t):
 if n==27:
  a=page('谁来批？','明 代 奏 章   ·   制 度 示 意').copy()
  for j,x in enumerate([312,756]):
   c=[ink,red][j]
   p=ease((t-[.3,2.4][j])/1.2)
   put(a,paper(334,600,' '),x,847,p)
   if p==0:continue
   d=D.Draw(a)
   for h in range(6):d.line((x-110+h*45,590,x-110+h*45,1096),'#c7a578',1)
   progress=ease((t-[4.4,8.75][j])/3.0)
   for u in range(4):
    for k in range(7):
     if (u*7+k)>=progress*28:continue
     xx=x+80-u*54;yy=635+k*60
     if u in [0,1,2,3] and k<4:
      label=[['内阁拟稿','小票墨书','呈请御览','候旨批答'],['皇帝裁定','朱笔批答','或命内监','奉旨照批']][j][u]
      txt(a,xx,yy+18,label[k],40,c,3)
   if progress<1 and t>=[3.1,8.05][j]:
    q=int(progress*28);brush(a,x+80-(q//7)*54,635+(q%7)*60,c)
   words(a,x,1220,['内阁拟稿','奉旨朱批'][j],41,(t-[4.5,8.8][j])*1.4)
   words(a,x,1332,['票 拟','批 红'][j],57,(t-[7.35,11][j])*1.6,gold)
  if t>14.18:
   k=ease((t-14.18)/3.3)
   d.rectangle((587,545,921,545+596*k),fill=(9,28,29,243))
   d.line((587,545+596*k,921,545+596*k),gold,4)
   if k<.97:brush(a,743+int(67*k),545+int(596*k),red)
   words(a,754,759,'非严世蕃',46,(k-.46)*4)
  return a
 a=page('两份文书','剧 中 实 际   ·   据 小 说 补 叙').copy()
 if t<7.5:
  x=535-int(211*ease((t-4.4)/1.2))
  put(a,paper(315,498,'奏  疏'),x,865)
  words(a,x,1200,'原疏无朱批',43,(t-2.6)*1.3,gold)
  put(a,paper(315,498,'驳  文'),772,865+48*(1-ease(t-5)),ease(t-5))
  words(a,772,1200,'内阁另行文',43,(t-5.35)*1.6,gold)
 else:
  put(a,paper(343,125,'严 世 蕃'),540,533)
  for j,x in enumerate([292,784]):
   u=t-[11,18.1][j]
   drawpath(a,[(540,609),(540,687),(x,687),(x,852)],ease((u+.9)/1.35),[jade,gold][j])
   put(a,paper(313,139,['私 信','公 文'][j]),x,921,ease((t-7.58-j*.7)/1.2))
   words(a,x,779,['罗龙文代写','严世蕃自拟'][j],34,(u+.15)*2)
   drawpath(a,[(x,1000),(x,1134)],ease((u-.3)/(2.6 if not j else .76)))
   words(a,x,1194,['郑泌昌 · 何茂才','胡宗宪'][j],43,(u-(2.1 if not j else 1))*2)
   words(a,x,1311,['毁堤淹田','驳回奏疏'][j],49,(u-(4.3 if not j else 1.6))*1.5,gold)
 return a
def draw(n,t,rgb):
 a=farm(t) if n==10 else plan(n,t,rgb) if n in [12,13] else pens(n,t)
 d=D.Draw(a,'RGBA')
 for x,y,v in specks:
  xx=x+16*m.sin(t*.6+v);yy=y-3*t
  d.ellipse((xx,yy,xx+3,yy+3),(250,204,114,int(85+65*m.cos(t+v))))
 return a
