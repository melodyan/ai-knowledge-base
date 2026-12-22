from info import *
import numpy as np
from scipy import signal as sig
from scipy.io import wavfile
import subprocess as sp
sr=48000
exec(score[score.index('def T('):score.index('def save(')],globals())
voicings=seqs['voicings'];motifs=seqs['motifs']
code=score[score.index('for start,end,seq,kind in sections'):score.index('duck(music,')]
beds=[]
for z,(desc,kind) in enumerate([('轻声段','thin'),('律动段','walk'),('收尾段','final')]):
 rng=np.random.default_rng(222+z)
 if z==2:sections=[(0,7.2,[6,7,2],kind)];n=round(sr*7.2)
 else:sections=[(0,28.8,[0,1,2,3]*3,kind)];n=round(sr*28.8)
 keys=np.zeros((n,2));beats=np.zeros_like(keys)
 exec(code,globals())
 if z!=2:track=music[n//3:2*n//3].copy()
 else:track=music.copy()
 track=normal(track,[-23,-20,-22][z])
 ramp=round(sr*.007)
 track[:ramp]*=np.linspace(0,1,ramp)[:,None]
 fade=round(sr*.82) if z==2 else ramp
 track[-fade:]*=np.linspace(1,0,fade)[:,None]
 mx=abs(track).max();track*=min(1,.79/mx)
 print(desc,len(track),mx,abs(track).max(),np.sqrt((track**2).mean()))
 beds.append(track)
 wavfile.write(str(K/(f'{z+29}_配乐{desc}_100BPM.wav')),sr,np.int16(track*32767))
wavfile.write(str(D/'listen.wav'),sr,np.int16(np.vstack(beds)*32767))
sp.run(['ffmpeg','-y','-v','error','-i',str(D/'listen.wav'),'-ac','1','-ar','22050','-b:a','64k',str(D/'listen.mp3')],check=True)
kit=K/'使用说明.md';doc=kit.read_text(encoding='utf-8-sig').split('## 换片配乐')[0].strip()
kit.write_text(doc+"""

## 换片配乐

29 轻声段和 30 律动段均为 100 BPM、4/4、4 小节，9.6 秒，30 fps 下恰好 288 帧。31 收尾段为 3 小节，7.2 秒，216 帧。三条均为 48 kHz 立体声。可在小节线上首尾相接。前两条可以重复，末条用一次。先从 −14 dB 试混，按新的人声另做自动化。乐段使用本片的音色与和弦重新演奏，没有本片的对白避让曲线。

30 秒练习可以这样排。人声从开头进入，音乐在 2.4 秒放 29，12 秒放 30，21.6 秒放 31，28.8 秒之后留给末句。若强调的词提前，移动前面的音乐入点，别改变说话速度。
""",encoding='utf-8-sig')

