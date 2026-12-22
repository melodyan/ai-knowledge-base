from pathlib import Path
root=Path('work');d=root/'portable'
def load(n):return (d/n).read_text(encoding='utf-8-sig').strip()+'\n'
def get(n):return (root/(n+'.py')).read_text(encoding='utf-8-sig')
def sub(s,x,y):return s[s.index(x):s.index(y,s.index(x))]
def replace(s,ds):
 for x,y in ds:
  if x not in s:raise ValueError(x)
  s=s.replace(x,y)
 return s
base=get('base');des=get('design');mm=get('motion');sc=get('score');mx=get('mix')
source=load('begin.py').replace(' | MIT-licensed tools are not required; standard packages below','')
source+=sub(base,'def blank','def card(').replace("c='#03092D'","c='#10181C'")
source+=sub(des,'@cache\ndef textart','def cover(')
source+=replace(sub(mm,'def show(','def delete('),[
 ('v=pop(p)','v=popcurve(p)'),("txt in ['*都没有*','*假装*','*推进*']","txt.strip('*') in big"),
 ("'0'+str(n)","str(n).zfill(2)"),
 ("return shade(turn(im,2),","if im.width>890:im=scale(im,890/im.width)\n return shade(turn(im,2),")])
source+=sub(mm,'@cache\ndef row','def checklist(').replace("69,INK,850","69,INK,850,fit=530")
source+=sub(mm,'@cache\ndef searchbar','def lookup(')
source+=sub(mm,'@cache\ndef top','PUSH=')
source+=load('panels.py')
source+=load('covers.py')
source+=load('music.py')
source+=sub(sc,'def T(','def save(')
source+=sub(sc,'voicings=','sections=').replace('motifs=','motifs=')
source+=sub(sc,'for start,end,seq,kind in sections','duck(music,').replace('st=ts.get(start,start);en=ts.get(end,end);','st=start;en=end;')
source+='duck(music,[(u,b,g,.23) for u,b,g in ducks])\n'+sub(sc,'music=normal','def click(')
source+=sub(sc,'def click(','click(.069')
source+=load('cues.py')
source+=sub(mx,'def level(','y=wavfile.read(')
source+='y=music*.89+fx*1.28\n'+sub(mx,'d=level(np.sqrt(np.maximum(0,avg(x*x,.12))))','def save(')
source+=load('export.py')
source=source.replace('from scipy.io import wavfile','from scipy.io import wavfile')
compile(source,'paper.py','exec')
md=load('guide.txt').replace('@@plan@@',load('example.json').strip())+'\n'+'~~~python\n'+source+'~~~\n'
assert '@@' not in md and 'D:\\' not in md and 'E:\\' not in md and 'work/' not in md
name='口播剪辑风格复现_纸上批注.md'
Path(name).write_text(md,encoding='utf-8')
print('lengths total,code',len(md),len(source))
