// Usage: node work/cover43.cjs [output.jpg] [font.ttf]. Requires Playwright, Chrome and a Chinese Black weight.
const fs=require("fs"), path=require("path"), {pathToFileURL}=require('url'), {chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--force-color-profile=srgb']});
 try{
 const out=path.resolve(process.argv[2]||'发布/封面_4x3.jpg');
 if(fs.existsSync(out))throw Error("Output exists. Pick a new filename.");
 const page=await browser.newPage({viewport:{width:1600,height:1200},deviceScaleFactor:1});
 const failed=[];page.on('requestfailed',r=>failed.push(r.url()));
 await page.goto(pathToFileURL(path.resolve(__dirname,'封面_4x3.html')).toString(),{waitUntil:'load'});
 const fontFile=process.argv[3]||'C:/Windows/Fonts/NotoSansSC-VF.ttf';
 if(fs.existsSync(fontFile)){
 const font=fs.readFileSync(fontFile).toString('base64');
 await page.addStyleTag({content:'@font-face{font-family:PaperHeadline;src:url(data:font/ttf;base64,'+font+') format("truetype");font-weight:100 900}.type{font-family:PaperHeadline,sans-serif}'});
 await page.evaluate(()=>document.fonts.load('900 170px PaperHeadline','我全删了'));
 }
 await page.evaluate(()=>document.fonts.ready);
 if(failed.length)throw Error("Missing assets: "+failed.join(','));

 await page.screenshot({path:out,type:'jpeg',quality:96});
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
