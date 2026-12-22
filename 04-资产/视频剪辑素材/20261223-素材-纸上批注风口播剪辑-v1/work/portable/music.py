rng=np.random.default_rng(1222)
keys=np.zeros((n,2));beats=np.zeros_like(keys);fx=np.zeros_like(keys)
def bars(u,b,k):
 count=max(1,round((b-u)*100/240))
 seq=([0,1,2,3]*((count+3)//4))[:count]
 if k=='final':seq[-min(3,count):]=[6,7,2][-min(3,count):]
 elif count>=3:seq[-2:]=[4,5]
 return u,b,seq,k
if not musicplan:musicplan=[(0,total,'walk')]
sections=[bars(*item) for item in musicplan]
for start,end,seq,style in sections:
 bpm=240*len(seq)/(end-start)
 if not 86<=bpm<=119:print('review tempo:',start,bpm)
print('music',sections,flush=True)
