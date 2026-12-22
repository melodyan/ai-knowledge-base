events=[]
def cue(t,k,gain=1):
 if 0<=t<total:events.append((t,k,gain))
cue(.069,'click',.7);cue(.36,'paper',.75)
for u,b,k,l,r in heads:
 if u>.8:cue(u,'paper' if k in ('step','tag') else 'pop',.8)
 if k=='step':cue(u+.13,'pop',.7)
for u,b,k,d in cards:
 dur=b-u
 def hitat(r,name,g=1):cue(u+dur*r,name,g)
 hitat(0,'wind',.75)
 if k=='drop':
  for pos,typ in ((.049,'ratchet'),(.525,'paper'),(.658,'metal'),(.674,'hit')):hitat(pos,typ)
 elif k=='check':
  for j in range(len(d)-1):hitat(.04+j*.63/(len(d)-1),'p'+str(j))
  hitat(.8,'bell',.63)
 elif k=='miss':
  for j in range(len(d)-1):hitat(.17+j*.46/(len(d)-1),'click')
  hitat(.75,'paper');hitat(.805,'metal',.55)
 elif k=='duel':
  hitat(.018,'hit');hitat(.05,'ratchet');hitat(.50,'hit',.75);hitat(.79,'bell')
 elif k=='index':
  for j in range(len(d)-1):hitat(.054+j*.49/(len(d)-1),'click')
 elif k=='search':
  for j in range(min(6,len(d[1]))):hitat(.08+.031*j,'click',.6)
  for j in range(len(d)-3):hitat(.35+.43*j/(len(d)-3),'click',.8)
  hitat(.85,'bell',.72)
 elif k=='gauge':
  for j in range(4):hitat(.08+.054*j,'click',.7)
  hitat(.42,'bell');hitat(.56,'paper')
 elif k=='jam':
  hitat(.02,'ratchet');hitat(.69,'metal',.6)
 elif k=='truth':
  hitat(.05,'ratchet');hitat(.54,'paper');hitat(.615,'hit',.6)
cue(max(0,total-.8),'wind',.65)
for u,k,g in P.get('fx',[]):cue(sec(u),k,g)
for t,k,g in sorted(events):
 if k=='click':click(t,1,.54*g)
 elif k in ('p0','p1','p2','p3','pop'):pop(t,dict(p0=64,p1=67,p2=71,p3=74,pop=71)[k],.51*g)
 elif k=='bell':bell(t,74,.33*g);bell(t+.13,78,.26*g)
 elif k=='wind':wind(t,.32,.38*g)
 elif k=='hit':hit(t,.60*g)
 elif k=='paper':paper(t,.235,.43*g)
 elif k=='metal':metal(t,.44*g)
 elif k=='ratchet':
  for j in range(9):click(t+.052*j+.003*j*j,.67+.039*j,(.41-.028*j)*g,.24-j*.06)
 else:raise ValueError(k)
fx*=.049*10**(P.get('fx_db',0)/20)
music*=10**(P.get('music_db',0)/20)
del keys,beats
(out/'events.json').write_text(json.dumps(dict(music=sections,fx=sorted(events)),indent=2),encoding='utf-8')
samples=np.frombuffer(run(dec()+['-vn','-ac','1','-ar',str(sr),'-f','s16le','pipe:1']),dtype='<i2')
buf=[]
for f,c,t,_,_ in clips:
 at=round(sr*t);length=c*1600
 v=samples[at:at+length].astype(float)
 need(len(v)>=length-.12*sr,'missing audio')
 v=np.pad(v,(0,length-len(v)))
 fade_len=int(.011*sr);v[:fade_len]*=np.linspace(0,1,fade_len);v[-fade_len:]*=np.linspace(1,0,fade_len)
 buf.append(v)
raw=np.pad(np.concatenate(buf),(0,tail*1600));s=sr
need(raw.std()>8,'silent voice')
del buf,samples
