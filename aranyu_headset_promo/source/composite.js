// node composite.js FRAMES_DIR OUT_DIR start end [step] [reel]
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const [,,dir,out,a,b,step=1,reel='']=process.argv;fs.mkdirSync(out,{recursive:true});
const br=await chromium.launch({args:['--allow-file-access-from-files']});const p=await br.newPage({viewport:reel?{width:1080,height:1920}:{width:1920,height:1080}});p.on('pageerror',e=>{console.error(e);process.exit(1)});
await p.goto('file://'+path.resolve(__dirname,'promo.html')+(reel?'?reel':''));
await p.evaluate(()=>Promise.all(['400 90px Marcellus','300 90px Manrope','500 90px Manrope','600 90px Manrope'].map(f=>document.fonts.load(f)).concat(document.fonts.load('300 90px ManropeX','₹'))));
for(let f=+a;f<+b;f+=+step){const o=`${out}/${String(f).padStart(4,'0')}.jpg`;if(fs.existsSync(o))continue;await p.evaluate(([f,d])=>seek(f,d),[f,'file://'+path.resolve(dir)+'/']);await p.screenshot({path:o,type:'jpeg',quality:97})}
await br.close()})();
