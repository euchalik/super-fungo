// every pose the feet go through, as the game itself works them out -> pl/feetposes.json (for tools/plane/clip.py)
const { chromium } = require('/opt/node22/lib/node_modules/playwright'), fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await (await b.newContext({viewport:{width:120,height:200}})).newPage(); p.setDefaultTimeout(400000); p.on('pageerror',e=>console.log('ERR',String(e).slice(0,300)));
await p.goto('http://localhost:8798/index.html?v='+Date.now(),{waitUntil:'domcontentloaded'}); await p.waitForTimeout(2500);
await p.evaluate(()=>{ RSTORY.mode="free"; levelIdx=LEVELS.findIndex(L=>L.name==="Airplane"); startGame(); });
await p.waitForFunction(()=>state==="play" && window.__ZF && window.__ZF.state==="ready" && window.__plnK && window.__plnK.feet.length && !(typeof ENTRY!=="undefined" && ENTRY.on),null,{timeout:400000});
const r=await p.evaluate(()=>{ const K=window.__plnK, KS=["boot","chukka","canvas","combat","oxford","bare"], out=[]; const tt=window.tickPlane||(window.__TH3&&window.__TH3.tick);
  if(!window.__plTick) return {no:1}; for(const kick of [true,false]){ for(const F of PLN.feet){ F.kick=kick; F.t=0.31; F.wait=9; } const L=kick?3.4:6.8; let n=0; for(let u=0.31;u<L;u+=0.033){ player.x=100*TILE; player.invuln=99; for(const F of PLN.feet) F.wait=9; themedTick(0.033); window.__plTick(0.033,0.033); if(n++%2) continue;
    for(const q of K.feet){ const U=q.ub; out.push({k:KS[q.F.i%6], i:q.F.i, s:q.s, kick, u:+u.toFixed(2), sd:q.m.scale.x, x:q.m.position.x/32, z:q.m.position.z/32, J:U.uJ.value.toArray(), Q:U.uQ.value.toArray(), R:U.uRt.value.toArray(), W:U.uSw.value.toArray(), b:U.uBall.value, h:U.uHem.value, a:U.uAk.value.toArray()}); } } }
  return out; });
if(r.no) console.log('no tick hook'); else { fs.writeFileSync('/home/claude/work/pl/feetposes.json',JSON.stringify(r)); console.log('poses',r.length); } await b.close(); })();
