// ===== Approved EAI Healthcare segment (replicates 1st-video visuals), real time =====
const HC0=63.40, HCD=16.22, HC1=HC0+24.22; // healthcare window [63.40, 87.62)
let HEADA=1;
const HBLUE='#3FA9E6', HRED2='#F0505A';
function gloss(x,y,r,dim=0,a=1){
  ctx.save();ctx.globalAlpha*=a;
  ctx.shadowColor=dim?'rgba(0,0,0,0.5)':'rgba(227,32,42,0.45)';ctx.shadowBlur=r*0.45;
  const g=ctx.createRadialGradient(x-r*.35,y-r*.45,r*.1,x,y,r);
  if(dim){g.addColorStop(0,'#8A7F86');g.addColorStop(.7,'#5A4F57');g.addColorStop(1,'#3A3138');}
  else{g.addColorStop(0,'#FFFFFF');g.addColorStop(.62,'#F1EEF1');g.addColorStop(1,'#C9C3C9');}
  ctx.beginPath();ctx.arc(x,y,r,0,7);ctx.fillStyle=g;ctx.fill();ctx.shadowColor='transparent';
  ctx.lineWidth=Math.max(3,r*.055);ctx.strokeStyle=dim?'rgba(170,60,70,0.7)':'#D3283A';ctx.beginPath();ctx.arc(x,y,r-ctx.lineWidth/2,0,7);ctx.stroke();
  ctx.restore();
}
function hicon(name,x,y,s,col){
  ctx.save();ctx.translate(x,y);ctx.scale(s/40,s/40);ctx.strokeStyle=col;ctx.fillStyle=col;ctx.lineWidth=3.2;ctx.lineCap='round';ctx.lineJoin='round';ctx.beginPath();
  if(name==='db'){for(let i=0;i<4;i++){ctx.beginPath();ctx.ellipse(0,-13+i*9,15,5,0,0,7);ctx.stroke();}ctx.beginPath();ctx.moveTo(-15,-13);ctx.lineTo(-15,14);ctx.moveTo(15,-13);ctx.lineTo(15,14);ctx.stroke();}
  else if(name==='spark'){ctx.moveTo(0,-20);ctx.quadraticCurveTo(2,-2,20,0);ctx.quadraticCurveTo(2,2,0,20);ctx.quadraticCurveTo(-2,2,-20,0);ctx.quadraticCurveTo(-2,-2,0,-20);ctx.fill();ctx.beginPath();ctx.arc(17,-17,3.5,0,7);ctx.fill();}
  else if(name==='image'){rr(-17,-14,34,28,4);ctx.stroke();ctx.beginPath();ctx.moveTo(-14,11);ctx.lineTo(-4,0);ctx.lineTo(3,7);ctx.lineTo(8,2);ctx.lineTo(15,11);ctx.stroke();ctx.beginPath();ctx.arc(7,-6,3.5,0,7);ctx.fill();}
  else if(name==='dollar'){ctx.font='900 40px Inter';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText('$',0,2);}
  else icon(name,0,0,40,col);
  ctx.restore();
}
function spotLabel(l1,l2,x,y,c2,a,al='center',sz=34){txt(l1,x,y,{size:sz,weight:800,ls:1.5,align:al,alpha:a});txt(l2,x,y+sz*1.32,{size:sz,weight:800,ls:1.5,color:c2,align:al,alpha:a});}
function SH(t){
  if(t<HC0-0.1||t>HC1+0.1)return;
  const w=x=>HC0+x; // word time -> absolute
  // ---- Beat A: title + 3-step flow ----
  const A=env(t,w(0.05),w(8.6),.5,.5);
  if(A>0){ctx.save();ctx.globalAlpha*=A;
    const k=E(t,w(0.1),.8);txt('SOLIX EAI HEALTHCARE',960,255+(1-k)*26,{size:96,weight:800,align:'center',alpha:k,blur:26});
    const k2=E(t,w(0.9),.7);txt('Accelerated Care by empowering clinicians for intelligent outcomes.',960,352,{size:30,weight:400,color:'rgba(200,200,235,0.85)',align:'center',alpha:k2});
    const k3=E(t,w(1.4),.7);if(k3>0){const a1='Care Creates Data',a2='Data Accelerates Cure';const w1=tw(a1,32,600),w2=tw(a2,32,600),g=40,tot=w1+w2+2*g+4;let x=960-tot/2;
      txt(a1,x,402,{size:32,weight:600,alpha:k3});ctx.save();ctx.globalAlpha*=k3;ctx.fillStyle=RED;ctx.fillRect(x+w1+g,372,4,40);ctx.restore();txt(a2,x+w1+2*g+4,402,{size:32,weight:600,color:HRED2,alpha:k3});}
    const N=[[w(2.45),'db','TRUSTED DATA','FOUNDATION',HBLUE,420],[w(4.1),'spark','COLLABORATIVE','INTELLIGENCE',HBLUE,960],[w(6.45),'pulse','ACTIONABLE','OUTCOMES',HRED2,1500]];
    // connectors
    for(let i=0;i<2;i++){const p=eio(clamp((t-(N[i+1][0]-.55))/.55));if(p<=0)continue;const x0=N[i][5]+98,x1=N[i+1][5]-92,xe=lerp(x0,x1,p);
      ctx.save();ctx.strokeStyle='#5C8FE0';ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(x0,600);ctx.lineTo(xe,600);ctx.stroke();
      for(let d=0;d<4;d++){const dx=x0+(x1-x0)*d/4;if(dx>xe)break;ctx.beginPath();ctx.arc(dx,600,6,0,7);ctx.fillStyle='#fff';ctx.fill();}
      if(p>.98){ctx.beginPath();ctx.moveTo(x1+6,600);ctx.lineTo(x1-8,591);ctx.lineTo(x1-8,609);ctx.closePath();ctx.fillStyle=RED;ctx.fill();}ctx.restore();}
    N.forEach(([t0,ic,l1,l2,c2,x])=>{const p=clamp((t-t0)/.6);if(p<=0)return;const s=.5+.5*eback(p);
      ctx.save();ctx.globalAlpha*=clamp(p*1.5);ctx.translate(x,600);ctx.scale(s,s);ctx.translate(-x,-600);gloss(x,600,84);hicon(ic,x,600,58,'#D3202B');ctx.restore();
      const lk=E(t,t0+.15,.6);spotLabel(l1,l2,x,752+(1-lk)*16,c2,lk);});
    ctx.restore();}
  // ---- Beat B: particle sphere transition ----
  const B=env(t,w(8.0),w(9.3),.35,.45);
  if(B>0){ctx.save();ctx.globalAlpha*=B;const pr=clamp((t-w(8.0))/1.3);const R=lerp(70,190,eo(pr));const r0=rnd(7);
    for(let i=0;i<260;i++){const u=r0()*2-1,th=r0()*6.283+t*0.9;const sq=Math.sqrt(1-u*u);const x=960+R*sq*Math.cos(th),y=540+R*u,z=sq*Math.sin(th);
      ctx.beginPath();ctx.arc(x,y,1.6+z*0.8,0,7);ctx.fillStyle=`rgba(${r0()<.12?'255,90,100':'140,190,255'},${.35+.45*(z+1)/2})`;ctx.fill();}
    ctx.setLineDash([3,7]);ctx.strokeStyle='rgba(120,200,255,0.5)';ctx.lineWidth=2;ctx.beginPath();ctx.arc(960,540,R*1.02,0,7);ctx.stroke();
    ctx.beginPath();ctx.arc(960,540,4,0,7);ctx.fillStyle=RED;ctx.shadowColor=RED;ctx.shadowBlur=14;ctx.fill();ctx.restore();}
  // ---- Beat C: EAI Healthcare hub ----
  const C=env(t,w(8.75),w(17.6),.5,.5);
  if(C>0){ctx.save();ctx.globalAlpha*=C;const cx=960,cy=540,ring=240;
    const ck=clamp((t-w(8.75))/.8);
    // dotted ring
    ctx.save();ctx.globalAlpha*=ck;ctx.translate(cx,cy);ctx.rotate(t*.12);for(let i=0;i<56;i++){const an=i/56*6.283;ctx.beginPath();ctx.arc(ring*Math.cos(an),ring*Math.sin(an),2.6,0,7);ctx.fillStyle=i%2?'rgba(110,160,255,0.75)':'rgba(255,255,255,0.75)';ctx.fill();}ctx.restore();
    const nodes=[[w(9.08),-1,310,'chart',['AI PATIENT','360 ANALYTICS'],['A longitudinal intelligence layer for','every patient'],true],
                 [null,-1,540,'shield',['FEDERATED','GOVERNANCE'],['Trust, control and accountability'],false],
                 [null,-1,770,'wh',['AI WAREHOUSE'],['The unified enterprise data foundation'],false],
                 [w(11.12),1,310,'chat',['AI CLINICAL','INTELLIGENCE'],['From data to contextual, explainable','intelligence'],true],
                 [w(12.88),1,540,'image',['INTELLIGENT','IMAGING & RADIOLOGY'],['Imaging intelligence in the enterprise','context'],true],
                 [w(15.32),1,770,'pulse',['PURPOSE-BUILT','HEALTHCARE MODELS'],['Specialty-specific multi-agentic','intelligence'],true]];
    nodes.forEach(([tl,side,ny,ic,tt,ds,lightable],i)=>{
      const appear=E(t,w(9.0)+i*.08,.6);if(appear<=0)return;
      const lit=lightable&&tl!=null?clamp((t-tl)/.5):0;const nx=cx+side*470;
      const an=Math.atan2(ny-cy,(nx-cx)),sx=cx+(ring+8)*Math.cos(an),sy=cy+(ring+8)*Math.sin(an);
      const ex=nx-side*(lit>0?76:64);
      ctx.save();ctx.globalAlpha*=appear;
      // connector
      ctx.strokeStyle=lit>0?`rgba(227,32,42,${.45+.55*lit})`:'rgba(110,130,200,0.55)';ctx.lineWidth=lit>0?3.5:2;ctx.beginPath();ctx.moveTo(sx,sy);ctx.lineTo(ex,ny);ctx.stroke();
      ctx.beginPath();ctx.arc(sx,sy,8,0,7);ctx.fillStyle=lit>0?RED:'#2FA4FF';ctx.fill();ctx.beginPath();ctx.arc(sx,sy,3.5,0,7);ctx.fillStyle='#fff';ctx.fill();
      if(lit>0){const u=.55;ctx.beginPath();ctx.arc(lerp(sx,ex,u),lerp(sy,ny,u),5,0,7);ctx.fillStyle='#fff';ctx.fill();}
      // node
      const r=lerp(62,74,lit)*(lit>0?(1+.12*Math.max(0,1-(t-tl)/.5)*Math.sin(clamp((t-tl)/.5)*3.14)):1);
      gloss(nx,ny,r,1,1-lit);if(lit>0)gloss(nx,ny,r,0,lit);
      hicon(ic,nx,ny,r*.78,lit>0?'#D3202B':'rgba(200,50,60,0.75)');
      if(lit>0){const pr=clamp((t-tl)/1.2);if(pr<1){ctx.beginPath();ctx.arc(nx,ny,r+10+pr*30,0,7);ctx.strokeStyle=`rgba(227,32,42,${.8*(1-pr)})`;ctx.lineWidth=3;ctx.stroke();}}
      // labels
      const tx=nx-side*(r+28),al=side<0?'right':'left';
      const tc=lit>0?WHITE:'rgba(70,110,160,0.95)',dc=lit>0?'rgba(220,225,240,0.85)':'rgba(120,120,140,0.6)';
      let yy=ny-(tt.length===2?36:12);
      tt.forEach((s,j)=>txt(s,tx,yy+j*36,{size:30,weight:800,align:al,color:tc}));yy+=(tt.length-1)*36+32;
      ds.forEach((s,j)=>txt(s,tx,yy+j*25,{size:20,weight:400,align:al,color:dc}));
      ctx.restore();});
    // centre sphere
    const s=.55+.45*eback(ck);ctx.save();ctx.translate(cx,cy);ctx.scale(s,s);boltCircle(0,0,180,ck);
    const g=ctx.createRadialGradient(-60,-80,10,-20,-30,200);g.addColorStop(0,'rgba(255,255,255,0.22)');g.addColorStop(1,'rgba(255,255,255,0)');ctx.globalAlpha*=ck;ctx.fillStyle=g;ctx.beginPath();ctx.arc(0,0,176,0,7);ctx.fill();ctx.restore();
    rich([['EAI ',RED],['HEALTHCARE',WHITE]],cx,838,{size:42,weight:800,align:'center',alpha:E(t,w(9.2),.7)});
    ctx.restore();}
  // ---- Beat D: healthcare capabilities ----
  const D=env(t,w(17.25),HC1-0.05,.5,.45);
  if(D>0){ctx.save();ctx.globalAlpha*=D;
    const hk=E(t,w(17.25),.7);txt('HEALTHCARE CAPABILITIES',200,245+(1-hk)*18,{size:52,weight:800,alpha:hk});
    const cols=[[w(17.44),300,'doc','AI-POWERED','DOCUMENTATION'],[w(19.36),740,'chat','AI CLINICAL','ASSISTANT'],[w(21.2),1180,'pulse','PREVENTIVE','CARE'],[w(22.24),1610,'dollar','REVENUE CYCLE','INTELLIGENCE']];
    cols.forEach(([t0,x,ic,l1,l2],i)=>{const p=clamp((t-t0)/.6);if(p<=0)return;const s=.5+.5*eback(p);
      ctx.save();ctx.globalAlpha*=clamp(p*1.5);ctx.translate(x,420);ctx.scale(s,s);ctx.translate(-x,-420);gloss(x,420,74);hicon(ic,x,420,52,'#D3202B');ctx.restore();
      const lk=E(t,t0+.15,.6);spotLabel(l1,l2,x,550+(1-lk)*14,HBLUE,lk,'center',30);
      const q=clamp((t-t0-.35)/1.0);if(q<=0)return;ctx.save();ctx.globalAlpha*=clamp(q*2);
      if(i===0){ctx.strokeStyle='#fff';ctx.lineWidth=2.5;rr(x-60,642,120,94,5);ctx.stroke();ctx.strokeStyle=HBLUE;ctx.lineWidth=3;for(let j=0;j<4;j++){const L=[80,80,64,80][j]*clamp(q*4-j);if(L<=0)continue;ctx.beginPath();ctx.moveTo(x-40,660+j*15);ctx.lineTo(x-40+L,660+j*15);ctx.stroke();}
        ctx.fillStyle='#fff';ctx.save();ctx.translate(x+62,642);ctx.rotate(t*1.5);ctx.beginPath();for(let k2=0;k2<4;k2++){ctx.rotate(Math.PI/2);ctx.moveTo(0,0);ctx.quadraticCurveTo(1.5,-1.5,0,-9);ctx.quadraticCurveTo(-1.5,-1.5,0,0);}ctx.fill();ctx.restore();}
      if(i===1){ctx.strokeStyle='#fff';ctx.lineWidth=2.5;rr(x-90,651,180,55,12);ctx.stroke();ctx.beginPath();ctx.moveTo(x-60,706);ctx.lineTo(x-72,724);ctx.lineTo(x-42,706);ctx.fillStyle='#fff';ctx.fill();
        for(let d=0;d<3;d++){const b=Math.sin(t*6-d*.8)*4;ctx.beginPath();ctx.arc(x-30+d*30,677+b*(d%2?1:-0.4),7,0,7);ctx.fillStyle=HBLUE;ctx.fill();}}
      if(i===2){ctx.strokeStyle='#F05A64';ctx.lineWidth=3;ctx.beginPath();const xs=x-110,xe=x+110,xc=lerp(xs,xe,q);const pk=[x-35,x+75];ctx.moveTo(xs,686);
        for(let X=xs;X<=xc;X+=1.5){let Y=686;for(const P of pk){const d=X-P;if(d>=0&&d<4)Y=686-36*(d/4);else if(d>=4&&d<8)Y=650+72*((d-4)/4);else if(d>=8&&d<11)Y=722-36*((d-8)/3);}ctx.lineTo(X,Y);}ctx.stroke();}
      if(i===3){ctx.strokeStyle='#fff';ctx.lineWidth=3;ctx.beginPath();ctx.arc(x-70,690,38,Math.PI*.55,Math.PI*.55+Math.PI*1.6*q);ctx.stroke();const ea=Math.PI*.55+Math.PI*1.6*q;ctx.beginPath();ctx.arc(x-70+38*Math.cos(ea),690+38*Math.sin(ea),7,0,7);ctx.fillStyle=RED;ctx.fill();
        [22,32,46,40].forEach((hh,j)=>{const H=hh*clamp(q*1.6-j*.15);ctx.fillStyle=j===3?RED:HBLUE;ctx.fillRect(x-5+j*30,726-H,22,H);});}
      ctx.restore();});
    ctx.restore();}
}
window.renderFrame=(t)=>{
  ctx.clearRect(0,0,W,H);
  const tm = t<HC0 ? t : (t<HC1 ? HC0+(t-HC0)*(71.4-HC0)/(HC1-HC0) : t-HCD);
  HEADA = t<HC0 ? 1 : (t<HC1 ? clamp(1-(t-HC0)/.5)+clamp((t-(HC1-.45))/.45) : 1);
  if(t<HC0){S0(t);S1(t);S2(t);S3(t);S4(t);}
  else if(t<HC1){S4(Math.min(tm,63.9)+(t>HC1-.5?0:0)); }
  else {S4(tm);S5(tm);S6(tm);S7(tm);}
  SH(t);
  chrome(tm);
  S8(tm);
  return true;};
