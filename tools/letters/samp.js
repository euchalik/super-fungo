const { chromium } = require('/opt/node22/lib/node_modules/playwright'); const fs=require('fs');
(async()=>{ const b=await chromium.launch(); const p=await b.newPage(); const s=fs.readFileSync('/mnt/user-data/uploads/0f882534-Letters.svg','utf8').replace(/<\?xml.*?\?>/,''); await p.setContent(s);
const r=await p.evaluate(()=>[...document.querySelectorAll('path')].map(e=>{ const b=e.getBBox(); const L=e.getTotalLength(), N=Math.round(L/6), pts=[]; for(let i=0;i<N;i++){ const q=e.getPointAtLength(L*i/N); pts.push([q.x,q.y]); }
  const subs=[[]]; pts.forEach((q,i)=>{ if(i&&Math.hypot(q[0]-pts[i-1][0],q[1]-pts[i-1][1])>14) subs.push([]); subs[subs.length-1].push(q); }); return {d:e.getAttribute('d'),bb:[b.x,b.y,b.width,b.height],subs:subs.filter(s=>s.length>5)}; }).sort((a,b)=>a.bb[0]-b.bb[0]));
fs.writeFileSync('letters.json',JSON.stringify(r)); console.log(r.map(q=>q.bb.map(Math.round)+' subs '+q.subs.map(s=>s.length)).join('\n')); await b.close(); })();
