from pathlib import Path
import numpy as np
from scipy.io import wavfile
from dataclasses import dataclass
@dataclass
class Scene:
 name:str; a:float; b:float; zoom:float; frame:int; count:int
 @property
 def t(self):return self.frame/30
 @property
 def dt(self):return self.count/30
 @property
 def end(self):return self.t+self.dt
scenes=[];subs=[];ts={}
def clip(name,a,b,z,words):
 frame=sum(s.count for s in scenes)
 s=Scene(name,a,b,z,frame,round((b-a)*30));scenes.append(s);ts[name]=s.t
 for row in words.split('|'):
  at,txt=row.split(' ',1) if row[0].isdigit() else (a,row)
  when=round((float(at)-a)*30)/30+s.t
  subs.append([max(s.t,when-.05),s.end,txt,name])
for row in Path('work/cutlist.txt').read_text(encoding='utf-8-sig').splitlines():
 if row.strip():
  n,a,b,z,c=row.split(' ',4)
  clip(n,float(a),float(b),float(z),c)
total=scenes[-1].end
for i,sub in enumerate(subs):
 if i+1<len(subs):sub[1]=min(subs[i+1][0],sub[1])
def stamp(t):
 ms=round(t*1000);return f'00:{ms//60000:02d}:{ms//1000%60:02d},{ms%1000:03d}'
if __name__=='__main__':
 for sc in scenes:print(f'{sc.name:9s} {sc.t:6.2f} - {sc.end:6.2f}   {sc.dt:4.2f}s')
 print('total',total,len(subs))
 with open('work/subs.srt','w',encoding='utf-8-sig') as f:
  for i,(a,b,txt,scene) in enumerate(subs):
   f.write(f"{i+1}\n{stamp(a)} --> {stamp(b)}\n{txt.replace('*','')}\n\n")
 sr,source=wavfile.read('work/live.wav')
 buf=[]
 for sc in scenes:
  x=source[round(sr*sc.a):round(sr*sc.a)+sc.count*1600].copy().astype(float)/32768
  if sc.name in ['ready','dust']:x[-1300:]*=np.linspace(1,0,1300)
  if sc.name=='out':x[round(1.92*sr):]=0
  l=int(.011*sr);x[:l]*=np.linspace(0,1,l);x[-l:]*=np.linspace(1,0,l)
  buf.append(x)
 wavfile.write('work/rough.wav',sr,(np.concatenate(buf)*32767).astype(np.int16))


