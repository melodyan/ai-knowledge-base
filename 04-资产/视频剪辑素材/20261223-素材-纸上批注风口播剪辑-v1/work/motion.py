from design import *
from timeline import *
import av,math
def clamp(x):return min(1,max(0,x))
def ease(x):return 1-(1-clamp(x))**3
def smooth(x):
 u=clamp(x);return u*u*(3-2*u)
def pop(x):
 v=clamp(x)-1
 return 1+2.36*v**3+1.36*v*v
def show(im,art,x,y,t,delay=0,d=.26,dist=62):
 p=(t-delay)/d
 if p<=0:return
 v=pop(p)
 if p<1:
  s=.9+.1*v
  art=art.resize((int(art.width*s),int(art.height*s)),FAST)
 put(im,art,x,y+dist*(1-v),fade=clamp(3*p))
@cache
def subart(txt):
 special=txt in ['*都没有*','*假装*','*推进*']
 ls=[label(a,94 if special else 68,GOLD if i%2 else '#FFFFFF',weight=900,stroke=5,edge='#0D131A',space=-1) for i,a in enumerate(txt.split('*')) if a.strip()]
 width=sum(p.width for p in ls)+4*(len(ls)-1)
 im=blank(width+24,228);x=12
 for p in ls:
  put(im,p,x+p.width/2,114);x+=p.width+4
 im=im.crop(im.getbbox())
 if im.width>866:im=scale(im,866/im.width)
 return shade(im,c='#06101A',alpha=.72,blur=6,dy=7)
@cache
def fade():
 im=Image.new('RGBA',(1080,612),'#0F1822')
 a=np.interp(np.arange(612),[0,185,360,611],[0,69,86,62]).astype('uint8')
 im.putalpha(Image.fromarray(a[:,None]).resize((1080,612)));return im
@cache
def tag(l,r):
 a=textart(l,68,LIGHT,900,'cn',-2)
 b=textart(r,71,INK,900,'cn',-2)
 ww=a.width+b.width+128
 im=rrect(ww,124,10,INK)
 put(im,a,35+a.width/2,62)
 put(im,rrect(b.width+54,106,6,GOLD),ww-36-b.width/2,62)
 put(im,b,ww-36-b.width/2,62)
 if ww>890:im=scale(im,890/ww)
 return shade(turn(im,2.2),alpha=.23,dy=9,blur=6)
@cache
def rule(n,t):
 a=textart(t,72,INK,900,'cn',-2);im=rrect(177+a.width,126,9,LIGHT)
 put(im,rrect(115,112,6,RED),65,63);write(im,'0'+str(n),65,63,64,LIGHT,900,'en',-2)
 put(im,a,143+a.width/2,62)
 return shade(turn(im,2),alpha=.26,dy=8,blur=6)
@cache
def motif(n,light=False):
 a=blank(860,76);c=LIGHT if light else INK;d=ImageDraw.Draw(a)
 d.line((3,67,857,67),c,3)
 u=textart(n,42,c,800,'cn',2);put(a,u,5+u.width/2,26)
 for j in range(7):d.line((725+j*19,9,704+j*19,44),RED,9)
 return a
@cache
def slab(title,z=83):
 return marker(title,z,INK,LIGHT,2,48,26)
def under(im,x,y,w,t,col=RED):
 p=ease(t/.26)
 if p>0:
  a=strike(w,col)
  put(im,a.crop((0,0,max(1,int(p*w)),a.height)),x-w/2,y-27,False)
def wheel(im,x,y,w,c,angle,n=12):
 put(im,gear(w,c,n).rotate(angle,FAST),x,y)
def delete(im,t):
 show(im,motif('工具箱    /    清理记录'),540,276,t)
 show(im,textart('六七个小工具',108,INK),540,464,t,.03)
 # a bin with a front lip. Moving cogs disappear under the rim
 for j,(x,y,sz,col) in enumerate([(308,750,212,INK),(527,697,188,RED),(727,782,209,INK),(426,892,137,RED),(625,922,122,INK),(816,626,98,RED)]):
  p=clamp((t-1.29-.053*j)/.49)
  if t>.03+j*.047 and p<1:
   side=round(sz*max(.12,ease((t-.03-j*.047)/.23)*(1-p*.73)))
   a=gear(sz,col,10).resize((side,side),FAST).rotate(26*t*(-1)**j+110*p,FAST)
   put(im,a,x+(540-x)*p,y+(1081-y)*p**1.8)
 show(im,binart(375),540,1141+14*math.sin(max(0,t-1.99)*22)*math.exp(-5*max(0,t-1.99)),t,.05)
 under(im,540,475,775,t-1.65)
 show(im,marker('全 删 了',129,RED,LIGHT,6,62,34),540,759,t,1.94,.22)
@cache
def row(t,idx,ww=808):
 a=blank(ww,138);d=ImageDraw.Draw(a)
 write(a,f'{idx:02}',59,63,52,RED,900,'mono')
 title=textart(t,69,INK,850);put(a,title,139+title.width/2,61)
 d.line((3,132,ww-4,132),'#A6A490',2)
 d.rounded_rectangle((ww-102,27,ww-31,97),7,outline=INK,width=6)
 return a
def checklist(im,t,empty=False):
 show(im,motif('今日复盘    /    内容进度' if empty else '工具箱    /    功能检查'),540,263,t)
 show(im,textart('正事做了吗？' if empty else '这四步都跑通了',98),540,451,t,.03)
 labels=['日更','复盘'] if empty else ['采集','转写','改写','自动剪辑']
 for j,v in enumerate(labels):
  q=[.58,1.49][j] if empty else [-.10,.56,1.21,1.8][j]
  y=724+j*192 if empty else 651+j*171
  show(im,row(v,j+1),540,y,t,q,.2)
  if not empty:show(im,tick(104),880,y-15,t,q+.24,.17)
 if empty:
  for j in range(2):show(im,cross(92),877,717+j*192,t,2.91+j*.12,.19)
  show(im,marker('完成 0 项',94,RED,LIGHT,5,53,28),540,1150,t,2.96,.22)
 else:under(im,540,524,636,t-2.80)
@cache
def timepanel(other):
 a=rrect(874,351,18,PAPER if other else '#34434B')
 fg=INK if other else PAPER
 write(a,'开源产品 · 实际启动' if other else '自己写代码 · 个人估计',437,78,54,fg,740)
 write(a,'10 分钟' if other else '两三天',437,224,144,RED if other else LIGHT)
 return shade(a,alpha=.26,dy=12,blur=9)
def times(im,t):
 show(im,motif('同一个工作台   /   只谈代码模块',True),540,280,t)
 show(im,timepanel(False),540,597,t,.17,.35)
 if t<4.1:
  wheel(im,540,1065,204,GOLD,235*t,10)
 else:
  show(im,timepanel(True),540,1044,t,4.06,.32)
  under(im,540,1213,488,t-6.35,GOLD)
  show(im,textart('跑起来，仍有细节要适配',43,PAPER,700),540,1300,t,6.45)
def rules(im,t):
 show(im,textart('给我和 AI 的',79,LIGHT),540,343,t,.02)
 show(im,textart('三条死规矩',128,GOLD),540,533,t,.04,.31)
 for i,s in enumerate(['先找成品','接受八十分','只修真痛点']):
  show(im,rule(i+1,s),540,798+i*191,t,.13+i*.39,.23)
@cache
def searchbar():
 a=rrect(888,176,16,LIGHT,INK,5);d=ImageDraw.Draw(a)
 d.ellipse((57,46,117,106),outline=INK,width=10)
 d.line((108,99,143,135),INK,11)
 return shade(a,alpha=.17,blur=8,dy=13)
def lookup(im,t):
 show(im,motif('01    /    写代码之前'),540,279,t)
 show(im,textart('先找现成的',110),540,483,t,.05)
 show(im,searchbar(),540,754,t,.16)
 n=min(6,max(0,int((t-.33)*5)))
 if n:
  a=textart('开源同类项目'[:n],70,INK)
  put(im,a,285+a.width/2,749)
  if int(t*3)%2==0 and t<3:ImageDraw.Draw(im).line((296+a.width,708,296+a.width,790),RED,width=7)
 for i,s in enumerate(['GitHub','抖音','其他平台']):
  show(im,marker(s,54,INK if i!=1 else RED,LIGHT,3-i*3,29,24),[249,523,802][i],983,t,[2.42,3.62,4.44][i],.25)
 show(im,textart('确实找不到，再动手写。',60,RED),540,1203,t,5.77)
def good(im,t):
 show(im,motif('02   /   先让核心功能跑通',True),540,260,t)
 show(im,textart('够用，就开工',102,PAPER),540,472,t,.03)
 p=ease((t-.15)/1.79)
 if t>.12:
  write(im,str(round(p*80)),457,799,253,GOLD,900,'en',-7);write(im,'分',721,855,106,LIGHT)
 for j in range(10):
  show(im,rrect_cached(j<round(p*8)),185+j*79,1037,t,.08+j*.045,.21)
 show(im,textart('剩下的细节，用起来再看。',52,LIGHT,760),540,1224,t,2.39)
@cache
def rrect_cached(on):return rrect(62,112,6,GOLD if on else '#445365')
def jam(im,t):
 show(im,motif('03   /   先用，再改'),540,277,t)
 show(im,textart('只修卡住的那一步',93),540,484,t,.035)
 for j in range(3):
  x=277+263*j
  c=RED if j==1 and t<2.35 else INK
  angle=112*min(t,.73)+(math.sin(28*t)*3 if t>.73 and t<2.36 else 0)+146*max(t-2.35,0)
  wheel(im,x,863,282,c,(angle if j!=1 else -angle+15))
 show(im,marker('卡住',64,RED,LIGHT,3),540,1178,t,.79) if t<2.35 else show(im,marker('再动手改',64,INK,GOLD,3),540,1178,t,2.35)
def truth(im,t):
 show(im,motif('复盘   /   时间花在哪儿了？',True),540,292,t)
 wheel(im,540,693,548,'#34444C',min(3.57,t)*134)
 show(im,textart('假装推进',143,LIGHT),540,701,t,1.16)
 under(im,540,712,682,t-3.08)
 show(im,marker('逃避主线',136,RED,LIGHT,3,40,29),540,1083,t,3.42,.24)
SCREENS=[('删除工具',ts['gone'],ts['why'],'paper',delete),('四项打勾',ts['stack'],ts['proud'],'paper',checklist),('两种用时',ts['build'],ts['flaw'],'black',times),('两项未做',ts['zero'],ts['oath'],'paper',lambda im,t:checklist(im,t,True)),('规矩目录',ts['three'],ts['first'],'black',rules),('先找成品',ts['remind'],ts['before'],'paper',lookup),('八十分',ts['works'],106.35,'black',good),('痛点齿轮',ts['pain'],ts['end'],'paper',jam),('主线反思',119.37,ts['ask'],'black',truth)]
# type, start, stop, x, y, l, r
HEAD=[('双色条',0,ts['gone'],536,198,'AI 写的工具','全删了'),('黑纸条',10.47,ts['idea'],535,203,'发现开源替代方案',''),('双色条',22.96,ts['better'],540,192,'这些功能','早就有了'),('黑纸条',ts['scope'],ts['build'],540,201,'只算代码模块',''),('双色条',44.10,ts['easy'],540,206,'核心流程','能用'),('黑纸条',53.58,ts['loop'],540,207,'忙了一整天',''),('拟声',60.21,61.37,534,198,'再跑一遍…',''),('红纸条',61.37,ts['goal'],534,198,'马上就通了！',''),('编号',ts['first'],ts['prompt'],540,203,'1','先找成品'),('黑纸条',ts['prompt'],85.05,540,206,'给 AI 加一条前置规则',''),('编号',ts['second'],ts['works'],540,203,'2','接受八十分'),('编号',108.51,ts['pain'],540,204,'3','只修真痛点'),('双色条',ts['ask']+.77,ts['out'],540,209,'你的工具','吃灰了吗？'),('黑纸条',ts['out'],131.50,540,188,'把时间还给主线','')]
@cache
def top(k,a,b):
 if k=='双色条':return tag(a,b)
 if k=='编号':return rule(int(a),b)
 if k=='红纸条':return marker(a,68,RED,LIGHT,-2)
 if k=='拟声':return marker(a,69,INK,GOLD,3)
 return marker(a,63,INK,LIGHT,2)
PUSH=['open','proud','easy','loop','goal','first','third','end','ask']
PULL=['idea','already','flaw','oath','prompt','works']
def render(im,i):
 t=i/30+.00001
 name=next(s for s in scenes if s.frame<=i<s.frame+s.count)
 a,b,txt,n=next(v for v in subs if v[0]<=t<v[1])
 for k,start,stop,mode,fn in SCREENS:
  if start<=t<stop:
   im=bg(mode).copy();fn(im,t-start);break
 else:
  p=(t-name.t)/name.dt
  z=(.039 if name.name in ['loop','open'] else .029)*smooth(p) if name.name in PUSH else .025*(1-smooth(p)) if name.name in PULL else 0
  if z>.0001:
   dx=W*z*.5;dy=H*z*.5;im=im.resize((W,H),FAST,box=(dx,dy,W-dx,H-dy))
  put(im,fade(),0,1308,False)
  for k,start,stop,x,y,l,r in HEAD:
   if start<=t<stop:
    show(im,top(k,l,r),x,y+(round(math.sin((t-60.88)*15)*6) if 60.88<t<61.37 else 0),t-start,.0,.24,53)
 cc=subart(txt);v=(t-a)/.12
 put(im,cc,528,1464+12*(1-ease(v)))
 return im
def preview(seq,n='sample',cols=5,w=236):
 movie=av.open('work/master.mp4');h=round(w*1920/1080)
 out=Image.new('RGB',(w*cols,h*math.ceil(len(seq)/cols)))
 for j,t in enumerate(seq):
  movie.seek(int(t*1e6))
  f=next(f for f in movie.decode(video=0) if f.time>=t-.0167)
  im=render(f.to_image(),round(t*30))
  out.paste(im.resize((w,h),LANC),((j%cols)*w,(j//cols)*h))
 out.save('work/'+n+'.jpg',quality=93,subsampling=0)
if __name__=='__main__':
 preview([1.33,4.86,6.37,11.33,17.91,19.06,24.6,35,39.95,46.3,55,60.8,65.4,71.1,77.22,79.55,84.36,93.74,98.6,104.95,110.7,114.76,123.85,127.36,130.8])
