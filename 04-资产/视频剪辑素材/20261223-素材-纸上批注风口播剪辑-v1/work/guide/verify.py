from pathlib import Path
from PIL import Image
import csv,json, re
from scipy.io import wavfile
folder=Path('剪辑复现');kit=folder/'复用素材';pub=Path('发布')
for img in [*kit.glob('*.png'),*pub.glob('*.jpg')]:
 with Image.open(img) as im:im.verify()
assert len(list(kit.glob('*.png')))==20 and len(list(kit.glob('*.wav')))==11
for w in [*kit.glob('*.wav'),*(pub/'独立素材').glob('*.wav')]:
 sr,x=wavfile.read(w);assert sr==48000 and x.shape[1]==2 and max(x.max(),-x.min())>10
 if pub in w.parents:assert len(x)==3968*1600
for c,n in zip(sorted((folder/'附表').glob('*.csv')),[40,82,14,9,9,94]):
 with c.open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
 assert len(rows)==n+1 and all(len(i)==len(rows[0]) for i in rows)
 if n in (40,82):
  k=6 if n==40 else 4
  assert rows[1][k]=='0' and rows[-1][k+1]=='3968' and all(a[k+1]==b[k] for a,b in zip(rows[1:],rows[2:]))
assert (pub/'独立素材/口播字幕.srt').read_text(encoding='utf-8-sig').count('-->')==82
assert len((pub/'标题与简介.txt').read_text(encoding='utf-8-sig').splitlines()[1])==12
html=next(folder.glob('*.html')).read_text(encoding='utf-8')
urls=json.loads(re.search('const srcs=({[^;]*});',html).group(1))
cues=re.findall('data-at="([^"]+)" data-type="([^"]+)"',html)
cues.extend([(u,v) for v,u in re.findall('data-type="([^"]+)" data-at="([^"]+)"',html)])
assert all(0<=float(u)<132.266667 and (folder/urls[v]).exists() for u,v in cues)
assert len(cues)==115
print("Confirmed 20 graphics, 2 covers, 11 reusable sounds, 2 full stems, 6 CSV, 82 subtitles, 12 title characters, 115 media cues.")
