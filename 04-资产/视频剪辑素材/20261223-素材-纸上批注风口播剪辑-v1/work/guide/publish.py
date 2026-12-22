toc=''.join(f'<a href="#p{i}"><span>{i:02d}</span>{p[1]}</a>' for i,p in enumerate(pages,1) if i>2)
html='';opt=''
for i,(k,t,l,body) in enumerate(pages,1):
 head=f'<header class="running"><strong>{k}</strong><span>不要重复造轮子　/　剪辑复现</span><div class="runnum"><b>{i:02d}</b> / {len(pages)}</div></header>'
 foot=f'<footer><span>剪辑复现手册　·　我把用AI写的工具全删了</span><b>{i:02d}　/　{len(pages):02d}</b></footer>'
 title='' if i==1 else f'<h2>{t}</h2><p class="lead">{l}</p>'
 html+=f'<section id="p{i}" class="page {"hero" if i==1 else ""}"><div class="inner">{head}{title}'+body.replace('@@TOC@@',toc)+'</div>'+foot+'</section>\n'
 opt+=f'<option value="{i}">{i:02d}　{t}</option>'
prefix='''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>不要重复造轮子_剪辑复现手册 · 我把用AI写的工具全删了</title><style>'''+(D/'book.css').read_text(encoding='utf8')+'''</style></head><body><nav><b>口播剪辑复现</b><a href="#p2">目录</a><select id="go" aria-label="章节选择">'''+opt+'''</select><a href="#p26">执行单</a><button onclick="print()">打印</button></nav><main>'''
audio={'v':'../发布/不要重复造轮子_成片.mp4','m':'../发布/独立素材/原创配乐_再跑一遍.wav','x':'../发布/独立素材/原创音效_整轨.wav'}
audio.update({'s'+i.name[:2]:'复用素材/'+i.name for i in sorted(Path('剪辑复现/复用素材').glob('*.wav'))})
post='''</main><dialog id="player"><div class="line"><b id="cap"></b><button id="close">关闭</button></div><hr><video controls playsinline preload="none"></video><audio controls preload="none"></audio><hr><div class="line"><button id="replay">再听一次</button><span id="tim"></span><a id="direct" target="_blank">打开原文件</a></div><div id="err"></div></dialog>
<script>const srcs='''+json.dumps(audio,ensure_ascii=False)+';\n'+(D/'player.js').read_text(encoding='utf8')+'</script></body></html>'
O=Path('剪辑复现')
(O/'不要重复造轮子_剪辑复现手册.html').write_text(prefix+html+post,encoding='utf8')

