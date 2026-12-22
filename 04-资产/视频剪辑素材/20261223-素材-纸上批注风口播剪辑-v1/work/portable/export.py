def savefile(name,track,db=0):
 wavfile.write(str(out/name),sr,np.int16(np.clip(track*10**(db/20),-.999,.999)*32767))
savefile('music.wav',music,15)
savefile('fx.wav',fx,20)
savefile('mix.wav',z)
del z,y,x,fx,music,raw
dest=out/'final.mp4'
command=enc()+['-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','pipe:0','-i',str(out/'mix.wav'),'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','16.8','-x264-params','keyint=60:min-keyint=12:aq-mode=3:aq-strength=0.85','-maxrate','16M','-bufsize','28M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-ar','48000','-b:a','256k','-movflags','+faststart',str(dest)]
with sp.Popen(command,stdin=sp.PIPE) as encoder:
 for i,(base,c,start,z,mode) in enumerate(clips):
  print('render',i+1,base,c,flush=True)
  with sp.Popen(rawcmd(start,z,c),stdout=sp.PIPE) as decoder:
   for j in range(c):
    data=decoder.stdout.read(W*H*3)
    need(len(data)==W*H*3,('missing frame',base+j))
    im=Image.frombytes('RGB',(W,H),data)
    u=smooth(j/c)
    delta={'hold':0,'in':.029*u,'strong':.039*u,'out':.025*(1-u)}[mode]
    if delta:
     dx=W*delta/2;dy=H*delta/2
     im=im.resize((W,H),FAST,box=(dx,dy,W-dx,H-dy))
    if base+j==voice_end-1:last_im=im.copy()
    encoder.stdin.write(paint(im,base+j,cv).tobytes())
  need(decoder.returncode==0,'decode')
 for j in range(tail):
  encoder.stdin.write(paint(last_im.copy(),voice_end+j,cv).tobytes())
need(encoder.returncode==0,'encode')
streams=probe(dest)['streams']
need(int(streams[0]['nb_frames'])==N and abs(float(streams[1]['duration'])-N/30)<1/30,'output timing')
meter=sp.run(['ffmpeg','-v','info','-nostats','-xerror','-i',str(dest),'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],check=True,stderr=sp.PIPE).stderr.decode('utf-8','replace')
print(meter[-590:])
(out/'meter.txt').write_text(meter[-900:],encoding='utf-8')
