from PIL import Image,ImageChops,ImageDraw,ImageFont,ImageFilter,ImageColor
import math, os
from functools import lru_cache
import numpy as np
from pathlib import Path
W,H=1080,1920
BLUE='#284BFF'; NAVY='#10183B';WHITE='#FFFEF5'; Y='#FFE452';OCHRE='#FFBF2B'; INK='#111633';COLD='#BDCEFF'
LANC=Image.Resampling.LANCZOS; BI=Image.Resampling.BICUBIC; FAST=Image.Resampling.BILINEAR
@lru_cache(160)
def font(s,weight=920,face='cn'):
 f=ImageFont.truetype('C:/Windows/Fonts/'+dict(cn='NotoSansSC-VF.ttf',en='ariblk.ttf',mono='consolab.ttf',soft='segoeuib.ttf',serif='NotoSerifSC-VF.ttf')[face],round(s))
 if face in ['cn','serif']:f.set_variation_by_axes([min(900,weight)])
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
def shade(im,c='#03092D',alpha=.45,blur=16,dx=0,dy=15):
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
def card(img,rad=30,stroke=0):
 im=img.convert('RGBA');im.putalpha(rrect(im.width,im.height,rad,WHITE).getchannel('A'))
 return im
def plate(text,sz,bg,fg,px=40,py=25,r=18,**kw):
 txt=label(text,sz,fg,**kw);im=rrect(txt.width+2*px,txt.height+2*py,r,bg)
 put(im,txt,im.width//2,im.height//2);return im

