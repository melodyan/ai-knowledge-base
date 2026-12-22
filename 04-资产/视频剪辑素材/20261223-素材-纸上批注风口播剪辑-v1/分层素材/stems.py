"""Restore the three original buses with the same shared limiter. Run in a copy of the project root."""
import numpy as np, sys
from pathlib import Path
from scipy.io import wavfile
sys.path.insert(0,str(Path('work').resolve()))
A=Path(sys.argv[1]) if len(sys.argv)>1 else Path('分层素材')
audio=A/'04-同步分轨'
audio.mkdir(exist_ok=True,parents=True)
mix=Path('work/mix.py').read_text(encoding='utf-8-sig')
exec(mix[:mix.index('def save(fn,y):')])
sr,target=wavfile.read('work/audio/combined.wav')
assert sr==48000 and target.shape==(3968*1600,2)
assert np.array_equal(target,(np.clip(z,-.998,.998)*32767).astype(np.int16))
gain=avg(np.minimum(1,.787/(1e-5+maximum_filter1d(np.max(abs(y+x[:,None]),axis=1),int(s*.032)))),.027)[:,None]
vo=np.rint(np.repeat(x[:,None]*gain,2,axis=1)*32767).astype(np.int32)
duck=lin(avg(np.interp(d,[-48,-29,-20,-12],[2,1,0,-1.2]),.22))[:,None]
sound=np.rint(f*1.28*duck*gain*32767).astype(np.int32)
mu=target.astype(np.int32)-vo-sound
assert abs(mu-np.rint(wavfile.read('work/audio/music.wav')[1].astype(float)/32768*.89*gain*duck*32767)).max()<=2
for k,v in [('01_口播',vo),('02_配乐',mu),('03_音效',sound)]:
 assert np.max(abs(v))<32768
 wavfile.write(str(audio/(k+'.wav')),sr,v.astype(np.int16))
 print(k,v.shape,int(abs(v).max()))
result=sum(wavfile.read(str(p))[1].astype(np.int32) for p in sorted(audio.glob('*.wav')))
assert np.array_equal(target,result)
print('3 PCM stems, null-test max difference:',np.abs(result-target).max())
