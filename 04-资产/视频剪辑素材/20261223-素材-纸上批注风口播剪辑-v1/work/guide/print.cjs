const { chromium }=require("playwright"), path=require('path'), {pathToFileURL}=require('url'),fs=require('fs');
(async()=>{
const b=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking']});
try {
 const p=await b.newPage({viewport:{width:1280,height:1200}});
 p.on('pageerror',console.error);
 await p.goto(pathToFileURL(path.resolve("剪辑复现/不要重复造轮子_剪辑复现手册.html")).toString());
 await p.evaluate(()=>document.fonts.ready);
 await p.emulateMedia({media:'print'});
 const gaps=await p.evaluate(()=>[...document.querySelectorAll('.page')].map(e=>[e.id,Math.round(e.querySelector('footer').getBoundingClientRect().top-e.querySelector('.inner').getBoundingClientRect().bottom),e.scrollWidth-e.clientWidth]));
 console.log('gaps',gaps.map(([id,y,w])=>id+'='+y+(w>1?'w+'+w:'')).join(' '));
 const info=await p.evaluate(()=>[document.images.length,[...document.images].filter(i=>!i.naturalWidth).length,document.querySelectorAll('[data-at]').length,document.body.innerText.length]);
 console.log('total images / broken / cues / chars', info);
 await p.pdf({path:'剪辑复现/不要重复造轮子_剪辑复现手册.pdf',preferCSSPageSize:true,printBackground:true,tagged:true,outline:true});
 await p.emulateMedia({media:'screen'});
 for(const k of ['v','m','x','s21','s22','s23','s24','s25','s26','s27','s28','s29','s30','s31']){
  const sel=k=='v'?'#p11 button.pic':'button[data-type='+k+']';
  await p.locator(sel).first().evaluate(e=>e.click());
  await p.waitForFunction(()=>{let e=document.querySelector('dialog :is(audio,video):not([hidden])');return e.readyState>=2||e.error},{},{timeout:6000});
  const status=await p.evaluate(()=>{let e=document.querySelector('dialog :is(audio,video):not([hidden])');return [e.readyState,e.currentTime,e.duration,e.paused,e.error?.message||'ok']});
  console.log('listen',k,status);
  await p.locator('#close').click();await p.waitForTimeout(120);
 }
 await p.setViewportSize({width:390,height:850});
 await p.evaluate(()=>document.fonts.ready);
 console.log('phone',await p.evaluate(()=>[document.body.scrollWidth,[...document.querySelectorAll('.page')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.id)]));
} finally { await b.close() }
})().catch(err=>{console.error(err);process.exitCode=1})
