const { chromium } = require('/opt/node22/lib/node_modules/playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:393,height:800},deviceScaleFactor:+(process.env.S||1)}); p.setDefaultTimeout(280000); p.on('pageerror',e=>console.log('ERR',String(e.stack||e).slice(0,500))); p.on('console',m=>{ if(m.type()==='error'&&!/404|Failed/.test(m.text())) console.log('C',m.text().slice(0,400)); });
 await p.goto('http://localhost:8798/index.html?v='+Date.now(),{waitUntil:'domcontentloaded'}); await p.waitForTimeout(2500);
 await p.evaluate(()=>{ RSTORY.mode="free"; levelIdx=LEVELS.findIndex(L=>L.name==="Airplane"); startGame(); });
 await p.waitForFunction(()=>state==="play" && !(typeof ENTRY!=="undefined" && ENTRY.on)); await p.waitForTimeout(6000);
 await p.evaluate(()=>{ const T=TILE; window.D=1/60; for(const e of enemies) if(e.x/T>140) e.x=100*T; window.clr=()=>{ keys.left=keys.right=keys.up=keys.down=keys.jump=false; }; window.__u=updatePlayer; updatePlayer=(dt)=>{}; window.st=()=>{ syncInput(); window.__u(D); portalTick(D); camUpdate(D,false); }; window.put=(x,z)=>{ clr(); player.onVine=false; player.vineLock=0.5; player.x=x*T-player.w/2; player.y=(48-z)*T-player.h; player.vx=player.vy=0; for(let i=0;i<10;i++) st(); };
 });
 const steps=JSON.parse(process.argv[2]); let i=0;
 for(const [n,code] of steps){ const r=await p.evaluate(c=>{ const o=eval(c); return PLN.mon.st+' '+PLN.mon.t.toFixed(2)+' '+((player.x/TILE).toFixed(1))+' '+(o||''); },code); await p.waitForTimeout(+(process.env.W||7000)); await p.screenshot({path:'/tmp/mon_'+n+'.png'}); console.log(n,r); }
 await b.close(); })();
