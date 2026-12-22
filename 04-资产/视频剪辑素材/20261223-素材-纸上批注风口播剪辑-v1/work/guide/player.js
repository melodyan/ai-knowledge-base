const $=s=>document.querySelector(s), root=$('#player'), go=$('#go');
go.onchange=()=>document.getElementById('p'+go.value).scrollIntoView();
const observer=new IntersectionObserver(items=>{for(const each of items)if(each.isIntersecting)go.value=each.target.id.substring(1)}, {rootMargin:'-12% 0px -70% 0px'});
document.querySelectorAll('.page').forEach(x=>observer.observe(x));
let active,begin,stop;
const stamp=x=>Math.floor(x/60).toString().padStart(2,'0')+':'+(x%60).toFixed(2).padStart(5,'0');
function playAgain(){active.currentTime=begin;active.play().catch(()=>{$('#err').textContent='请点击播放器的播放按钮。'})}
function playCue(btn){
 const k=btn.dataset.type,t=Number(btn.dataset.at),isVid=k==='v',one=k.startsWith('s');
 $('#err').textContent='';$('video').hidden=!isVid;$('audio').hidden=isVid;
 active=isVid?$('video'):$('audio');
 active.volume=one?.55:(isVid?1:.8);
 begin=Math.max(0,t-(btn.classList.contains('pic')?.85:0));stop=one?10:Math.min(132.266667,t+(k==='v'?6:8));
 $('#cap').textContent=isVid?'成片片段':k==='m'?'独立配乐 · 再跑一遍':k==='x'?'整轨音效':btn.textContent.replace('▶','').trim();
 $('#replay').textContent=isVid?'重看片段':'再听一次';
 $('#tim').textContent=one?(Number(k.slice(1))>=29?'配乐片段 · 100 BPM':'单发音效'):stamp(begin)+' – '+stamp(stop);
 $('#direct').href=srcs[k];
 root.showModal();
 active.ontimeupdate=function(){if(this.currentTime>=stop&&!this.paused)this.pause()};
 active.onerror=function(){$('#err').textContent='未能读取媒体。请用本机浏览器打开，并保留参考片与素材的相对位置。'};
 active.onloadedmetadata=playAgain;
 active.preload='auto';active.src=srcs[k];active.load();
}
document.querySelectorAll('[data-at]').forEach(b=>b.onclick=()=>playCue(b))
$('#close').onclick=()=>root.close();
root.onclose=()=>{if(!root.open&&active){active.pause();active.ontimeupdate=null;active.onloadedmetadata=null;active.onerror=null;active.removeAttribute('src');active.load()}};
$('#copy').onclick=async()=>{const e=$('.brief');try{await navigator.clipboard.writeText(e.innerText);$('#status').textContent='已复制'}catch{let r=document.createRange();r.selectNodeContents(e);const s=window.getSelection();s.removeAllRanges();s.addRange(r);$('#status').textContent='已选中，请复制或按 Ctrl+C'}};
