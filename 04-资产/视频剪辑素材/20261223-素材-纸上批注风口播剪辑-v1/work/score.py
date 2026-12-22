import numpy as np
from scipy import signal as sig
from scipy.io import wavfile as wav
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
from timeline import ts,total
import os
os.makedirs('work/audio',exist_ok=True)
rng=np.random.default_rng(1222); sr=48000; n=round(total*sr)
def T(d):return np.arange(round(d*sr))/sr
def osc(t,f,ph=0):return np.sin(np.pi*2*t*f+ph)
def noise(t):return rng.standard_normal(len(t))
def filt(x,f,mode='lowpass',order=2):return sig.sosfilt(sig.butter(order,f,btype=mode,fs=sr,output='sos'),x)
def hz(k):return 440*2**((k-69)/12)
def add(dst,t,s,g,p=0):
 k=round(t*sr)
 if k<0:s=s[-k:];k=0
 s=s[:max(0,len(dst)-k)]
 if len(s)==0:return
 dst[k:k+len(s),0]+=s*g*np.sqrt(1-p)
 dst[k:k+len(s),1]+=s*g*np.sqrt(1+p)
def env(t,d,a=.004,r=.07):
 return np.minimum(1,t/a)*np.minimum(1,np.maximum(0,d-t)/r)
def key(k,d,bright=False):
 t=T(d);f=hz(k)
 a=osc(t,f, 1.25*np.sin(2*np.pi*f*2.005*t)*np.exp(-11*t))
 b=osc(t,f*1.0028,.05)
 tone=.69*a+.31*b+.26*osc(t,f*2.002)*np.exp(-8*t)+.055*osc(t,f*4.02)*np.exp(-6*t)
 if bright:tone+=.22*osc(t,f*3.01)*np.exp(-7*t)
 return tone*env(t,d,.003 if bright else .012,.12)*np.exp(-(6.8 if bright else 2.72)*t)
def bass(k,d):
 t=T(d);f=hz(k)
 return np.tanh(1.35*(osc(t,f)+.34*osc(t,f*2.001,.12)+.14*osc(t,3*f)*np.exp(-7*t)))*env(t,d,.007,.1)*np.exp(-1.68*t)
def kick():
 t=T(.36)
 return (np.sin(2*np.pi*(53*t+2.65*(1-np.exp(-42*t))))+.085*filt(noise(t),4500)*np.exp(-320*t))*env(t,.36,.001)*np.exp(-14*t)
def rim():
 t=T(.19)
 a=osc(t,390)*np.exp(-75*t)+.62*osc(t,760)*np.exp(-100*t)
 for td in (0,.008,.014):
  a+=1.27*filt(noise(t),[1050,4700],'bandpass')*np.exp(-38*np.maximum(t-td,0))*(t>td)
 return a*env(t,.19,.0003,.02)
def hat(long=False):
 t=T(.19);return filt(noise(t),[5600,14300],'bandpass')*np.exp(-(25 if long else 65)*t)*env(t,.19,.001,.035)
def normal(x,db):
 return x*(10**(db/20)/np.sqrt(np.mean(x*x)))
def duck(x,knots):
 seq=np.arange(n)/sr
 for a,b,ratio,tran in knots:
  amp=1-(1-ratio)*np.interp(seq,[a-tran,a,b,b+tran],[0,1,1,0])
  x*=amp[:,None]
def save(name,x):
 wav.write('work/audio/'+name+'.wav',sr,np.int16(np.clip(x,-.999,.999)*32767))
keys=np.zeros((n,2)); beats=np.zeros_like(keys);fx=np.zeros_like(keys)
# E minor groove, D major release, two-bar chromatic turn
voicings=[(40,[55,59,62,66]),(33,[55,59,61,66]),(38,[54,57,61,64]),(35,[54,57,61,62]),(36,[55,59,62,64]),(35,[54,57,60,63]),(31,[55,59,62,69]),(33,[55,57,62,64])]
motifs=[[(.5,71),(.82,74),(2.55,78),(3.3,74)],[(1.2,69),(1.55,71),(2.81,73)],[(.28,76),(1.78,73),(2.32,69)],[(.75,74),(1.52,71),(2.75,66)],[(.5,71),(1.54,72),(2.75,76)],[(.73,66),(1.33,69),(2.77,75)],[(.5,74),(1,71),(2.5,67),(3.29,69)],[(.55,69),(2.5,74)]]
sections=[(0,'why',[0,4,5],'float'),('why','desk',[0,1,2,3,0,1,2,4,5],'walk'),('desk','easy',[0,1,2,3,4,7,6,5],'home'),('easy','loop',[0,1,4,5],'walk'),('loop','oath',[0,3,4,1,4,5],'thin'),('oath','second',[0,1,2,3,0,1,2,3,4,7,5],'walk'),('second','end',[0,1,2,3,6,1,4,5],'walk'),('end','ask',[0,3,4,5],'coda'),('ask',132.25,[6,7,2],'final')]
for start,end,seq,kind in sections:
 st=ts.get(start,start);en=ts.get(end,end);beat=(en-st)/len(seq)/4
 for i,h in enumerate(seq):
  bar=st+i*4*beat; root,chord=voicings[h]
  last=i==len(seq)-1
  plain=kind in ('coda','final','thin') or (kind in ('home','float') and i<2)
  # staggered electric piano
  pattern=[(0,3.96,.61)] if plain else [(.02,.95,.73),(1.56,.76,.45),(2.77,.92,.52)]
  if kind=='thin':pattern=[(.52,1.04,.46),(2.51,.97,.43)]
  if kind=='final' and last:pattern=[(0,3.94,.9)]
  for b,d,v in pattern:
   for j,k in enumerate(chord):
    add(keys,bar+b*beat+.009*j,key(k,d*beat),v*(.88+.18*rng.random()),-.37+.23*j)
  for j,(pos,k) in enumerate(motifs[h]):
   if kind=='thin' or kind=='home' and i%2==0 or kind=='walk' and i%4==2:continue
   if kind=='final' and last:continue
   add(keys,bar+pos*beat,key(k,beat*1.28,True),.40 if kind!='coda' else .56,(-1)**j*.22)
  if kind=='final' and last:
   for j,k in enumerate([66,69,73,76]):add(keys,bar+.128*j,key(k,2.36),.7,-.44+.23*j)
  if plain:base=[(0,root,3.2)]
  else:base=[(0,root,1.14),(1.28,root+7,.51),(2.52,root,.87),(3.28,root+12,.6)]
  for p,k,d in base:
   if kind=='thin' and i<2:continue
   add(beats,bar+beat*p,bass(k,beat*d),1.1 if plain else 1.33)
  if plain:continue
  for p in ([0,1.51,2.73] if i%2==0 else [0,1.3,2.5,3.32]):
   if last and p>=2.6:continue
   add(beats,bar+p*beat,kick(),2.56)
  for p in (1.025,3.025):
   if last and p>2:continue
   add(beats,bar+p*beat,rim(),.43,.12)
  for j in range(8):
   if last and j>4:break
   if j%2==0 and kind=='home':continue
   add(beats,bar+beat*(j*.5+.048*(j%2))+rng.uniform(0,.01),hat(j==5 and i%2==1),.17 if j%2 else .106,.33*(-1)**j)
# stereo reflections and tape echo
for dt,wt in [(.021,.11),(.036,.085),(.083,.051),(.236,.12),(.372,.09),(.566,.056)]:
 m=int(dt*sr)
 keys[m:,:]+=wt*keys[:-m,::-1]
music=keys+beats
duck(music,[(0,.24,.25,.45),(5.61,7.1,.17,.18),(59.85,62.80,.15,.38),(70.43,71.68,.06,.26),(121,123.36,.25,.27),(129.69,131.3,.64,.23)])
music=normal(music,-33.5)
music[-sr:]*=np.linspace(1,0,sr)[:,None]
def click(at,pitch=1,ga=.95,pan=0):
 t=T(.1);x=(.52*osc(t,810*pitch)+.26*osc(t,1450*pitch)+.65*filt(noise(t),[400,5500],'bandpass'))*np.exp(-91*t)
 add(fx,at,x*env(t,.1,.0007,.02),ga,pan)
def pop(at,k=71,ga=.67,pan=0):
 t=T(.22);x=np.sin(2*np.pi*(t*hz(k)-1.5*(1-np.exp(-85*t))))*np.exp(-29*t)
 add(fx,at,x*env(t,.22,.002,.024),ga,pan)
def bell(at,k,ga=.47,pan=0):
 t=T(.94);x=(osc(t,hz(k))+.23*osc(t,hz(k)*2.008)+.12*osc(t,hz(k)*3.981))*np.exp(-6.6*t)
 add(fx,at,x*env(t,.94,.003),ga,pan);add(fx,at+.2,x,.17*ga,-pan)
def wind(at,d=.38,g=.42):
 t=T(d);x=filt(noise(t),[310,2450],'bandpass')*np.sin(np.pi*t/d)**3
 add(fx,at-d*.64,x*t/d,g,.46);add(fx,at-d*.64,x*(1-t/d),g,-.46)
def hit(at,g=.65):
 t=T(.65);add(fx,at,np.sin(2*np.pi*(58*t+3.68*(1-np.exp(-32*t))))*env(t,.65,.002)*np.exp(-8*t),g)
def paper(at,d=.235,g=.45):
 t=T(d);v=filt(noise(t),[970,6150],'bandpass')*(.56+.19*osc(t,53)+.23*osc(t,129))*np.sin(t*np.pi/d)**.8
 add(fx,at,v,g,-.11)
def metal(at,g=.5):
 t=T(.51)
 tone=sum(osc(t,k)*np.exp(-dec*t) for k,dec in [(274,18),(637,25),(1093,30),(1825,54)])
 add(fx,at,(tone*.58+noise(t)*np.exp(-134*t)*.31)*env(t,.51,.001,.08),g,.10)
def ratchet(at):
 for i in range(9):
  click(at+.052*i+.003*i**2, .67+.039*i,.41-.028*i,.24-i*.06)
click(.069,.72,.63);paper(.36,.19,.35)
for t in [2.34,2.53,2.72,2.91]:click(t,1.19,.37)
wind(4.01,.28,.28);ratchet(4.09);paper(5.62,.31,.42);metal(6.04,.44);hit(6.09,.74)
for t in [7.16,10.82,19.25,21.27,29.87,43.81,51.99,57.29,63.11,77.94,81.97,94.45,97.5,109.34,111.32,116.86,125.22,127.99]:click(t,.93,.54)
for t in [14.64,32.74,67.77,75.58,87.31,101.56,113.22,119.37,131.37]:wind(t,.32,.29)
for t,k in [(14.84,64),(15.53,67),(16.22,71),(16.82,74)]:pop(t,k,.56)
bell(17.83,76,.24);paper(22.98);paper(25.95,.23,.33)
for t in [32.89,36.88,48.3,71.8,97.57,109.33]:hit(t,.56)
ratchet(33.13);click(36.19,1.33,.66);bell(39.12,74,.37);bell(39.25,78,.29)
ratchet(54.7)
for t in [60.42,60.94,62.11]:pop(t,71,.31)
for t in [68.48,69.41]:click(t,1.36,.59)
paper(70.75,.185,.39);metal(70.94,.26)
for t in [75.64,76.07,76.5]:click(t,1.04,.68)
for t in [78.13,97.6,109.49]:paper(t,.25,.46);pop(t+.13,66,.43)
for t in [87.94,88.22,88.55,89.8,91.32,92.6]:click(t,1.28,.38)
bell(93.39,74,.27);bell(93.52,78,.24)
for t in [101.95,102.2,102.45,102.7]:click(t,.92,.37)
bell(103.57,76,.36);paper(104.27)
ratchet(113.29);metal(115.66,.25)
ratchet(119.65);paper(121.29);paper(122.89,.34,.53)
bell(130.07,74,.3);bell(130.22,78,.24);click(131.61,.83,.43)
fx=fx*.049
save('music',music);save('fx',fx)
print('stems',music.max(),fx.max())

