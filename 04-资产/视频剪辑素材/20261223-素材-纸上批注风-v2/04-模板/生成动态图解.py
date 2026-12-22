"""Render a user-defined paper motion graphic, without footage, music or subtitles."""
from pathlib import Path
import sys,os,json,math,argparse,subprocess as sp
import numpy as np
from functools import cache,lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageColor
W,H=1080,1920
ap=argparse.ArgumentParser(description="重绘一张纸上批注风图解，输出到指定的新 PNG 或 MP4。")
ap.add_argument("kind",choices="check miss index gauge duel search truth jam drop".split())
ap.add_argument("output",type=Path)
ap.add_argument("words",nargs="+",help="按样式参数中 fields 的顺序填写，不含原片台词")
ap.add_argument("--seconds",type=float)
ap.add_argument("--font",default="C:/Windows/Fonts/NotoSansSC-VF.ttf")
ap.add_argument("--digit");ap.add_argument("--mono")
ap.add_argument("--stamp",default="未完成",help="miss 结论章")
a=ap.parse_args()
P=dict(miss_stamp=a.stamp)
big=[]
f=a.output
if f.exists():ap.error('指定一个未使用的输出文件名')
if f.suffix.lower() not in ('.png','.mp4'):ap.error('仅支持 .png / .mp4')
if not Path(a.font).is_file():ap.error('请用 --font 指定可用中文字体')
k=a.kind;words=a.words
lengths={'check':(3,5),'miss':(3,5),'index':(3,5),'search':(4,6),'duel':(6,6),'drop':(2,2),'truth':(2,2),'jam':(3,3),'gauge':(3,3)}
lo,hi=lengths[k]
if not lo<=len(words)<=hi or not all(w.strip() for w in words):ap.error(f'请提供 {lo} 至 {hi} 个非空文字参数')
if k=='gauge' and not (words[1].isdigit() and 0<=int(words[1])<=100):ap.error('分数须在 0–100 以内')
if k=='duel' and len(words[0])>16:ap.error('比较范围请控制在 16 字以内')
duration=a.seconds or dict(drop=3.2,check=4,miss=3.9,duel=6.4,index=2.8,search=6,gauge=4.8,jam=3.5,truth=4.6)[k]
if not 1<=duration<=30:ap.error('时长须在 1–30 秒')
def clamp(x):return min(1,max(0,x))
def ease(x):return 1-(1-clamp(x))**3
def smooth(x):
 u=clamp(x);return u*u*(3-2*u)
def popcurve(x):
 v=clamp(x)-1;return 1+2.36*v**3+1.36*v*v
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

def draw(t):
 canvas=bg("black" if k in ("duel","index","gauge","truth") else "paper").copy()
 piece(canvas,k,words,t,duration)
 return canvas
if f.suffix.lower()=='.png':
 draw(duration).save(f)
else:
 n=round(30*duration)
 cmd=['ffmpeg','-nostdin','-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','16.8','-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(f)]
 with sp.Popen(cmd,stdin=sp.PIPE) as proc:
  for i in range(n):proc.stdin.write(draw(i/30).tobytes())
 if proc.returncode:raise SystemExit(proc.returncode)
print(f.resolve())
