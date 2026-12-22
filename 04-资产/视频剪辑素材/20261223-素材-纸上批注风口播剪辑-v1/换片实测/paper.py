# paper.py | Python 3.10+ | Personal talking-head video renderer
import argparse, math, json, sys, subprocess as sp
from pathlib import Path
from functools import cache,lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageColor
from scipy import signal as sig
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d,uniform_filter1d
ap=argparse.ArgumentParser()
ap.add_argument("source",type=Path)
ap.add_argument("plan",type=Path)
ap.add_argument("dest",type=Path)
ap.add_argument("--font",required=True)
ap.add_argument("--digit")
ap.add_argument("--mono")
ap.add_argument("--model",help="optional U2Net, 320x320")
ap.add_argument("--portrait",help="optional 1080x1920 transparent PNG cut from cover frame")
ap.add_argument("--check",action="store_true")
a=ap.parse_args()
src=str(a.source.resolve(strict=True))
P=json.loads(a.plan.read_text(encoding="utf-8-sig"))
out=a.dest
def need(ok,msg):
 if not ok:raise ValueError(str(msg))
def run(cmd):
 return sp.check_output([str(x) for x in cmd])
def probe(path):
 return json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',path]))
def dec(t=0):
 return ['ffmpeg','-nostdin','-v','error','-ss',str(t),'-i',src]
def enc():
 return ['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n']
info=probe(src)
vst=next(v for v in info['streams'] if v['codec_type']=='video' and not v.get('disposition',{}).get('attached_pic'))
ast=next(v for v in info['streams'] if v['codec_type']=='audio')
length=float(vst.get('duration') or info['format']['duration'])
need(abs(float(ast.get('start_time',0))-float(vst.get('start_time',0)))<.04,'Normalize unequal A/V timestamps before editing')
need(vst.get('color_transfer') not in ('smpte2084','arib-std-b67'),'Tone-map HDR to SDR first')
fps=30;sr=48000;W,H=1080,1920
def frame(x):return round(float(x)*fps)
def snap(x):return frame(x)/fps
def clamp(x):return min(1,max(0,x))
def ease(x):return 1-(1-clamp(x))**3
def smooth(x):
 u=clamp(x);return u*u*(3-2*u)
def popcurve(x):
 v=clamp(x)-1;return 1+2.36*v**3+1.36*v*v
clips=[];subs=[];N=0
for j,(start,end,z,move,lines) in enumerate(P['cuts'],1):
 count=frame(end-start)
 need(0<=start<end<=length+.001 and count>=5 and 1<=z<=1.35 and move in ('in','out','strong','hold'),('cut',j))
 need(lines and abs(lines[0][0]-start)<.001,('first cue',j))
 clips.append((N,count,start,z,move))
 for i,(t,s) in enumerate(lines):
  u=N+max(0,frame(t-start)-(1 if i else 0))
  need(start<=t<end and u<N+count and (not subs or u>subs[-1][0]),('subtitle',s))
  need(s.strip() and s.count('*') in (0,2) and '**' not in s and '\n' not in s,s)
  subs.append([u,None,s])
 N+=count
need(N>=90,'use at least 3 seconds')
for i,row in enumerate(subs):row[1]=subs[i+1][0] if i+1<len(subs) else N
voice_end=N
tail=frame(P.get('tail',.8))
need(0<=tail<=30,'tail must be between 0 and 1 second')
N+=tail
total=N/fps;n=N*1600
def sec(t):
 if t=='END':return total
 if t=='VOICE':return voice_end/30
 if isinstance(t,list):
  j,delta=t;need(1<=j<=len(clips),t)
  return (clips[j-1][0]+frame(delta))/fps
 return snap(t)
def timed(key):
 rows=[]
 for q,r,*v in P.get(key,[]):
  u,b=sec(q),sec(r)
  need(0<=u<b<=total and (not rows or rows[-1][1]<=u),(key,q,r))
  rows.append((u,b,*v))
 return rows
heads=timed('heads');cards=timed('cards');musicplan=timed('music');ducks=timed('duck')
for u,b,k,l,r in heads:
 need(k in ('tag','black','red','thought','step') and l and (r or k not in ('tag','step')),(u,k))
 if k=='step':need(l.isdigit(),l)
for u,b,k,d in cards:
 need(k in ('drop','check','miss','duel','index','search','gauge','jam','truth') and isinstance(d,list) and all(type(t)==str and t for t in d),k)
 if k in ['check','miss','index']:need(3<=len(d)<=5,k)
 elif k=='search':need(4<=len(d)<=6,k)
 else:need(len(d)==dict(drop=2,duel=6,gauge=3,jam=3,truth=2)[k],k)
 if k=='gauge':need(0<=int(d[1])<=100,d)
 if k=='duel':need(len(d[0])<=16,'duel heading <=16 characters')
 need(not any(max(u,i)<min(b,o) for i,o,*_ in heads),('card/head overlap',u))
for u,b,kind in musicplan:need(kind in ['float','walk','home','thin','coda','final'],kind)
if musicplan:need(musicplan[0][0]==0 and musicplan[-1][1]==total and all(x[1]==y[0] for x,y in zip(musicplan,musicplan[1:])),'music gap')
for u,b,g in ducks:need(.01<=g<=1,'duck')
for tspec,k,g in P.get('fx',[]):
 need(0<=sec(tspec)<total and k in ('pop','click','bell','wind','hit','paper','metal','ratchet') and 0<=g<=2,'fx entry')
ct,upper,lower,bottom=P['cover']
need(0<=ct<length and all((upper,lower,bottom,P['description'])) and 0<len(P['title'].strip())<=20,'cover/title')
X,Y,HY=P.get('anchors',[528,1464,200])
need(460<=X<=620 and 1150<=Y<=1670 and 130<=HY<=500,'anchors')
big=P.get('big',[])
portrait_top=int(P.get('trim_top',339))
need(0<=portrait_top<=1200,'trim_top')
print('cuts | start frame | end frame | seconds')
for j,(p,c,*_) in enumerate(clips,1):print(j,p,p+c,round(p/30,3))
print('full',N,total,'subs',len(subs),'cards',len(cards),flush=True)
LANC=Image.Resampling.LANCZOS;BI=Image.Resampling.BICUBIC;FAST=Image.Resampling.BILINEAR
PAPER='#F6F1DE';INK='#141D25';RED='#E83E24';GOLD='#FFD85C';LIGHT='#FFFDF4';WHITE='#FFFFFF'
@lru_cache(128)
def font(s,weight=900,face='cn'):
 path={'cn':a.font,'en':a.digit or a.font,'mono':a.mono or a.font}[face]
 f=ImageFont.truetype(str(path),round(s))
 try:
  axes=f.get_variation_axes()
  vals=[max(ax['minimum'],min(ax['maximum'],weight)) if b'weight' in ax['name'].lower() else ax['default'] for ax in axes]
  f.set_variation_by_axes(vals)
 except (OSError,AttributeError):pass
 return f
def blank(w=W,h=H):return Image.new('RGBA',(int(w),int(h)),(0,0,0,0))
def label(txt,size,col=WHITE,weight=900,face='cn',stroke=0,edge=INK,space=0,fit=0):
 f=font(size,weight,face)
 w=round(f.getlength(txt)+(len(txt)-1)*space)
 m=round(size*.24+stroke+4)
 im=blank(w+m*2,round(size*2+2*m))
 d=ImageDraw.Draw(im)
 if space:
  pos=m
  for a in txt:
   d.text((pos,m),a,font=f,fill=col,stroke_width=stroke,stroke_fill=edge)
   pos+=f.getlength(a)+space
 else:d.text((m,m),txt,font=f,fill=col,stroke_width=stroke,stroke_fill=edge)
 im=im.crop(im.getbbox())
 if fit and im.width>fit:im=im.resize((fit,round(im.height*fit/im.width)),LANC)
 return im
def put(dst,im,x,y,center=True,fade=1):
 if fade<=0:return
 a=im.getchannel('A') if im.mode=='RGBA' else None
 if fade<.999:
  if not a:a=Image.new('L',im.size,round(255*fade))
  else:a=a.point(lambda c:round(c*fade))
 xy=(round(x-im.width/2) if center else round(x),round(y-im.height/2) if center else round(y))
 if dst.mode=='RGBA' and im.mode=='RGBA':
  if fade<.999:im=im.copy();im.putalpha(a)
  dst.alpha_composite(im,xy)
 else:dst.paste(im,xy,a)
def say(dst,txt,x,y,size,col=WHITE,**kw):put(dst,label(txt,size,col,**kw),x,y)
def turn(im,a):return im.rotate(a,BI,expand=True)
def scale(im,s):return im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),LANC)
def shade(im,c='#10181C',alpha=.45,blur=16,dx=0,dy=15):
 m=round(blur*2.4+max(abs(dx),abs(dy)))
 b=blank(im.width+m*2,im.height+m*2)
 mask=Image.new('L',b.size,0);mask.paste(im.getchannel('A'),(m+dx,m+dy))
 bg=Image.new('RGBA',b.size,c);bg.putalpha(mask.filter(ImageFilter.GaussianBlur(blur)).point(lambda x:x*alpha))
 bg.alpha_composite(im,(m,m));return bg
def rrect(w,h,r,color,line=None,sw=0):
 im=blank(2*w,2*h)
 ImageDraw.Draw(im).rounded_rectangle((0,0,im.width-1,im.height-1),r*2,color,outline=line,width=sw*2)
 return im.resize((w,h),LANC)
def rgb(c):return np.array(ImageColor.getrgb(c)).astype(np.float32)
@cache
def textart(t,z,color=INK,weight=900,face='cn',sp=-1,fit=0):
 return label(t,z,color,weight,face,space=sp,fit=fit)
def write(im,t,x,y,z,c=INK,w=900,face='cn',space=-1,fit=0):put(im,textart(t,z,c,w,face,space,fit),x,y)
@cache
def bg(mode='paper',h=1920):
 base={'paper':PAPER,'black':INK,'red':RED}[mode]
 y,x=np.mgrid[0:h,:W].astype('f')
 v=rgb(base)[None,None,:]+np.random.default_rng(410).normal(0,3.05,(h,W,1))
 v+=np.where((x%60<1)|(y%60<1),-13 if mode=='paper' else 8,0)[:,:,None]
 v+=((x/W-.5)*-5)[:,:,None]
 return Image.fromarray(np.uint8(v.clip(0,255)))
@cache
def gear(s,c=RED,n=12):
 r=s;a=blank(2*s,2*s);d=ImageDraw.Draw(a);pts=[]
 for i in range(n):
  for dv,dr in [(-.50,.799),(-.32,.807),(-.20,.993),(.20,.993),(.32,.807)]:
   theta=2*math.pi*(i+dv)/n;pts.append((r+r*dr*math.cos(theta),r+r*dr*math.sin(theta)))
 d.polygon(pts,fill=c)
 for rad,col in [(.53,None),(.335,c),(.153,None)]:
  d.ellipse((r-r*rad,r-r*rad,r+r*rad,r+r*rad),fill=col or (0,0,0,0))
 for i in range(6):
  t=i*math.pi/3;d.line((r+r*.28*math.sin(t),r+r*.28*math.cos(t),r+r*.58*math.sin(t),r+r*.58*math.cos(t)),c,width=round(r*.108))
 return a.resize((s,s),LANC)
@cache
def strike(w,c=RED):
 im=blank(w,54);d=ImageDraw.Draw(im)
 d.polygon([(2,42),(.03*w,23),(.46*w,6),(.75*w,3),(.96*w,11),(w-1,20),(.68*w,20),(.29*w,34),(.04*w,46)],c)
 d.line((w*.19,47,w*.73,27,w*.95,31),c,4)
 return im
@cache
def cross(s,c=RED):
 a=blank(2*s,2*s);d=ImageDraw.Draw(a)
 d.polygon([(10,s*.27),(.26*s,.05*s),(1.87*s,1.62*s),(1.70*s,1.98*s)],c)
 d.polygon([(.05*s,1.81*s),(.20*s,1.99*s),(1.96*s,.30*s),(1.66*s,.03*s)],c)
 return a.resize((s,s),LANC)
@cache
def tick(s,c=RED):
 a=blank(2*s,2*s);d=ImageDraw.Draw(a)
 d.polygon([(0,s),(s*.22,s*.81),(.68*s,1.24*s),(s*1.84,.12*s),(s*1.98,.19*s),(s*.69,s*1.86)],c)
 return a.resize((s,s),LANC)
@cache
def binart(s,ink=INK,fill=PAPER):
 a=blank(600,600);d=ImageDraw.Draw(a)
 d.polygon([(102,148),(498,148),(456,550),(147,550)],ink)
 d.polygon([(149,182),(451,182),(414,506),(186,506)],fill)
 d.rounded_rectangle((50,86,550,147),23,ink)
 d.rounded_rectangle((210,18,390,131),28,ink);d.rectangle((259,58,341,84),fill)
 for i in [-1,0,1]:d.line((300+i*86,225,300+i*70,460),ink,width=35)
 return a.resize((s,s),LANC)
@cache
def marker(t,z,back=INK,fg=LIGHT,ang=2,padx=39,pady=22):
 txt=textart(t,z,fg,900,'cn',-2)
 a=blank(txt.width+padx*2,txt.height+pady*2);w,h=a.size
 d=ImageDraw.Draw(a);d.polygon([(2,5),(w-5,1),(w-12,h*.22),(w,h*.45),(w-9,h*.73),(w-4,h-6),(2,h-1),(11,h*.65),(1,h*.4),(9,h*.17)],back)
 put(a,txt,w/2,h/2)
 return shade(turn(a,ang),c='#19160B',blur=6,alpha=.28,dy=9)
def show(im,art,x,y,t,delay=0,d=.26,dist=62):
 p=(t-delay)/d
 if p<=0:return
 v=popcurve(p)
 if p<1:
  s=.9+.1*v
  art=art.resize((int(art.width*s),int(art.height*s)),FAST)
 put(im,art,x,y+dist*(1-v),fade=clamp(3*p))
@cache
def subart(txt):
 special=txt.strip('*') in big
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
 put(im,rrect(115,112,6,RED),65,63);write(im,str(n).zfill(2),65,63,64,LIGHT,900,'en',-2)
 put(im,a,143+a.width/2,62)
 if im.width>890:im=scale(im,890/im.width)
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
@cache
def row(t,idx,ww=808):
 a=blank(ww,138);d=ImageDraw.Draw(a)
 write(a,f'{idx:02}',59,63,52,RED,900,'mono')
 title=textart(t,69,INK,850,fit=530);put(a,title,139+title.width/2,61)
 d.line((3,132,ww-4,132),'#A6A490',2)
 d.rounded_rectangle((ww-102,27,ww-31,97),7,outline=INK,width=6)
 return a
@cache
def searchbar():
 a=rrect(888,176,16,LIGHT,INK,5);d=ImageDraw.Draw(a)
 d.ellipse((57,46,117,106),outline=INK,width=10)
 d.line((108,99,143,135),INK,11)
 return shade(a,alpha=.17,blur=8,dy=13)
@cache
def top(k,a,b):
 if k=='双色条':return tag(a,b)
 if k=='编号':return rule(int(a),b)
 if k=='红纸条':return marker(a,68,RED,LIGHT,-2)
 if k=='拟声':return marker(a,69,INK,GOLD,3)
 return marker(a,63,INK,LIGHT,2)
def fit(art,w):
 return scale(art,w/art.width) if art.width>w else art
def txt(s,z,col=INK,w=876):return textart(s,z,col,fit=w)
def piece(im,k,d,t,duration):
 p=t/duration
 def at(obj,x,y,r=0,span=.26):
  show(im,obj,x,y,t,duration*r,min(span,.17*duration))
 def stamp(s,sz=96,col=RED):
  return fit(marker(s,sz,col,LIGHT if col==RED else GOLD,4,48,26),860)
 deep=k in ('index','truth','duel','gauge')
 captions=dict(drop='清理记录',check='行动清单',miss='结果复盘',gauge='进度刻度',search='查找记录',jam='关键步骤',truth='重新判断')
 if k not in ('index','duel'):at(motif(captions[k],deep),540,270)
 if k=='drop':
  at(txt(d[0],108),540,464,.01)
  for j,(x,y,sz) in enumerate([(308,750,212),(527,697,188),(727,782,209),(426,892,137),(625,922,122),(816,626,98)]):
   f=clamp((p-.403-.0166*j)/.153)
   if p>.01+j*.0147 and f<1:
    s=max(2,int(sz*max(.12,ease((p-.01-j*.0147)/.072)*(1-f*.73))))
    g=gear(sz,RED if j%2 else INK,10).resize((s,s),FAST).rotate(26*t*(-1)**j+110*f,FAST)
    put(im,g,x+(540-x)*f,y+(1081-y)*f**1.8)
  q=max(0,t-.62*duration)
  at(binart(375),540,1141+14*math.sin(22*q)*math.exp(-5*q),.015)
  under(im,540,475,775,t-duration*.516)
  at(stamp(d[1],129),540,759,.606,.22)
 elif k in ('check','miss'):
  missed=k=='miss';num=len(d)-1
  at(txt(d[0],98),540,451,.007)
  for j,val in enumerate(d[1:]):
   y=(724+j*192 if num==2 else 651+j*171) if not missed or num<=2 else 603+j*146
   r=(.148+j*.46/num) if missed else (-.025+j*.63/num)
   at(row(val,j+1),540,y,r,.20)
   if not missed:at(tick(104),880,y-15,r+.06,.17)
   else:at(cross(92),877,y-7,.746+j*.031,.19)
  if missed:at(stamp(P.get('miss_stamp','未完成'),94),540,1150 if num==2 else 1215,.76,.22)
  else:under(im,540,524,636,t-duration*.70)
 elif k=='duel':
  at(motif(d[0],True),540,280)
  for j in (0,1):
   card=rrect(874,351,18,PAPER if j else '#34434B')
   put(card,txt(d[1+2*j],54,INK if j else PAPER,810),437,78)
   put(card,txt(d[2+2*j],144,RED if j else LIGHT,800),437,224)
   at(shade(card,alpha=.26,dy=12,blur=9),540,597+j*447,.50 if j else .02,.32)
  if p<.504:wheel(im,540,1065,204,GOLD,235*t,10)
  under(im,540,1213,488,t-.781*duration,GOLD)
  at(txt(d[5],43,PAPER),540,1300,.793)
 elif k=='index':
  at(txt(d[0],117,GOLD),540,455,.02)
  for j,val in enumerate(d[1:]):at(rule(j+1,val),540,(720+j*163 if len(d)==5 else 798+j*191),.054+j*.49/(len(d)-1),.23)
 elif k=='search':
  at(txt(d[0],110),540,483,.01)
  at(searchbar(),540,754,.023)
  word=d[1][:int(clamp((p-.048)/.178)*len(d[1]))]
  if word:
   art=txt(word,70,INK,630)
   put(im,art,285+art.width/2,749)
   if int(t*3)%2==0 and p<.43:ImageDraw.Draw(im).line((296+art.width,708,296+art.width,790),RED,width=7)
  for j,v in enumerate(d[2:-1]):
   x=540+(j-(len(d)-4)/2)*280
   at(fit(marker(v,54,INK if j!=1 else RED,LIGHT,3-j*3,29,24),255),x,983,.35+.43*j/(len(d)-3))
  at(txt(d[-1],60,RED),540,1203,.83)
 elif k=='gauge':
  at(txt(d[0],102,PAPER),540,472,.005)
  val=int(d[1]);q=ease((p-.031)/.374)
  if p>.025:
   put(im,label(str(round(q*val)),253,GOLD,900,'en',space=-7,fit=510),438,799)
   write(im,'分',746,855,106,LIGHT)
  for j in range(10):at(rrect(62,112,6,GOLD if j<round(q*val/10) else '#445365'),185+j*79,1037,.017+j*.0094,.21)
  at(txt(d[2],52,LIGHT),540,1224,.50)
 elif k=='jam':
  at(txt(d[0],93),540,484,.01)
  ang=112*min(t,duration*.209)+(math.sin(28*t)*3 if .209<p<.671 else 0)+146*max(t-duration*.671,0)
  for j in range(3):wheel(im,277+263*j,863,282,RED if j==1 and p<.671 else INK,-ang+15 if j==1 else ang)
  if p<.671:at(stamp(d[1],64),540,1178,.226)
  else:at(stamp(d[2],64,INK),540,1178,.671)
 elif k=='truth':
  wheel(im,540,693,548,'#34444C',min(t,duration*.623)*134)
  at(txt(d[0],143,LIGHT),540,701,.202)
  under(im,540,712,682,t-duration*.538)
  at(stamp(d[1],136),540,1083,.597,.24)
def paint(im,i,cv):
 t=i/30
 for u,b,k,d in cards:
  if u<=t<b:
   im=bg('black' if k in ('duel','index','gauge','truth') else 'paper').copy()
   piece(im,k,d,t-u,b-u)
   break
 else:
  put(im,fade(),0,1308,False)
  for u,b,k,l,r in heads:
   if u<=t<b:
    kind=dict(tag='双色条',step='编号',black='黑纸条',red='红纸条',thought='拟声')[k]
    dy=round(math.sin((t-u)*15)*6) if k=='thought' and b-t<.49 else 0
    show(im,fit(top(kind,l,r),540*1.68),540,HY+dy,t-u,0,.24,53)
    break
 first,last,s=next(row for row in subs if row[0]<=min(i,voice_end-1)<row[1])
 put(im,subart(s),X,Y+12*(1-ease((i-first)/3.6)))
 if i<18 or i>=N-24:
  enter=i<18
  m=14*(ease(i/18) if enter else 1-smooth((i-N+24)/23))
  dy=m*H/W;art=cv.resize((W,H),FAST,box=(m,dy,W-m,H-dy))
  sy=-H*smooth((i-11)/7) if enter else H*(smooth((i-N+24)/9)-1)
  im.paste(art,(0,round(sy)))
 return im
def vf(z):
 w=round(W/z/2)*2;h=round(H/z/2)*2
 return (f'fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}:(iw-ow)/2:(ih-oh)*0.52,scale=1080:1920:flags=lanczos,setsar=1'
 +(',eq=contrast=1.032:brightness=0.009:saturation=0.938,colorbalance=rs=-0.008:gs=0.004:bs=0.010:rm=0.002:gm=0.006:bm=-0.006:rh=0.010:bh=-0.023' if P.get('grade',True) else ''))
def rawcmd(t,z,c):
 return dec(t)+['-an','-vf',vf(z)+',tpad=stop_mode=clone:stop_duration=0.2','-frames:v',str(c),'-pix_fmt','rgb24','-f','rawvideo','pipe:1']
def getportrait():
 if a.portrait:
  pic=Image.open(a.portrait)
  need(pic.size==(W,H) and 'A' in pic.getbands(),'need RGBA 1080x1920')
  return pic.convert('RGBA')
 pic=Image.frombytes('RGB',(W,H),run(rawcmd(ct,1,1)))
 if a.model:
  import onnxruntime as ort
  net=ort.InferenceSession(a.model,providers=['CPUExecutionProvider'])
  x=np.asarray(pic.resize((320,320),LANC))/255
  X=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('float32')
  y=net.run(None,{net.get_inputs()[0].name:X})[0][0,0]
  mask=Image.fromarray((np.clip((y-.35)*3,0,1)*255).astype('uint8')).resize((W,H),BI)
  pic.putalpha(mask.filter(ImageFilter.GaussianBlur(1.9)))
 return pic
def cover(h,photo):
 tall=h==1920;im=bg('paper',h).copy();cy=1135 if tall else 900
 for r in [412,430,520]:ImageDraw.Draw(im).ellipse((540-r,cy-r,540+r,cy+r),outline='#B1AA98',width=2)
 for diameter,x,y,col,angle in [(438,942,880 if tall else 725,RED,-9),(370,111,1074 if tall else 903,INK,13),(128,960,1203 if tall else 1008,INK,13)]:
  put(im,turn(gear(diameter,col),angle),x,y)
 title=blank(1038,510)
 write(title,upper,519,115,185,INK,900,'cn',-8,992)
 write(title,lower,519,354,233,RED,900,'cn',-6,992)
 put(im,turn(scale(title,1 if tall else .916),3),537,368 if tall else 283)
 put(im,turn(strike(770,INK),3),523,627 if tall else 521)
 if photo.mode=='RGBA':
  pic=scale(photo.crop((0,portrait_top,1080,1920)),.913 if tall else .710)
  m=pic.getchannel('A').resize((pic.width//3,pic.height//3),LANC).filter(ImageFilter.MaxFilter(11)).resize(pic.size,LANC)
  pad=Image.new('RGBA',pic.size,LIGHT);pad.putalpha(m.point(lambda i:max(0,min(255,2*i-125))));pad.alpha_composite(pic)
  put(im,pad,round((1080-pad.width)/2),615 if tall else 500,False)
 else:
  # Use a paper-bordered portrait medallion if no foreground matte is available.
  y=int(P.get('face_top',300));need(0<=y<=840,'face_top')
  side=900 if tall else 689
  fg=photo.crop((0,y,W,y+W)).resize((side,side),LANC)
  mask=Image.new('L',(side,side));ImageDraw.Draw(mask).ellipse((0,0,side-1,side-1),255)
  fg.putalpha(mask);ctr=1114 if tall else 886
  put(im,rrect(side+30,side+30,(side+30)//2,LIGHT),540,ctr)
  put(im,fg,540,ctr)
 y=1669 if tall else 1334
 ImageDraw.Draw(im).polygon([(0,y-74),(1080,y-132),(1080,h),(0,h)],INK)
 if tall:
  ImageDraw.Draw(im).line((0,y+156,1080,y+100),fill=RED,width=10)
  for j in range(0,1200,36):ImageDraw.Draw(im).line((j,y+174-int(j*.052),j-70,h+12),fill='#273640',width=13)
 band=blank(990,205);dd=ImageDraw.Draw(band)
 dd.polygon([(3,10),(985,0),(969,62),(988,146),(962,195),(0,204),(14,157),(3,90),(17,73)],INK)
 put(band,gear(122,GOLD),108,104);write(band,bottom,566,102,103,LIGHT,900,'cn',-4,762)
 put(im,turn(band,3),538,y)
 return im
for st,en,key,fields in cards:
 for p in (.08,.34,.56,.9):
  dummy=bg('paper').copy();piece(dummy,key,fields,(en-st)*p,en-st)
for st,en,key,l,r in heads:top(dict(tag='双色条',step='编号',black='黑纸条',red='红纸条',thought='拟声')[key],l,r)
for st,en,words in subs:
 if en-st<18 or len(words.replace('*',''))>15:print('review subtitle',st,words)
 subart(words)
if a.check:
 print("Plan and graphics OK. Inspect faces, words and sound after rendering.");sys.exit(0)
out.mkdir(parents=True,exist_ok=False)
photo=getportrait()
cv=cover(1920,photo)
cv.save(out/'cover_9x16.jpg',quality=97,subsampling=0)
cover(1440,photo).save(out/'cover_3x4.jpg',quality=97,subsampling=0)
(out/'copy.txt').write_text(P['title']+'\n\n'+P['description']+'\n',encoding='utf-8-sig')
(out/'edit.json').write_text(json.dumps(P,ensure_ascii=False,indent=2),encoding='utf-8')
def stampms(i):
 j=round(1000*i/30)
 return f'{j//3600000:02d}:{j//60000%60:02d}:{j//1000%60:02d},{j%1000:03d}'
(out/'voice.srt').write_text(''.join(f'{i}\n{stampms(s)} --> {stampms(e)}\n{w.replace("*","")}\n\n' for i,(s,e,w) in enumerate(subs,1)),encoding='utf-8-sig')
rng=np.random.default_rng(1222)
keys=np.zeros((n,2));beats=np.zeros_like(keys);fx=np.zeros_like(keys)
def bars(u,b,k):
 count=max(1,round((b-u)*100/240))
 seq=([0,1,2,3]*((count+3)//4))[:count]
 if k=='final':seq[-min(3,count):]=[6,7,2][-min(3,count):]
 elif count>=3:seq[-2:]=[4,5]
 return u,b,seq,k
if not musicplan:musicplan=[(0,total,'walk')]
sections=[bars(*item) for item in musicplan]
for start,end,seq,style in sections:
 bpm=240*len(seq)/(end-start)
 if not 86<=bpm<=119:print('review tempo:',start,bpm)
print('music',sections,flush=True)
def T(d):return np.arange(round(d*sr))/sr
def osc(t,f,ph=0):return np.sin(np.pi*2*t*f+ph)
def noise(t):return rng.standard_normal(len(t))
def filt(x,f,mode='lowpass',order=2):return sig.sosfilt(sig.butter(order,f,btype=mode,fs=sr,output='sos'),x)
def hz(k):return 440*2**((k-69)/12)
def add(dst,t,s,g,p=0):
 k=round(t*sr)
 if k<0:s=s[-k:];k=0
 s=s[:max(0,len(dst)-k)]
 if len(s)==0:return
 dst[k:k+len(s),0]+=s*g*np.sqrt(1-p)
 dst[k:k+len(s),1]+=s*g*np.sqrt(1+p)
def env(t,d,a=.004,r=.07):
 return np.minimum(1,t/a)*np.minimum(1,np.maximum(0,d-t)/r)
def key(k,d,bright=False):
 t=T(d);f=hz(k)
 a=osc(t,f, 1.25*np.sin(2*np.pi*f*2.005*t)*np.exp(-11*t))
 b=osc(t,f*1.0028,.05)
 tone=.69*a+.31*b+.26*osc(t,f*2.002)*np.exp(-8*t)+.055*osc(t,f*4.02)*np.exp(-6*t)
 if bright:tone+=.22*osc(t,f*3.01)*np.exp(-7*t)
 return tone*env(t,d,.003 if bright else .012,.12)*np.exp(-(6.8 if bright else 2.72)*t)
def bass(k,d):
 t=T(d);f=hz(k)
 return np.tanh(1.35*(osc(t,f)+.34*osc(t,f*2.001,.12)+.14*osc(t,3*f)*np.exp(-7*t)))*env(t,d,.007,.1)*np.exp(-1.68*t)
def kick():
 t=T(.36)
 return (np.sin(2*np.pi*(53*t+2.65*(1-np.exp(-42*t))))+.085*filt(noise(t),4500)*np.exp(-320*t))*env(t,.36,.001)*np.exp(-14*t)
def rim():
 t=T(.19)
 a=osc(t,390)*np.exp(-75*t)+.62*osc(t,760)*np.exp(-100*t)
 for td in (0,.008,.014):
  a+=1.27*filt(noise(t),[1050,4700],'bandpass')*np.exp(-38*np.maximum(t-td,0))*(t>td)
 return a*env(t,.19,.0003,.02)
def hat(long=False):
 t=T(.19);return filt(noise(t),[5600,14300],'bandpass')*np.exp(-(25 if long else 65)*t)*env(t,.19,.001,.035)
def normal(x,db):
 return x*(10**(db/20)/np.sqrt(np.mean(x*x)))
def duck(x,knots):
 seq=np.arange(n)/sr
 for a,b,ratio,tran in knots:
  amp=1-(1-ratio)*np.interp(seq,[a-tran,a,b,b+tran],[0,1,1,0])
  x*=amp[:,None]
voicings=[(40,[55,59,62,66]),(33,[55,59,61,66]),(38,[54,57,61,64]),(35,[54,57,61,62]),(36,[55,59,62,64]),(35,[54,57,60,63]),(31,[55,59,62,69]),(33,[55,57,62,64])]
motifs=[[(.5,71),(.82,74),(2.55,78),(3.3,74)],[(1.2,69),(1.55,71),(2.81,73)],[(.28,76),(1.78,73),(2.32,69)],[(.75,74),(1.52,71),(2.75,66)],[(.5,71),(1.54,72),(2.75,76)],[(.73,66),(1.33,69),(2.77,75)],[(.5,74),(1,71),(2.5,67),(3.29,69)],[(.55,69),(2.5,74)]]
for start,end,seq,kind in sections:
 st=start;en=end;beat=(en-st)/len(seq)/4
 for i,h in enumerate(seq):
  bar=st+i*4*beat; root,chord=voicings[h]
  last=i==len(seq)-1
  plain=kind in ('coda','final','thin') or (kind in ('home','float') and i<2)
  # staggered electric piano
  pattern=[(0,3.96,.61)] if plain else [(.02,.95,.73),(1.56,.76,.45),(2.77,.92,.52)]
  if kind=='thin':pattern=[(.52,1.04,.46),(2.51,.97,.43)]
  if kind=='final' and last:pattern=[(0,3.94,.9)]
  for b,d,v in pattern:
   for j,k in enumerate(chord):
    add(keys,bar+b*beat+.009*j,key(k,d*beat),v*(.88+.18*rng.random()),-.37+.23*j)
  for j,(pos,k) in enumerate(motifs[h]):
   if kind=='thin' or kind=='home' and i%2==0 or kind=='walk' and i%4==2:continue
   if kind=='final' and last:continue
   add(keys,bar+pos*beat,key(k,beat*1.28,True),.40 if kind!='coda' else .56,(-1)**j*.22)
  if kind=='final' and last:
   for j,k in enumerate([66,69,73,76]):add(keys,bar+.128*j,key(k,2.36),.7,-.44+.23*j)
  if plain:base=[(0,root,3.2)]
  else:base=[(0,root,1.14),(1.28,root+7,.51),(2.52,root,.87),(3.28,root+12,.6)]
  for p,k,d in base:
   if kind=='thin' and i<2:continue
   add(beats,bar+beat*p,bass(k,beat*d),1.1 if plain else 1.33)
  if plain:continue
  for p in ([0,1.51,2.73] if i%2==0 else [0,1.3,2.5,3.32]):
   if last and p>=2.6:continue
   add(beats,bar+p*beat,kick(),2.56)
  for p in (1.025,3.025):
   if last and p>2:continue
   add(beats,bar+p*beat,rim(),.43,.12)
  for j in range(8):
   if last and j>4:break
   if j%2==0 and kind=='home':continue
   add(beats,bar+beat*(j*.5+.048*(j%2))+rng.uniform(0,.01),hat(j==5 and i%2==1),.17 if j%2 else .106,.33*(-1)**j)
# stereo reflections and tape echo
for dt,wt in [(.021,.11),(.036,.085),(.083,.051),(.236,.12),(.372,.09),(.566,.056)]:
 m=int(dt*sr)
 keys[m:,:]+=wt*keys[:-m,::-1]
music=keys+beats
duck(music,[(u,b,g,.23) for u,b,g in ducks])
music=normal(music,-33.5)
music[-sr:]*=np.linspace(1,0,sr)[:,None]
def click(at,pitch=1,ga=.95,pan=0):
 t=T(.1);x=(.52*osc(t,810*pitch)+.26*osc(t,1450*pitch)+.65*filt(noise(t),[400,5500],'bandpass'))*np.exp(-91*t)
 add(fx,at,x*env(t,.1,.0007,.02),ga,pan)
def pop(at,k=71,ga=.67,pan=0):
 t=T(.22);x=np.sin(2*np.pi*(t*hz(k)-1.5*(1-np.exp(-85*t))))*np.exp(-29*t)
 add(fx,at,x*env(t,.22,.002,.024),ga,pan)
def bell(at,k,ga=.47,pan=0):
 t=T(.94);x=(osc(t,hz(k))+.23*osc(t,hz(k)*2.008)+.12*osc(t,hz(k)*3.981))*np.exp(-6.6*t)
 add(fx,at,x*env(t,.94,.003),ga,pan);add(fx,at+.2,x,.17*ga,-pan)
def wind(at,d=.38,g=.42):
 t=T(d);x=filt(noise(t),[310,2450],'bandpass')*np.sin(np.pi*t/d)**3
 add(fx,at-d*.64,x*t/d,g,.46);add(fx,at-d*.64,x*(1-t/d),g,-.46)
def hit(at,g=.65):
 t=T(.65);add(fx,at,np.sin(2*np.pi*(58*t+3.68*(1-np.exp(-32*t))))*env(t,.65,.002)*np.exp(-8*t),g)
def paper(at,d=.235,g=.45):
 t=T(d);v=filt(noise(t),[970,6150],'bandpass')*(.56+.19*osc(t,53)+.23*osc(t,129))*np.sin(t*np.pi/d)**.8
 add(fx,at,v,g,-.11)
def metal(at,g=.5):
 t=T(.51)
 tone=sum(osc(t,k)*np.exp(-dec*t) for k,dec in [(274,18),(637,25),(1093,30),(1825,54)])
 add(fx,at,(tone*.58+noise(t)*np.exp(-134*t)*.31)*env(t,.51,.001,.08),g,.10)
def ratchet(at):
 for i in range(9):
  click(at+.052*i+.003*i**2, .67+.039*i,.41-.028*i,.24-i*.06)
events=[]
def cue(t,k,gain=1):
 if 0<=t<total:events.append((t,k,gain))
cue(.069,'click',.7);cue(.36,'paper',.75)
for u,b,k,l,r in heads:
 if u>.8:cue(u,'paper' if k in ('step','tag') else 'pop',.8)
 if k=='step':cue(u+.13,'pop',.7)
for u,b,k,d in cards:
 dur=b-u
 def hitat(r,name,g=1):cue(u+dur*r,name,g)
 hitat(0,'wind',.75)
 if k=='drop':
  for pos,typ in ((.049,'ratchet'),(.525,'paper'),(.658,'metal'),(.674,'hit')):hitat(pos,typ)
 elif k=='check':
  for j in range(len(d)-1):hitat(.04+j*.63/(len(d)-1),'p'+str(j))
  hitat(.8,'bell',.63)
 elif k=='miss':
  for j in range(len(d)-1):hitat(.17+j*.46/(len(d)-1),'click')
  hitat(.75,'paper');hitat(.805,'metal',.55)
 elif k=='duel':
  hitat(.018,'hit');hitat(.05,'ratchet');hitat(.50,'hit',.75);hitat(.79,'bell')
 elif k=='index':
  for j in range(len(d)-1):hitat(.054+j*.49/(len(d)-1),'click')
 elif k=='search':
  for j in range(min(6,len(d[1]))):hitat(.08+.031*j,'click',.6)
  for j in range(len(d)-3):hitat(.35+.43*j/(len(d)-3),'click',.8)
  hitat(.85,'bell',.72)
 elif k=='gauge':
  for j in range(4):hitat(.08+.054*j,'click',.7)
  hitat(.42,'bell');hitat(.56,'paper')
 elif k=='jam':
  hitat(.02,'ratchet');hitat(.69,'metal',.6)
 elif k=='truth':
  hitat(.05,'ratchet');hitat(.54,'paper');hitat(.615,'hit',.6)
cue(max(0,total-.8),'wind',.65)
for u,k,g in P.get('fx',[]):cue(sec(u),k,g)
for t,k,g in sorted(events):
 if k=='click':click(t,1,.54*g)
 elif k in ('p0','p1','p2','p3','pop'):pop(t,dict(p0=64,p1=67,p2=71,p3=74,pop=71)[k],.51*g)
 elif k=='bell':bell(t,74,.33*g);bell(t+.13,78,.26*g)
 elif k=='wind':wind(t,.32,.38*g)
 elif k=='hit':hit(t,.60*g)
 elif k=='paper':paper(t,.235,.43*g)
 elif k=='metal':metal(t,.44*g)
 elif k=='ratchet':
  for j in range(9):click(t+.052*j+.003*j*j,.67+.039*j,(.41-.028*j)*g,.24-j*.06)
 else:raise ValueError(k)
fx*=.049*10**(P.get('fx_db',0)/20)
music*=10**(P.get('music_db',0)/20)
del keys,beats
(out/'events.json').write_text(json.dumps(dict(music=sections,fx=sorted(events)),indent=2),encoding='utf-8')
samples=np.frombuffer(run(dec()+['-vn','-ac','1','-ar',str(sr),'-f','s16le','pipe:1']),dtype='<i2')
buf=[]
for f,c,t,_,_ in clips:
 at=round(sr*t);length=c*1600
 v=samples[at:at+length].astype(float)
 need(len(v)>=length-.12*sr,'missing audio')
 v=np.pad(v,(0,length-len(v)))
 fade_len=int(.011*sr);v[:fade_len]*=np.linspace(0,1,fade_len);v[-fade_len:]*=np.linspace(1,0,fade_len)
 buf.append(v)
raw=np.pad(np.concatenate(buf),(0,tail*1600));s=sr
need(raw.std()>8,'silent voice')
del buf,samples
def level(x):
 return 20*np.log10(1e-6+abs(x))
def lin(x):return 10**(x/20)
def eq(x,fc,gain,q):
 w=2*np.pi*fc/s; A=10**(gain/40);a=np.sin(w)/(2*q)
 return sig.lfilter([1+a*A,-2*np.cos(w),1-a*A],[1+a/A,-2*np.cos(w),1-a/A],x)
def avg(x,t):return uniform_filter1d(x,int(t*s))
x=raw.astype(float)/32768
x=sig.sosfilt(sig.butter(2,80,'highpass',fs=s,output='sos'),x)
x=eq(eq(eq(x,340,-1.6,.99),175,.68,.84),3350,.93,.68)
env=level(np.sqrt(np.maximum(0,avg(x*x,.036))))
gain=np.interp(env,[-70,-52,-44,-36,-31,-26,-21,-14,0],[-14,-10,-4,-.3,0,0,-1.9,-6.7,-15])
x*=lin(avg(avg(gain,.024),.019))
# light levelling, slower than consonants
rms=level(np.sqrt(np.maximum(0,avg(x*x,1.72))))
x*=lin(np.clip(((-27.5-rms)*.63),-2,2.5))
x*=lin(-18-level(x.std()))
y=music*.89+fx*1.28
d=level(np.sqrt(np.maximum(0,avg(x*x,.12))))
y*=lin(avg(np.interp(d,[-48,-29,-20,-12],[2,1,0,-1.2]),.22))[:,None]
def limit(y):
 g=np.minimum(1,.787/(1e-5+maximum_filter1d(np.max(abs(y),axis=1),int(s*.032))))
 return y*avg(g,.027)[:,None]
z=limit(y+x[:,None])
def savefile(name,track,db=0):
 wavfile.write(str(out/name),sr,np.int16(np.clip(track*10**(db/20),-.999,.999)*32767))
savefile('music.wav',music,15)
savefile('fx.wav',fx,20)
savefile('mix.wav',z)
del z,y,x,fx,music,raw
dest=out/'final.mp4'
command=enc()+['-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','pipe:0','-i',str(out/'mix.wav'),'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','16.8','-x264-params','keyint=60:min-keyint=12:aq-mode=3:aq-strength=0.85','-maxrate','16M','-bufsize','28M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-ar','48000','-b:a','256k','-movflags','+faststart',str(dest)]
with sp.Popen(command,stdin=sp.PIPE) as encoder:
 for i,(base,c,start,z,mode) in enumerate(clips):
  print('render',i+1,base,c,flush=True)
  with sp.Popen(rawcmd(start,z,c),stdout=sp.PIPE) as decoder:
   for j in range(c):
    data=decoder.stdout.read(W*H*3)
    need(len(data)==W*H*3,('missing frame',base+j))
    im=Image.frombytes('RGB',(W,H),data)
    u=smooth(j/c)
    delta={'hold':0,'in':.029*u,'strong':.039*u,'out':.025*(1-u)}[mode]
    if delta:
     dx=W*delta/2;dy=H*delta/2
     im=im.resize((W,H),FAST,box=(dx,dy,W-dx,H-dy))
    if base+j==voice_end-1:last_im=im.copy()
    encoder.stdin.write(paint(im,base+j,cv).tobytes())
  need(decoder.returncode==0,'decode')
 for j in range(tail):
  encoder.stdin.write(paint(last_im.copy(),voice_end+j,cv).tobytes())
need(encoder.returncode==0,'encode')
streams=probe(dest)['streams']
need(int(streams[0]['nb_frames'])==N and abs(float(streams[1]['duration'])-N/30)<1/30,'output timing')
meter=sp.run(['ffmpeg','-v','info','-nostats','-xerror','-i',str(dest),'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],check=True,stderr=sp.PIPE).stderr.decode('utf-8','replace')
print(meter[-590:])
(out/'meter.txt').write_text(meter[-900:],encoding='utf-8')
