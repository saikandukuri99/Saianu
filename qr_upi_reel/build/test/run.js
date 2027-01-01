const {chromium}=require('/opt/node-tools/node_modules/playwright');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8765/test/index.html');await p.waitForFunction('window.ready');
console.log(await p.evaluate(()=>{const g=document.createElement('canvas').getContext('webgl2');return g.getParameter(g.RENDERER)}));
let t0=Date.now();for(let i=0;i<5;i++)await p.evaluate(t=>window.renderFrame(t),i/30);console.log('ms/frame',(Date.now()-t0)/5);await b.close()})();
