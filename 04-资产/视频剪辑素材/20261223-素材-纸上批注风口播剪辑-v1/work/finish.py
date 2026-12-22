from motion import *
import av, subprocess as sp, time
movie=av.open('work/master.mp4')
movie.streams.video[0].thread_type='FRAME'
movie.streams.video[0].thread_count=3
cv=Image.open('发布/封面_9x16.jpg').convert('RGB')
out='发布/不要重复造轮子_成片.mp4'
args=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','pipe:0','-i','work/audio/combined.wav','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-filter_threads','2','-c:v','libx264','-crf','16.8','-preset','veryfast','-x264-params','keyint=60:min-keyint=12:aq-mode=3:aq-strength=0.85','-threads','7','-maxrate','16M','-bufsize','28M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-metadata','title=我把用AI写的工具全删了',out]
enc=sp.Popen(args,stdin=sp.PIPE)
st=time.time()
with open('work/encoding.txt','w') as log:
 for i,f in enumerate(movie.decode(video=0)):
  if i<18:
   p=ease(i/18)
   m=14*p
   im=cv.resize((W,H),FAST,box=(m,m*H/W,W-m,H-m*H/W))
   if i>=12:
    dest=render(f.to_image(),i)
    y=int(H*(1-smooth((i-11)/7)))
    dest.paste(im,(0,y-H));im=dest
  elif i>=3944:
   t=(i-3944)/23
   m=(1-smooth(t))*14
   im=cv.resize((W,H),FAST,box=(m,m*H/W,W-m,H-m*H/W))
   if i<3953:
    dest=render(f.to_image(),i)
    y=int(H*smooth((i-3944)/9))
    dest.paste(im,(0,y-H));im=dest
  else:
   im=render(f.to_image(),i)
  enc.stdin.write(im.tobytes())
  if i%120==0:print(f'{i}/3968  {time.time()-st:.1f}s',file=log,flush=True)
 enc.stdin.close()
 assert enc.wait()==0
 print(f'{i+1}/3968  {time.time()-st:.1f}s',file=log,flush=True)
 assert i==3967
