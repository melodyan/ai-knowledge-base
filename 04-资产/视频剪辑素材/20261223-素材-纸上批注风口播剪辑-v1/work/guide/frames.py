from pathlib import Path
import av,subprocess as sp
from PIL import Image
import json,re
D=Path('work/guide')
F=Path('发布/不要重复造轮子_成片.mp4')
def audio():
 out=[]
 for f in [F,Path('work/live.wav'),Path('work/rough.wav'),Path('work/audio/music.wav'),Path('work/audio/fx.wav'),Path('work/audio/original.wav'),*sorted(Path('发布/独立素材').glob('*.wav'))]:
  r=sp.run(['ffmpeg','-nostats','-hide_banner','-i',str(f),'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],stderr=sp.PIPE,check=True)
  u=r.stderr.decode('utf8','replace');nums=[float(re.findall(q+r':\s+([-.\d]+)',u)[-1]) for q in ['I','LRA','Peak']]
  out.append([str(f),*nums])
 print(out,flush=True)
 (D/'levels.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')
def snap():
 times=[0,.5,.8,1.33,2.83,4.86,5.65,6.37,8.6,11.33,13.4,15.83,16.62,17.91,19.06,24.6,26.3,31.4,35,38.3,39.95,42,46.3,50.2,55,57.95,60.8,62.1,65.4,68.95,69.85,71.1,74.1,77.22,79.55,84.36,88.29,90.83,93.74,96.73,98.6,102.12,104.95,110.7,114.76,116.07,118.88,121.37,123.85,127.36,130.8,131.67,132.2]
 for vid,tlist,pre in [(F,times,'f'),(Path('mv_20261222170504.mp4'),[2.40,4.825,114,124.4],'r')]:
  movie=av.open(str(vid));v=movie.streams.video[0];v.thread_type='AUTO'
  for t in tlist:
   out=D/(pre+str(round(t*100))+'.jpg')
   if out.exists():continue
   movie.seek(int(t*1e6))
   f=next(z for z in movie.decode(video=0) if z.time>=t-.0165)
   img=f.to_image();img.thumbnail((450,800),Image.Resampling.LANCZOS)
   img.save(out,quality=90,optimize=True,subsampling=0)
  movie.close()
 for p in sorted(Path('发布').glob('*.jpg')):
  im=Image.open(p);im.thumbnail((570,1020),Image.Resampling.LANCZOS);im.save(D/('v'+p.name.split('_')[-1]),quality=94,subsampling=0)
 out=Image.new('RGB',(7*143,8*252),'white')
 for j,t in enumerate(times):out.paste(Image.open(D/('f'+str(round(t*100))+'.jpg')).resize((141,250)),(j%7*143,j//7*252))
 out.save(D/'contact.jpg',quality=91)
if __name__=='__main__':audio();snap()
