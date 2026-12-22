import sys,ast,re,csv,math,json,statistics as st
from pathlib import Path
sys.path.insert(0,'work')
from timeline import *
import motion as m
from frames import D,F
O=Path('剪辑复现');X=O/'附表';K=O/'复用素材'
def csvwrite(name,header,rows):
 with (X/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(header.split('|'));w.writerows(rows)
def nm(x):return round(x,3)
def fr(i):return f'{i//1800:02d}:{(i//30)%60:02d}:{i%30:02d}'
def fn(t):return fr(round(t*30))
names='动机 全删了 反问 找到开源 有想法 四步清单 行动力 早已有了 效果更好 引出案例 比较范围 自己写 直接用 仍不适配 核心跑通 太顺手 上头 内心戏 自问 两项落空 立规矩 看全貌 先找成品 前置规则 先调研 GitHub 平台搜索 再动手 八十分 放过细节 先干活 真痛点 先用顺 卡住 再去改 造轮子 揭示代价 提问 吃灰 收尾'.split()
reasons='从明确动机开口，暂缓术语|把删除动作画出来|切回脸，解释代码能用|去掉原句中间长停顿|把冲动说成一句口语|四个动词分别打勾|保留反问和转折|先说功能已经存在|保留三次并列的节拍|略去公司旧事和旁支|限定只谈代码模块|只标作个人估计|对比开源启动时间|马上补充适配限制|说明仍可直接做事|转到为什么会沉迷|用整天没干正事引出矛盾|保留两次再跑一遍|让反问自己成立|用两次打叉回扣清单|交代改习惯的原因|剪短给我和 AI 之间的犹豫|先给第一条判断|具体讲怎么提醒 AI|选第二遍完整表达|用统一搜索图遮住重说|补充搜索范围|找不到才自己写|第二条先给判断门槛|缩短两句之间停顿|把时间交还给内容|切近景落第三条|去掉反复铺垫|红齿轮停住，指出问题|齿轮复转，说明再改|保留假装后的表演停顿|划掉假装推进，点出代价|问观众自己的体验|压掉反问中间长空档|最后只留一个行动目标'.split('|')
assert len(names)==len(reasons)==len(scenes)==40
def zoom(id):
 if id in m.PUSH:return '缓推，裁边 '+('3.9%' if id in ['loop','open'] else '2.9%')
 return '缓退，裁边 2.5%→0' if id in m.PULL else '固定'
clips=[]
for j,(s,title,how) in enumerate(zip(scenes,names,reasons),1):
 w=round(1080/s.zoom/2)*2;h=round(1920/s.zoom/2)*2;y=round((1920-h)*.52/2)*2
 vis=' / '.join(k for k,a,b,*_ in m.SCREENS if min(s.end,b)-max(s.t,a)>.0001)
 vis=vis or ('封面转真人' if s.name=='open' else '真人转封面' if s.name=='out' else '真人')
 if s.name in ('works','end'):vis+=' 与真人'
 clips.append([j,title,s.name,nm(s.a),nm(s.b),nm(s.a+s.dt),s.frame,s.frame+s.count,fr(s.frame),fr(s.frame+s.count),s.count,nm(s.dt),s.zoom,w,h,(1088-w)//2,y,zoom(s.name),vis,how,'，'.join(c.replace('*','') for a,b,c,n in subs if n==s.name)])
score=Path('work/score.py').read_text(encoding='utf8')
seqs={t.targets[0].id:ast.literal_eval(t.value) for t in ast.parse(score).body if isinstance(t,ast.Assign) and isinstance(t.targets[0],ast.Name) and t.targets[0].id in ('sections','voicings','motifs')}
def fxinfo():
 ev=[]
 def tap(name):
  def single(t,*p):
   st=t-.64*(p[0] if p else .38) if name=='wind' else t
   ev.append([nm(t),nm(st),fn(t),name,dict(click='按键',pop='弹出',bell='提示铃',hit='低频落点',wind='掠过',paper='划纸',metal='金属落点',ratchet='棘轮组')[name],'、'.join(str(round(k,5)) for k in p) or '默认',next(n for s,n in zip(scenes,names) if s.t<=t<s.end)])
  return single
 d={k:tap(k) for k in ['click','pop','bell','wind','hit','paper','metal','ratchet']};d['ts']=ts
 exec(score[score.index('click(.069'):score.index('fx=fx*.049')],d)
 return sorted(ev)
fx=fxinfo()
music=[]
for a,b,sequence,style in seqs['sections']:
 t,e=ts.get(a,a),ts.get(b,b)
 music.append([nm(t),nm(e),style,len(sequence),nm(240*len(sequence)/(e-t)),' '.join(map(str,sequence))])
def toframe(t):return math.ceil(t*30-.003)
subrows=[]
for i,(a,b,c,n) in enumerate(subs,1):
 z=94 if c in ['*都没有*','*假装*','*推进*'] else 68
 subrows.append([i,n,nm(a),nm(b),toframe(a),toframe(b),nm(b-a),c.replace('*',''),' / '.join(c.split('*')[1::2]),c,z,528,1464])
screen_sec=sum((toframe(b)-toframe(a))/30 for k,a,b,u,d in m.SCREENS)
numyellow=sum(bool(row[8]) for row in subrows)
def exports():
 csvwrite('01_逐镜剪辑表','序号|内容|镜头ID|原片入点秒|原片计划出点秒|按整帧折算原片出点秒|成片入帧|成片出帧不含|入分秒帧|出分秒帧|帧数|时长秒|基础倍率|裁宽|裁高|水平居中理论左缘|裁顶|附加推拉|可见画面|剪辑用意|字幕合并',clips)
 csvwrite('02_逐句字幕','序号|镜头ID|入秒|出秒|开始帧|结束帧不含|时长秒|显示文字|着黄词|星号标记原文|初始字号px|中心X|中心Y',subrows)
 csvwrite('03_花字定位','类型|入秒|出秒|锚点X|锚点Y|第一块|第二块|出现时长秒|起始Y偏移|备注',[[k,nm(a),nm(b),x,y,l,r,.24,53,'首尾参考封面覆盖' if a==0 or b==131.5 else ''] for k,a,b,x,y,l,r in m.HEAD])
 csvwrite('04_全屏贴片','名称|入秒|出秒|入帧|出帧不含|帧数|底色|函数',[[n,nm(a),nm(b),toframe(a),toframe(b),toframe(b)-toframe(a),v,fn.__name__ if n!='两项未做' else 'checklist(empty=True)'] for n,a,b,v,fn in m.SCREENS])
 csvwrite('05_配乐分段','开始秒|结束秒|段落ID|小节数|每分钟拍数|和弦索引从零开始',music)
 csvwrite('06_音效落点','提示点秒|声音起点秒|最近帧分秒帧|音色|用途|参数按源码函数顺序|对应镜头',fx)
 js={'说明':'时间数据仅供本片核对，换片按语义重做。非剪辑软件工程格式。','可移植起点':dict(canvas=[1080,1920],fps=30,origin='左上，x 向右、y 向下，通常用中心锚点，逆时针为正',palette={'paper':m.PAPER,'ink':m.INK,'warning':m.RED,'gold':m.GOLD,'light':m.LIGHT,'subtitle':'#FFFFFF','outline':'#0D131A'},font=dict(cn='NotoSansSC-VF.ttf',weight=900,digits='ariblk.ttf',list='consolab.ttf'),subtitle=dict(anchor=[528,1464],size=68,space=-1,segment_gap=4,stroke=5,max_width=866,shadow=['#06101A',.72,6,0,7],rise=12,seconds=.12,anticipation=.05,emphasis='*词*',large_size=94),label=dict(x=540,y_range=[188,209],font_sizes=[68,71],height=124,angle=2.2,step_font=[64,72],angle_step=2),entry=dict(duration=.26,labels_duration=.24,y_offset=62,labels_y_offset=53,start_scale=.90,easing='v=1+2.36*(u-1)^3+1.36*(u-1)^2',opacity='min(1,3*u)',scale='0.9+0.1*v',y='target+offset*(1-v)'),audio=dict(sample_rate=48000,music_export_fader_start_dB=-16.01,fx_export_fader_start_dB=-17.86),export=dict(codec='libx264',crf=16.8,maxrate='16M',bufsize='28M',gop_max=60,audio='AAC 256k',color='bt709',pix_fmt='yuv420p')),'参考片':dict(duration=total,frame_count=3968,integrated_lufs=-14.7,true_peak_dbtp=-1.2,badges=m.HEAD,screens=[(k,nm(a),nm(b),mode) for k,a,b,mode,fn in m.SCREENS],music=music,score=seqs)}
 (X/'07_风格参数.json').write_text(json.dumps(js,ensure_ascii=False,indent=2),encoding='utf8')
 print('panels',screen_sec, 'fraction',screen_sec/total,'fx',len(fx),'subs',len(subrows),'clip',len(clips),'badge',len(m.HEAD),'yellow',numyellow,'median',st.median(s.dt for s in scenes),st.median(b-a for a,b,c,n in subs))
 print(music)
 assert len(subs)==82 and len(clips)==40 and sum(c[10] for c in clips)==3968
 assert all(c[-1] for c in clips)
 assert all(x[5]==y[4] for x,y in zip(subrows,subrows[1:]))
 print('start',clips[0], 'minmax',min(a[6] for a in subrows),max(a[6] for a in subrows))
if __name__=='__main__':exports()
