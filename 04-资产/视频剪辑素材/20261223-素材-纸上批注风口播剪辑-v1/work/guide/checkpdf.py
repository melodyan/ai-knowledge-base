import pypdfium2 as pdf
from PIL import Image,ImageDraw
from pathlib import Path
import math
P=Path('剪辑复现/不要重复造轮子_剪辑复现手册.pdf')
doc=pdf.PdfDocument(str(P))
print('count',len(doc),'size',P.stat().st_size)
out=Image.new('RGB',(230*5,336*math.ceil(len(doc)/5)),'#dbe4ee')
for i,page in enumerate(doc):
 bmp=page.render(scale=1.15);img=bmp.to_pil().convert('RGB')
 img.save(f'work/guide/p{i+1}.png')
 img.thumbnail((222,316))
 out.paste(img,(i%5*230+4,i//5*336+3));ImageDraw.Draw(out).text((i%5*230+109,i//5*336+318),str(i+1),fill='black')
 out.save('work/guide/pages.jpg',quality=91) if i+1==len(doc) else None
 bmp.close()
 text=page.get_textpage().get_text_range()
 print(i+1,len(text),text[:17].replace('\n','').replace('\r',''),text[-19:].replace('\n','').replace('\r',''))
 page.close()
doc.close()
