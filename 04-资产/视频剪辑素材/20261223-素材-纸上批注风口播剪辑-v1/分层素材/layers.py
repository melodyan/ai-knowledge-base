"""Run from an isolated copy of the original edit (with work/cutlist.txt)."""
from pathlib import Path
import sys, csv, subprocess as sp, math
from PIL import Image
sys.path.insert(0,str(Path('work').resolve()))
import motion as m
A=Path(sys.argv[1]) if len(sys.argv)>1 else Path('分层素材')
B=A/'01-动态图解';C=A/'02-透明花字';E=A/'03-字幕字图'
for p in (B,C,E):p.mkdir(parents=True,exist_ok=True)
def f(t):return math.ceil(t*30-.0003)
def save(fn,rows):
 with (A/fn).open('w',encoding='utf-8-sig',newline='') as doc:
  w=csv.writer(doc);w.writerow(['文件','入帧','出帧不含','帧数','中心X','中心Y','用途']);w.writerows(rows)
rows=[]
for j,(k,u,v,x,y,l,r) in enumerate(m.HEAD,1):
 name=f'{j:02d}_{k}.png'
 m.top(k,l,r).save(C/name)
 rows.append([name,f(u),f(v),f(v)-f(u),x,y,l+' '+r])
save('花字定位.csv',rows)
rows=[]
for j,(u,v,txt,id) in enumerate(m.subs,1):
 name=f'{j:02d}_{id}.png'
 m.subart(txt).save(E/name)
 rows.append([name,f(u),f(v),f(v)-f(u),528,1464,txt.replace('*','')])
save('字幕定位.csv',rows)
rows=[]
for j,(label,start,end,style,fn) in enumerate(m.SCREENS,1):
 name=f'{j:02d}_{label}.mp4';a,b=f(start),f(end)
 dst=B/name
 args=['ffmpeg','-nostdin','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-c:v','libx264','-preset','veryfast','-crf','15','-g','30','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-movflags','+faststart',str(dst)]
 with sp.Popen(args,stdin=sp.PIPE) as enc:
  for i in range(a,b):
   im=m.bg(style).copy();fn(im,i/30+.00001-start)
   enc.stdin.write(im.tobytes())
 assert enc.returncode==0
 n=int(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',str(dst)]))
 assert n==b-a
 print(name,n,flush=True)
 rows.append([name,a,b,n,540,960,label])
assert sum(q[3] for q in rows)==1277
save('图解定位.csv',rows)
print('9 panels, 14 labels, 82 RGBA subtitles OK')
