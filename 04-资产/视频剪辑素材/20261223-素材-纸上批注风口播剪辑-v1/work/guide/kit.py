from info import *
from PIL import Image,ImageDraw
from scipy import signal as sig
from scipy.io import wavfile
def save(i,name,a):a.save(K/(f'{i:02d}_'+name+'.png'),optimize=True)
for j,(name,obj) in enumerate([('暖白格纸',m.bg()),('深墨格纸',m.bg('black')),('真人底部暗渐变',m.fade()),('朱红齿轮',m.gear(540,m.RED)),('深墨齿轮',m.gear(540,m.INK)),('金齿轮',m.gear(420,m.GOLD,10)),('回收桶',m.binart(560)),('红勾',m.tick(200)),('红叉',m.cross(200)),('划线',m.strike(864)),('划线金',m.strike(750,m.GOLD)),('搜索框',m.searchbar()),('功能清单空行',m.row(' ',1) if False else None),('进度亮格',m.rrect_cached(True)),('进度暗格',m.rrect_cached(False)),('数字牌底',m.rrect(115,112,6,m.RED)),('浅色卡片',m.rrect(874,351,18,m.PAPER)),('深色卡片',m.rrect(874,351,18,'#34434B')),('墨色划线',m.strike(770,m.INK)),('双色条底',None)],1):
 if j==13:
  obj=m.blank(808,138);d=ImageDraw.Draw(obj);d.line((3,132,804,132),'#A6A490',2);d.rounded_rectangle((706,27,777,97),7,outline=m.INK,width=6)
 if j==20:
  obj=m.rrect(740,124,10,m.INK);m.put(obj,m.rrect(320,106,6,m.GOLD),571,62)
 save(j,name,obj)
sr=48000;rng=np.random.default_rng(1222)
exec(score[score.index('def T('):score.index('def key(')],globals())
exec(score[score.index('def click('):score.index('click(.069')],globals())
for i,(name,dur,make) in enumerate([('按键',.15,lambda:click(.005)),('弹出',.26,lambda:pop(.005)),('确认双音',1.34,lambda:(bell(.005,74,.38,-.17),bell(.135,78,.32,.17))),('掠过',.45,lambda:wind(.254)),('低频落点',.71,lambda:hit(.005)),('划纸',.30,lambda:paper(.005)),('金属落点',.61,lambda:metal(.005)),('棘轮',.78,lambda:ratchet(.005))],21):
 fx=np.zeros((round(dur*sr),2));make()
 y=fx/np.max(np.abs(fx))*10**(-6/20)
 wavfile.write(str(K/(f'{i}_'+name+'.wav')),sr,(y*32767).astype(np.int16))
(K/'使用说明.md').write_text("""# 不要重复造轮子 · 可重用部件

这些部件按本片绘图和声音函数重新输出。图形没有绑定原片文字或人像。与剪辑复现手册搭配，切勿把本片事实或时间码直接套在新片上。

## 图层

采用 1080 × 1920、30 fps。坐标从左上计算，默认锚点居中。带阴影的 PNG 含阴影留边。

- 01、02 为两种全屏格纸。03 只用于真人画面，以左上角对齐 (0,1308)。文字层居中在 (528,1464)，描边宽 5，宽度上限 866。
- 04、05 导入后用直径 282 排列在 (277,863)、(540,863)、(803,863) 做停转示意。06 可在比较页缩到 204。07 放在 (540,1141)，宽度改为 375。
- 13 行组每行高 138，左编号、中间内容、右空框。8 号勾缩到 104 或 9 号叉缩到 92。10、11、19 用从左向右的矩形蒙版揭示。
- 12 搜索框中心 (540,754)，文字从 X=285 开始。14、15 交替使用，十格中心从 X=185 开始，间距 79，Y=1037。
- 16 步骤编号底块，17 和 18 保持 874 × 351，用于上下对比。20 为固定宽度示范底条，需要按内容调整宽度，文字随组旋转 2.2°。

## 单发声音

21–28 为 48 kHz 立体声单发音效。峰值归一到 −6 dBFS 附近。导入先将推子放到 −20 dB，再按人声听感调整。细节含随机噪声。28 为九次短击合成的一组棘轮声。24 掠过需提前约 0.24 秒进入。整条音效已在“发布/独立素材”内，勿与同位置的单发叠加。

## 建议试做顺序

先做 5 秒的清单打勾，确定文字大小和遮挡。再做 5 秒反例打叉，沿用行组的位置，替换动作。最后做一次先转、卡住、再启动的齿轮段。分别静音观看和只听声音。其他题材可以保留排版，把齿轮改成与新动作有关的物件。
""",encoding='utf8')
print('component totals',len(list(K.glob('*.png'))),len(list(K.glob('*.wav'))))

