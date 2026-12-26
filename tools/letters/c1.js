const { chromium } = require('/opt/node22/lib/node_modules/playwright'); const fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage({viewport:{width:390,height:844}}); p.on('pageerror',e=>console.log('PAGEERR',String(e).slice(0,300))); p.on('console',m=>{ if(/THREE|error/i.test(m.text())) console.log('C',m.text().slice(0,600)); });
 await p.goto('http://localhost:8798/index.html?v='+Date.now(),{waitUntil:'domcontentloaded'}); await p.waitForTimeout(4000);
 const r=await p.evaluate(async()=>{ await window.__ltrLoad(); const T=THREE, mk=(w,h)=>{ const R=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true}); R.setSize(w,h); R.setClearColor(0x000000,0); return R; };
   const cs=[0,1,2,3,4].map(i=>window.__ltrCoin(i,1));
   const R=mk(1600,960), S=new T.Scene(), cam=new T.PerspectiveCamera(24,1600/960,0.1,100); cam.position.set(0,0,16.5); const gs=[];
   for(let j=0;j<3;j++) for(let i=0;i<5;i++){ const g=new T.Group(); g.add(window.__ltrCoin(i,1)); g.position.set((i-2)*2.2,(1-j)*2.2,0); g.rotation.set(0.05,[-0.5,0.05,0.5][j]+(i%2)*.1,0); S.add(g); }
   window.__ltrT.value=3.3; R.setClearColor(0x1b2c4a,1); R.render(S,cam); const sheet=R.domElement.toDataURL('image/png');
   const R2=mk(1280,256), S2=new T.Scene(), c2=new T.PerspectiveCamera(2.444,5,1,200); c2.position.z=60; for(let i=0;i<5;i++){ const g=new T.Group(); g.add(window.__ltrCoin(i,1)); g.position.x=(i-2)*2.56; g.rotation.y=-0.2; S2.add(g); } window.__ltrT.value=5.1; R2.render(S2,c2);
   const cv=document.createElement('canvas'); cv.width=640; cv.height=128; const q=cv.getContext('2d'); for(let i=0;i<5;i++){ const h=LETTER_GLOW[i], c='rgba('+[h>>16,(h>>8)&255,h&255], x=i*128+64, gr=q.createRadialGradient(x,64,30,x,64,64); gr.addColorStop(0,c+',.55)'); gr.addColorStop(1,c+',0)'); q.fillStyle=gr; q.fillRect(i*128,0,128,128); }
   q.drawImage(R2.domElement,0,0,640,128); return [sheet,cv.toDataURL('image/png')]; });
 fs.writeFileSync('sheet.png',Buffer.from(r[0].split(',')[1],'base64')); fs.writeFileSync('/home/claude/super-fungo/models/ltr_coins.png',Buffer.from(r[1].split(',')[1],'base64')); await b.close(); })();
