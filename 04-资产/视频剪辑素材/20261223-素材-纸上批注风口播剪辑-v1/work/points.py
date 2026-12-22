import json,numpy as np
from scipy.io import wavfile
s,x=wavfile.read('work/speech.wav')
e=20*np.log10(1e-5+((x[:len(x)//160*160]/32768).reshape(-1,160)**2).mean(1)**.5)
words=sum([json.loads(t) for t in open('work/words.jsonl',encoding='utf8')],[])
gaps=[(a/100,b/100) for a,b in np.diff(np.int32(np.r_[False,e<-42,False])).nonzero()[0].reshape(-1,2) if b-a>=9]
for l,r in [(0,20.9),(25,60),(84,108.4),(113,141),(150,185),(187,216),(225,248.3),(255,276.3)]:
 print(''.join(f"{a:.2f}{c}" for a,b,c in words if l<=a<r))
 print('  '.join(f'{a}~{b}' for a,b in gaps if l<=a<r))
