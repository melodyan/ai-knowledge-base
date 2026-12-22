from base import *
from functools import cache
PAPER='#F6F1DE'; INK='#141D25';RED='#E83E24'; GOLD='#FFD85C';LIGHT='#FFFDF4';MUT='#465260';LR='#FF6446'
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
def cover(h):
 tall=h==1920
 im=bg('paper',h).copy()
 cy=1135 if tall else 900
 for r in [412,430,520]:ImageDraw.Draw(im).ellipse((540-r,cy-r,540+r,cy+r),outline='#B1AA98',width=2)
 put(im,turn(gear(438,RED),-9),942,880 if tall else 725)
 put(im,turn(gear(370,INK,10),13),111,1074 if tall else 903)
 put(im,turn(gear(128,INK,8),13),960,1203 if tall else 1008)
 # title
 title=blank(1038,510)
 write(title,'AI 写的工具',519,115,185,INK,900,'cn',-8,992)
 write(title,'我全删了',519,354,233,RED,900,'cn',-6)
 put(im,turn(scale(title,1 if tall else .916),3),537,368 if tall else 283)
 put(im,turn(strike(770,INK),3),523,627 if tall else 521)
 subj=Image.open('work/subject.png').crop((0,339,1080,1920))
 subj=scale(subj,.913 if tall else .710)
 cut=subj.getchannel('A').resize((subj.width//3,subj.height//3),LANC).filter(ImageFilter.MaxFilter(11)).resize(subj.size,LANC)
 st=Image.new('RGBA',subj.size,LIGHT);st.putalpha(cut.point(lambda i:max(0,min(255,2*i-125))));st.alpha_composite(subj)
 # The portrait has straight edges below the shoulders; extend its lower silhouette behind the tape
 yy=615 if tall else 500
 left=round((1080-st.width)/2)
 put(im,st,left,yy,False)
 bottom=1669 if tall else 1334
 ImageDraw.Draw(im).polygon([(0,bottom-74),(1080,bottom-132),(1080,h),(0,h)],INK)
 if tall:
  ImageDraw.Draw(im).line((0,bottom+156,1080,bottom+100),fill=RED,width=10)
  for j in range(0,1200,36): ImageDraw.Draw(im).line((j,bottom+174-int(j*.052),j-70,h+12),fill='#273640',width=13)
 a=blank(990,205);d=ImageDraw.Draw(a)
 d.polygon([(3,10),(985,0),(969,62),(988,146),(962,195),(0,204),(14,157),(3,90),(17,73)],INK)
 put(a,binart(122,GOLD,INK),108,104);write(a,'别再重复造轮子',566,102,103,LIGHT,900,'cn',-4)
 put(im,turn(a,3),538,1669 if tall else 1334)
 return im
if __name__=='__main__':
 for h,key in [(1920,'9x16'),(1440,'3x4')]:
  im=cover(h);im.save('发布/封面_'+key+'.jpg',quality=97,subsampling=0)
  im.resize((486,round(h*.45)),LANC).save('work/c'+key+'.png')
