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
