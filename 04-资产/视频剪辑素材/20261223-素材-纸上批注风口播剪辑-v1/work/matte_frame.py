from PIL import Image,ImageFilter
import numpy as np,onnxruntime as rt
import subprocess as sp
# still from source at 2.40
sp.run(['ffmpeg','-v','error','-y','-ss','2.40','-i','mv_20261222170504.mp4','-vf','crop=1080:1920','-frames:v','1','work/portrait.png'],check=True)
im=Image.open('work/portrait.png').convert('RGB')
s=rt.InferenceSession(r"D:\ai_tools\models\u2net.onnx")
arr=np.asarray(im.resize((320,320),Image.Resampling.LANCZOS))/255
x=((arr-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
pred=s.run(None,{'input.1':x})[0][0,0]
mask=Image.fromarray((np.clip((pred-.35)*3,0,1)*255).astype(np.uint8)).resize(im.size,Image.Resampling.BICUBIC)
mask=mask.filter(ImageFilter.GaussianBlur(1.9))
im.putalpha(mask)
im.save('work/subject.png')
prev=Image.new('RGB',im.size,'#ff572f')
prev.paste(im,mask=mask)
prev.resize((405,720)).save('work/subject_test.png')

