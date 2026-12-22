from timeline import *
from concurrent.futures import ThreadPoolExecutor
import subprocess as sp, time,os
src=Path('mv_20261222170504.mp4')
os.makedirs('work/clips',exist_ok=True)
def render(s):
 st=time.time()
 dest='work/clips/'+s.name+'.mp4'
 w=round(1080/s.zoom/2)*2;h=round(1920/s.zoom/2)*2
 y=round((1920-h)*.52/2)*2
 vf=f"fps=fps=30:round=near,crop={w}:{h}:(iw-ow)/2:{y},scale=1080:1920:flags=lanczos,setsar=1,eq=contrast=1.032:brightness=0.009:saturation=0.938,colorbalance=rs=-0.008:gs=0.004:bs=0.010:rm=0.002:gm=0.006:bm=-0.006:rh=0.010:bh=-0.023,format=yuv420p"
 if s.name=='out':
  vf+=',trim=end_frame=54,tpad=stop_mode=clone:stop_duration=2'
 sp.run(['ffmpeg','-v','error','-y','-threads','3','-ss',str(s.a),'-i',str(src),'-an','-filter_threads','3','-vf',vf,'-frames:v',str(s.count),'-c:v','libx264','-preset','ultrafast','-crf','12','-threads','4','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',dest],check=True)
 print(s.name, s.count,round(time.time()-st,1),flush=True)
with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(render,scenes))
with open('work/clips.txt','w') as f:
 for s in scenes:f.write("file 'clips/"+s.name+".mp4'\n")
sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','work/clips.txt','-map','0:v','-c','copy','work/master.mp4'],check=True)


