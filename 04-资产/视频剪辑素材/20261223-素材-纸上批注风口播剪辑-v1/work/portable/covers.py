def vf(z):
 w=round(W/z/2)*2;h=round(H/z/2)*2
 return (f'fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}:(iw-ow)/2:(ih-oh)*0.52,scale=1080:1920:flags=lanczos,setsar=1'
 +(',eq=contrast=1.032:brightness=0.009:saturation=0.938,colorbalance=rs=-0.008:gs=0.004:bs=0.010:rm=0.002:gm=0.006:bm=-0.006:rh=0.010:bh=-0.023' if P.get('grade',True) else ''))
def rawcmd(t,z,c):
 return dec(t)+['-an','-vf',vf(z)+',tpad=stop_mode=clone:stop_duration=0.2','-frames:v',str(c),'-pix_fmt','rgb24','-f','rawvideo','pipe:1']
def getportrait():
 if a.portrait:
  pic=Image.open(a.portrait)
  need(pic.size==(W,H) and 'A' in pic.getbands(),'need RGBA 1080x1920')
  return pic.convert('RGBA')
 pic=Image.frombytes('RGB',(W,H),run(rawcmd(ct,1,1)))
 if a.model:
  import onnxruntime as ort
  net=ort.InferenceSession(a.model,providers=['CPUExecutionProvider'])
  x=np.asarray(pic.resize((320,320),LANC))/255
  X=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('float32')
  y=net.run(None,{net.get_inputs()[0].name:X})[0][0,0]
  mask=Image.fromarray((np.clip((y-.35)*3,0,1)*255).astype('uint8')).resize((W,H),BI)
  pic.putalpha(mask.filter(ImageFilter.GaussianBlur(1.9)))
 return pic
def cover(h,photo):
 tall=h==1920;im=bg('paper',h).copy();cy=1135 if tall else 900
 for r in [412,430,520]:ImageDraw.Draw(im).ellipse((540-r,cy-r,540+r,cy+r),outline='#B1AA98',width=2)
 for diameter,x,y,col,angle in [(438,942,880 if tall else 725,RED,-9),(370,111,1074 if tall else 903,INK,13),(128,960,1203 if tall else 1008,INK,13)]:
  put(im,turn(gear(diameter,col),angle),x,y)
 title=blank(1038,510)
 write(title,upper,519,115,185,INK,900,'cn',-8,992)
 write(title,lower,519,354,233,RED,900,'cn',-6,992)
 put(im,turn(scale(title,1 if tall else .916),3),537,368 if tall else 283)
 put(im,turn(strike(770,INK),3),523,627 if tall else 521)
 if photo.mode=='RGBA':
  pic=scale(photo.crop((0,portrait_top,1080,1920)),.913 if tall else .710)
  m=pic.getchannel('A').resize((pic.width//3,pic.height//3),LANC).filter(ImageFilter.MaxFilter(11)).resize(pic.size,LANC)
  pad=Image.new('RGBA',pic.size,LIGHT);pad.putalpha(m.point(lambda i:max(0,min(255,2*i-125))));pad.alpha_composite(pic)
  put(im,pad,round((1080-pad.width)/2),615 if tall else 500,False)
 else:
  # Use a paper-bordered portrait medallion if no foreground matte is available.
  y=int(P.get('face_top',300));need(0<=y<=840,'face_top')
  side=900 if tall else 689
  fg=photo.crop((0,y,W,y+W)).resize((side,side),LANC)
  mask=Image.new('L',(side,side));ImageDraw.Draw(mask).ellipse((0,0,side-1,side-1),255)
  fg.putalpha(mask);ctr=1114 if tall else 886
  put(im,rrect(side+30,side+30,(side+30)//2,LIGHT),540,ctr)
  put(im,fg,540,ctr)
 y=1669 if tall else 1334
 ImageDraw.Draw(im).polygon([(0,y-74),(1080,y-132),(1080,h),(0,h)],INK)
 if tall:
  ImageDraw.Draw(im).line((0,y+156,1080,y+100),fill=RED,width=10)
  for j in range(0,1200,36):ImageDraw.Draw(im).line((j,y+174-int(j*.052),j-70,h+12),fill='#273640',width=13)
 band=blank(990,205);dd=ImageDraw.Draw(band)
 dd.polygon([(3,10),(985,0),(969,62),(988,146),(962,195),(0,204),(14,157),(3,90),(17,73)],INK)
 put(band,gear(122,GOLD),108,104);write(band,bottom,566,102,103,LIGHT,900,'cn',-4,762)
 put(im,turn(band,3),538,y)
 return im
for st,en,key,fields in cards:
 for p in (.08,.34,.56,.9):
  dummy=bg('paper').copy();piece(dummy,key,fields,(en-st)*p,en-st)
for st,en,key,l,r in heads:top(dict(tag='双色条',step='编号',black='黑纸条',red='红纸条',thought='拟声')[key],l,r)
for st,en,words in subs:
 if en-st<18 or len(words.replace('*',''))>15:print('review subtitle',st,words)
 subart(words)
if a.check:
 print("Plan and graphics OK. Inspect faces, words and sound after rendering.");sys.exit(0)
out.mkdir(parents=True,exist_ok=False)
photo=getportrait()
cv=cover(1920,photo)
cv.save(out/'cover_9x16.jpg',quality=97,subsampling=0)
cover(1440,photo).save(out/'cover_3x4.jpg',quality=97,subsampling=0)
(out/'copy.txt').write_text(P['title']+'\n\n'+P['description']+'\n',encoding='utf-8-sig')
(out/'edit.json').write_text(json.dumps(P,ensure_ascii=False,indent=2),encoding='utf-8')
def stampms(i):
 j=round(1000*i/30)
 return f'{j//3600000:02d}:{j//60000%60:02d}:{j//1000%60:02d},{j%1000:03d}'
(out/'voice.srt').write_text(''.join(f'{i}\n{stampms(s)} --> {stampms(e)}\n{w.replace("*","")}\n\n' for i,(s,e,w) in enumerate(subs,1)),encoding='utf-8-sig')
