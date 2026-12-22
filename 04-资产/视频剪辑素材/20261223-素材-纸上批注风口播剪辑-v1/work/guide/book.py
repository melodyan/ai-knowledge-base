from info import *
from html import escape as esc
import base64
pages=[]
def img(n):
 f=D/(n if isinstance(n,str) else 'f'+str(round(100*n))+'.jpg')
 return 'data:image/jpeg;base64,'+base64.b64encode(f.read_bytes()).decode()
def page(k,title,lead,body):
 pages.append((k,title,lead,body))
def para(t):return '<p>'+t+'</p>'
def h(s):return '<h3>'+s+'</h3>'
def section(t,b):return h(t)+para(b)
def note(t,b,cls='note'):return f'<div class="{cls}"><b>{t}</b>{b}</div>'
def tip(t,b):return note(t,b,'tip')
def grid(a,b):return f'<div class="grid"><div>{a}</div><div>{b}</div></div>'
def cue(t,l=None,kind='v'):return f'<button type="button" class="cue" data-at="{t}" data-type="{kind}">{l or fn(t)}</button>'
def figure(t,label):
 if isinstance(t,str):
  im=f'<div class="pic"><img src="{img(t)}" alt="{label}"></div>';time=''
 else:
  im=f'<button class="pic" data-at="{t}" data-type="v"><img src="{img(t)}" alt="{label}"><span class="play">▶ 看片段</span></button>';time='<span>'+fn(t)+'</span>'
 return f'<figure class="still">{im}<figcaption>{time}{label}</figcaption></figure>'
def strip(*items):return '<div class="strip">'+''.join(figure(*i) for i in items)+'</div>'
def rail(x,y):return '<div class="rail">'+x+'<div>'+y+'</div></div>'
def band(*vs):return '<div class="band">'+''.join(f'<div><b>{k}</b>{v}</div>' for k,v in vs)+'</div>'
def tab(header,rows,cl='',widths=[]):
 cols='<colgroup>'+''.join(f'<col style="width:{x}%">' for x in widths)+'</colgroup>' if widths else ''
 return '<table class="'+cl+'">'+cols+'<thead><tr>'+''.join(f'<th>{t}</th>' for t in header.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{t}</td>' for t in row)+'</tr>' for row in rows)+'</tbody></table>'
def ol(*items,cls=''):return '<ol class="'+cls+'">'+''.join('<li>'+t+'</li>' for t in items)+'</ol>'
def media(*items):return '<div class="online">'+''.join(f'<button class="speaker" data-type="{k}" data-at="{t}">▶  {v}</button>' for k,t,v in items)+'</div>'
def pre(t):return '<pre>'+t+'</pre>'
def sc(t):return f'{t:.3f}'.rstrip('0').rstrip('.')
def clr(c,t,dk=0):return f'<div class="swatch" style="background:{c};color:{"#111633" if dk else "#fff"}">{t}<small>{c}</small></div>'
def swatch():return '<div class="colorgroup">'+''.join(clr(*r) for r in [('#284BFF','信息蓝'),('#FFE452','动作黄',1),('#111633','深墨'),('#FFFEF5','纸白',1),('#080F24','字幕描边'),('#BDCEFF','辅助信息',1),('#FFAA75','提醒',1),('#FF6646','删除线',1)])+'</div>'

