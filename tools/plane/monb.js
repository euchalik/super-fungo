// Monica: walk in, the entrance, jump on each foot three times, the shoes, the orbs; then the window
const { chromium } = require('/opt/node22/lib/node_modules/playwright');
(async()=>{ const SHOT=process.argv[2]==='shot'; const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:1}); p.setDefaultTimeout(280000); p.on('pageerror',e=>console.log('ERR',String(e.stack||e).slice(0,500)));
 await p.goto('http://localhost:8798/index.html?v='+Date.now(),{waitUntil:'domcontentloaded'}); await p.waitForTimeout(2500);
 await p.evaluate(()=>{ RSTORY.mode="free"; levelIdx=LEVELS.findIndex(L=>L.name==="Airplane"); startGame(); });
 await p.waitForFunction(()=>state==="play" && !(typeof ENTRY!=="undefined" && ENTRY.on)); await p.waitForTimeout(1500);
 await p.evaluate(()=>{ window.__raf=window.requestAnimationFrame; window.requestAnimationFrame=()=>0; const T=TILE; window.D=1/60; enemies.length=0;
  window.at=()=>((player.x+player.w/2)/T).toFixed(1)+'/'+(48-(player.y+player.h)/T).toFixed(1);
  window.st=()=>{ keys.shift=true; syncInput(); updatePlayer(D); try{ portalTick(D); camUpdate(D,false); }catch(e){ window.__E=String(e.stack||e).slice(0,400); } };
  window.clr=()=>{ keys.left=keys.right=keys.up=keys.down=keys.jump=false; };
  window.put=(x,z)=>{ clr(); player.onVine=false; player.x=x*T-player.w/2; player.y=(48-z)*T-player.h; player.vx=player.vy=0; for(let i=0;i<10;i++) st(); };
  window.bot=()=>{ clr(); const M=PLN.mon, x=(player.x+player.w/2)/T; if(M.st!=='fight') return; const g=M.f[M.a], d=g.x-x; const jump=()=>{ if(player.grounded){ player.vy=JUMP_V; player.cuttable=false; player.grounded=false; } };
    if(M.kind==='stomp'){ if(M.ph==='hang'||M.ph==='lift'){ if(M.pt>0.35) window.sdir=window.sdir||(x<153?1:-1); keys[(window.sdir||1)>0?'right':'left']=true; if(x>160.5) window.sdir=-1; if(x<148.4) window.sdir=1; } else if(M.ph==='down'){ window.sdir=0; if(player.grounded){ if(Math.abs(d)>3.6) keys[d>0?'right':'left']=true; else if(Math.abs(d)<1.9) keys[d>0?'left':'right']=true; else { jump(); } } else keys[d>0?'right':'left']=Math.abs(d)>0.3; } }
    else { if(M.ph==='slam' && Math.abs(d)<4.2 && player.grounded) jump(); if(M.ph==='down'){ if(player.grounded){ if(Math.abs(d)>3.6) keys[d>0?'right':'left']=true; else if(Math.abs(d)<1.9) keys[d>0?'left':'right']=true; else jump(); } else keys[d>0?'right':'left']=Math.abs(d)>0.3; } } }; });
 const grab=async(n)=>{ if(!SHOT) return; await p.evaluate(()=>{ PLN.t+=0; render3?0:0; }).catch(()=>{}); await p.evaluate(()=>new Promise(r=>{ window.requestAnimationFrame=window.__raf; r(); })); await p.screenshot({path:'/home/claude/work/pl/mon_'+n+'.png'}); };
 console.log(await p.evaluate(()=>{ const o=[], M=()=>PLN.mon; o.push('need '+PORTAL.need+' window '+plnNeed()+' have '+collected);
  put(159,29); { clr(); for(let i=0;i<60;i++){ keys.right=i<30; st(); } o.push('locked window: wing='+PLN.wing+' port='+PLN.port+' lk='+PLN.lk+' at '+at()); }
  put(136,3); clr(); keys.right=true; let n=0; while(M().st==='wait' && n++<600){ if(player.grounded && Math.abs(player.vx)<5 && n>20){ player.vy=JUMP_V; player.grounded=false; } st(); } o.push('starts '+M().st+' at '+at()+' n'+n); let L=M().st, tt=0;
  for(let i=0;i<60*90;i++){ window.bot(); if(M().cut) clr(); const h0=M().f.map(g=>g.hp).join(); st(); if(M().st==='fight' && (M().ph!==window.lp || h0!==M().f.map(g=>g.hp).join()) && i<60*40){ window.lp=M().ph; o.push('   '+tt.toFixed(1)+' '+M().kind+' '+M().a+' '+M().ph+' foot '+M().f[M().a].x.toFixed(1)+' me '+at()+' hp '+M().f.map(g=>g.hp)+' h'+hearts); } tt+=D; if(M().st!==L){ o.push(tt.toFixed(1)+'s '+L+' -> '+M().st+' at '+at()+' hearts '+hearts+' hp '+M().f.map(g=>g.hp)+' orbs '+collected); L=M().st; } if(M().st==='done') break; if(player.dead){ o.push('dead'); break; } if(state!=='play') break; }
  clr(); for(let i=0;i<240;i++) st(); o.push('after: orbs '+collected+' need '+plnNeed()+' ok '+PLN.ok+' at '+at()+' q '+M().q.toFixed(2)); 
  put(157,29); for(let i=0;i<120 && !PLN.wing;i++){ keys.right=true; st(); } o.push('window: wing='+PLN.wing); o.push('E '+window.__E); return o.join('\n'); }));
 await b.close(); })();
