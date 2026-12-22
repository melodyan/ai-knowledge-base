from scipy import signal as sig
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d,maximum_filter1d,uniform_filter1d
import numpy as np, subprocess as sp
from timeline import *
s,raw=wavfile.read('work/rough.wav')
def level(x):
 return 20*np.log10(1e-6+abs(x))
def lin(x):return 10**(x/20)
def eq(x,fc,gain,q):
 w=2*np.pi*fc/s; A=10**(gain/40);a=np.sin(w)/(2*q)
 return sig.lfilter([1+a*A,-2*np.cos(w),1-a*A],[1+a/A,-2*np.cos(w),1-a/A],x)
def avg(x,t):return uniform_filter1d(x,int(t*s))
x=raw.astype(float)/32768
x=sig.sosfilt(sig.butter(2,80,'highpass',fs=s,output='sos'),x)
x=eq(eq(eq(x,340,-1.6,.99),175,.68,.84),3350,.93,.68)
env=level(np.sqrt(np.maximum(0,avg(x*x,.036))))
gain=np.interp(env,[-70,-52,-44,-36,-31,-26,-21,-14,0],[-14,-10,-4,-.3,0,0,-1.9,-6.7,-15])
x*=lin(avg(avg(gain,.024),.019))
# light levelling, slower than consonants
rms=level(np.sqrt(np.maximum(0,avg(x*x,1.72))))
x*=lin(np.clip(((-27.5-rms)*.63),-2,2.5))
x*=lin(-18-level(x.std()))
y=wavfile.read('work/audio/music.wav')[1].astype(float)/32768
f=wavfile.read('work/audio/fx.wav')[1].astype(float)/32768
y=y*.89+f*1.28
d=level(np.sqrt(np.maximum(0,avg(x*x,.12))))
y*=lin(avg(np.interp(d,[-48,-29,-20,-12],[2,1,0,-1.2]),.22))[:,None]
def limit(y):
 g=np.minimum(1,.787/(1e-5+maximum_filter1d(np.max(abs(y),axis=1),int(s*.032))))
 return y*avg(g,.027)[:,None]
z=limit(y+x[:,None])
def save(fn,y):wavfile.write('work/audio/'+fn+'.wav',s,(np.clip(y,-.998,.998)*32767).astype(np.int16))
save('combined',z)
save('original',y)
print(level(x.std()),level(z.std()),level(y.std()))


