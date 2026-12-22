def fit(art,w):
 return scale(art,w/art.width) if art.width>w else art
def txt(s,z,col=INK,w=876):return textart(s,z,col,fit=w)
def piece(im,k,d,t,duration):
 p=t/duration
 def at(obj,x,y,r=0,span=.26):
  show(im,obj,x,y,t,duration*r,min(span,.17*duration))
 def stamp(s,sz=96,col=RED):
  return fit(marker(s,sz,col,LIGHT if col==RED else GOLD,4,48,26),860)
 deep=k in ('index','truth','duel','gauge')
 captions=dict(drop='清理记录',check='行动清单',miss='结果复盘',gauge='进度刻度',search='查找记录',jam='关键步骤',truth='重新判断')
 if k not in ('index','duel'):at(motif(captions[k],deep),540,270)
 if k=='drop':
  at(txt(d[0],108),540,464,.01)
  for j,(x,y,sz) in enumerate([(308,750,212),(527,697,188),(727,782,209),(426,892,137),(625,922,122),(816,626,98)]):
   f=clamp((p-.403-.0166*j)/.153)
   if p>.01+j*.0147 and f<1:
    s=max(2,int(sz*max(.12,ease((p-.01-j*.0147)/.072)*(1-f*.73))))
    g=gear(sz,RED if j%2 else INK,10).resize((s,s),FAST).rotate(26*t*(-1)**j+110*f,FAST)
    put(im,g,x+(540-x)*f,y+(1081-y)*f**1.8)
  q=max(0,t-.62*duration)
  at(binart(375),540,1141+14*math.sin(22*q)*math.exp(-5*q),.015)
  under(im,540,475,775,t-duration*.516)
  at(stamp(d[1],129),540,759,.606,.22)
 elif k in ('check','miss'):
  missed=k=='miss';num=len(d)-1
  at(txt(d[0],98),540,451,.007)
  for j,val in enumerate(d[1:]):
   y=(724+j*192 if num==2 else 651+j*171) if not missed or num<=2 else 603+j*146
   r=(.148+j*.46/num) if missed else (-.025+j*.63/num)
   at(row(val,j+1),540,y,r,.20)
   if not missed:at(tick(104),880,y-15,r+.06,.17)
   else:at(cross(92),877,y-7,.746+j*.031,.19)
  if missed:at(stamp(P.get('miss_stamp','未完成'),94),540,1150 if num==2 else 1215,.76,.22)
  else:under(im,540,524,636,t-duration*.70)
 elif k=='duel':
  at(motif(d[0],True),540,280)
  for j in (0,1):
   card=rrect(874,351,18,PAPER if j else '#34434B')
   put(card,txt(d[1+2*j],54,INK if j else PAPER,810),437,78)
   put(card,txt(d[2+2*j],144,RED if j else LIGHT,800),437,224)
   at(shade(card,alpha=.26,dy=12,blur=9),540,597+j*447,.50 if j else .02,.32)
  if p<.504:wheel(im,540,1065,204,GOLD,235*t,10)
  under(im,540,1213,488,t-.781*duration,GOLD)
  at(txt(d[5],43,PAPER),540,1300,.793)
 elif k=='index':
  at(txt(d[0],117,GOLD),540,455,.02)
  for j,val in enumerate(d[1:]):at(rule(j+1,val),540,(720+j*163 if len(d)==5 else 798+j*191),.054+j*.49/(len(d)-1),.23)
 elif k=='search':
  at(txt(d[0],110),540,483,.01)
  at(searchbar(),540,754,.023)
  word=d[1][:int(clamp((p-.048)/.178)*len(d[1]))]
  if word:
   art=txt(word,70,INK,630)
   put(im,art,285+art.width/2,749)
   if int(t*3)%2==0 and p<.43:ImageDraw.Draw(im).line((296+art.width,708,296+art.width,790),RED,width=7)
  for j,v in enumerate(d[2:-1]):
   x=540+(j-(len(d)-4)/2)*280
   at(fit(marker(v,54,INK if j!=1 else RED,LIGHT,3-j*3,29,24),255),x,983,.35+.43*j/(len(d)-3))
  at(txt(d[-1],60,RED),540,1203,.83)
 elif k=='gauge':
  at(txt(d[0],102,PAPER),540,472,.005)
  val=int(d[1]);q=ease((p-.031)/.374)
  if p>.025:
   put(im,label(str(round(q*val)),253,GOLD,900,'en',space=-7,fit=510),438,799)
   write(im,'分',746,855,106,LIGHT)
  for j in range(10):at(rrect(62,112,6,GOLD if j<round(q*val/10) else '#445365'),185+j*79,1037,.017+j*.0094,.21)
  at(txt(d[2],52,LIGHT),540,1224,.50)
 elif k=='jam':
  at(txt(d[0],93),540,484,.01)
  ang=112*min(t,duration*.209)+(math.sin(28*t)*3 if .209<p<.671 else 0)+146*max(t-duration*.671,0)
  for j in range(3):wheel(im,277+263*j,863,282,RED if j==1 and p<.671 else INK,-ang+15 if j==1 else ang)
  if p<.671:at(stamp(d[1],64),540,1178,.226)
  else:at(stamp(d[2],64,INK),540,1178,.671)
 elif k=='truth':
  wheel(im,540,693,548,'#34444C',min(t,duration*.623)*134)
  at(txt(d[0],143,LIGHT),540,701,.202)
  under(im,540,712,682,t-duration*.538)
  at(stamp(d[1],136),540,1083,.597,.24)
def paint(im,i,cv):
 t=i/30
 for u,b,k,d in cards:
  if u<=t<b:
   im=bg('black' if k in ('duel','index','gauge','truth') else 'paper').copy()
   piece(im,k,d,t-u,b-u)
   break
 else:
  put(im,fade(),0,1308,False)
  for u,b,k,l,r in heads:
   if u<=t<b:
    kind=dict(tag='双色条',step='编号',black='黑纸条',red='红纸条',thought='拟声')[k]
    dy=round(math.sin((t-u)*15)*6) if k=='thought' and b-t<.49 else 0
    show(im,fit(top(kind,l,r),540*1.68),540,HY+dy,t-u,0,.24,53)
    break
 first,last,s=next(row for row in subs if row[0]<=min(i,voice_end-1)<row[1])
 put(im,subart(s),X,Y+12*(1-ease((i-first)/3.6)))
 if i<18 or i>=N-24:
  enter=i<18
  m=14*(ease(i/18) if enter else 1-smooth((i-N+24)/23))
  dy=m*H/W;art=cv.resize((W,H),FAST,box=(m,dy,W-m,H-dy))
  sy=-H*smooth((i-11)/7) if enter else H*(smooth((i-N+24)/9)-1)
  im.paste(art,(0,round(sy)))
 return im
