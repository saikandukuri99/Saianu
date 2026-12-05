const {chromium}=require('playwright');const fs=require('fs');const http=require('http');const path=require('path');
const root=__dirname;
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return;}r.writeHead(200,{'Content-Type':f.endsWith('.png')?'image/png':'text/html'});r.end(d);});});
(async()=>{
  await new Promise(r=>srv.listen(0,r));const port=srv.address().port;
  const mode=process.argv[2];const browser=await chromium.launch();
  const mk=async()=>{const p=await browser.newPage({viewport:{width:1920,height:1080}});await p.goto(`http://127.0.0.1:${port}/render.html`);await p.evaluate(()=>window.ready);return p;};
  if(mode==='stills'){const p=await mk();const ts=process.argv[3].split(',').map(Number);fs.mkdirSync('stills',{recursive:true});
    for(const t of ts){await p.evaluate(t=>window.renderFrame(t),t);await p.locator('#c').screenshot({path:`stills/t${t.toFixed(1)}.png`,omitBackground:true});}}
  else {const FPS=30,N=Math.round(parseFloat(process.argv[3])*FPS),J=parseInt(process.argv[4]||'4');fs.mkdirSync('frames',{recursive:true});
    const pages=await Promise.all(Array.from({length:J},mk));let next=0,done=0;const t0=Date.now();
    await Promise.all(pages.map(async p=>{while(true){const i=next++;if(i>=N)break;
      const url=await p.evaluate(t=>{window.renderFrame(t);return document.getElementById('c').toDataURL('image/png');},i/FPS);
      fs.writeFileSync(`frames/f${String(i).padStart(5,'0')}.png`,Buffer.from(url.split(',')[1],'base64'));
      if(++done%300===0)console.log(done,'/',N,((Date.now()-t0)/1000).toFixed(0)+'s');}}));}
  await browser.close();srv.close();
})();
