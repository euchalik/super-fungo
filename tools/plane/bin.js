// plays the airplane with the real controls, stepping the game itself
const { chromium } = require('/opt/node22/lib/node_modules/playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:390,height:700}}); p.setDefaultTimeout(250000); p.on('pageerror',e=>console.log('ERR',String(e).slice(0,400)));
 await p.goto('http://localhost:8798/index.html?v='+Date.now(),{waitUntil:'domcontentloaded'}); await p.waitForTimeout(2500);
 await p.evaluate(()=>{ RSTORY.mode="free"; levelIdx=LEVELS.findIndex(L=>L.name==="Airplane"); startGame(); });
 await p.waitForFunction(()=>state==="play" && !(typeof ENTRY!=="undefined" && ENTRY.on)); await p.waitForTimeout(1500);
 const r=await p.evaluate(()=>{ window.requestAnimationFrame=()=>0; const T=TILE, o=[], P=PLANE_PARAMS; enemies.length=0; let n=0; const D=1/60;
  const at=()=>((player.x+player.w/2)/T).toFixed(1)+'/'+(48-(player.y+player.h)/T).toFixed(1)+(player.grounded?'':player.onVine?'v':'*');
  const st=(f)=>{ if(f) f(); keys.shift=true; syncInput(); updatePlayer(D); try{ portalTick(D); }catch(e){} n++; };
  const clr=()=>{ keys.left=keys.right=keys.up=keys.down=keys.jump=false; }; const put=(x,z)=>{ clr(); if(lasso) releaseLasso(false); player.onVine=false; player.vineLock=0.4; player.invuln=0; PLN.port=0; PLN.push=0; player.x=x*T-player.w/2; player.y=(48-z)*T-player.h; player.vx=player.vy=0; for(let i=0;i<20;i++) st(); };
  const jump=()=>{ if(player.grounded){ player.vy=JUMP_V; player.cuttable=false; player.grounded=false; } };
  /* run right; hop whenever blocked or the ground ends */
  const run=(max,stop,hop)=>{ clr(); keys.right=true; const w=[]; let last=player.x, still=0; for(let i=0;i<max;i++){ const c=Math.floor((player.x+player.w/2)/T), rr=Math.round((player.y+player.h)/T); const ahead=c+1; const G=(c,r)=>'#='.includes((grid[r]||[])[c]||'.'); const gap=player.grounded && !G(ahead,rr) && !G(ahead+1,rr) && !(P.split<c); if(player.grounded && (still>2 || (hop!==false && gap))) jump(); st(); if(Math.abs(player.x-last)<0.4) still++; else still=0; last=player.x; if(i%40===0) w.push(at()); if(stop && stop()) break; if(state!=='play') break; } clr(); return w.join(' '); };
  const climb=(x,max,to)=>{ clr(); let t=0; for(let i=0;i<max;i++){ const dx=(x+0.5)*T-(player.x+player.w/2); keys.left=dx<-3&&!player.onVine; keys.right=dx>3&&!player.onVine; keys.up=Math.abs(dx)<14||player.onVine; st(); if(48-(player.y+player.h)/T>=to-0.05 && player.grounded && !player.onVine) break; t++; } clr(); return at()+' in '+(t/60).toFixed(1)+'s'; };
  const H=()=>' hearts '+hearts;
const z_=()=>48-(player.y+player.h)/T;
  put(38,28); o.push('towel: '+climb(38,600,39)); clr(); for(let i=0;i<60;i++) st(); put(20,39); o.push('in bin '+at()); { clr(); keys.left=true; let mn=99; for(let i=0;i<700;i++){ if(player.grounded && Math.abs(player.vx)<20) jump(); st(); mn=Math.min(mn,(player.x+player.w/2)/T); } o.push('left wall: min x '+mn.toFixed(2)+' at '+at()); fireLasso(-0.8,-0.6); let mx=99,tp=0; for(let i=0;i<300;i++){ if(i===100) releaseLasso(true); if(i%40===0) jump(); st(); mx=Math.min(mx,player.x/T); tp=Math.max(tp,48-player.y/T); } o.push('lasso at the wall: min '+mx.toFixed(2)+' top '+tp.toFixed(2)+' at '+at()); clr(); } put(30,28); o.push('under the floor climb: '+climb(30,120,39));
  put(28,39); { const z0=()=>48-(player.y+player.h)/T; const w=run(400,()=>player.x/T>32.6); o.push('bin left->edge '+w+' -> '+at()); }
  /* across: run off the lip, jump, line up ahead, ride, let go, again */
  { clr(); let thr=0, log=[]; keys.right=true; for(let i=0;i<700;i++){ const x=(player.x+player.w/2)/T; if(player.grounded && x>32.9 && x<35) jump(); if(!player.grounded && !lasso && (player.vy>40)&& x<54 && player.coyote<=0){ fireLasso(0.72,-0.70); if(lasso){ thr++; log.push('thr '+at()+' '+lasso.state+' a'+(lasso.ax/T||0).toFixed(1)+'/'+(48-lasso.ay/T||0).toFixed(1)); } }
      if(lasso && lasso.state==='attached' && player.x+player.w/2>lasso.ax+1.6*T && player.vy<-20){ releaseLasso(true); log.push('rel '+at()); } st(); if(player.grounded && x>57.5){ log.push('LAND '+at()); break; } if(z_()<27){ log.push('fell '+at()); break; } } clr(); o.push('aisle: '+log.join(' | ')); }
  put(60,39); { const w=run(700,()=>player.x/T>104); o.push('middle bin '+w+' -> '+at()); }
  put(20,28); jump(); for(let i=0;i<14;i++) st(); fireLasso(0.5,-0.86); o.push('under the bin: '+(lasso?lasso.state+' '+(lasso.ax/T||0).toFixed(1)+'/'+(48-lasso.ay/T||0).toFixed(1):'none')); { let lo=99; for(let i=0;i<120;i++){ st(); } o.push('hangs '+at()+' '+(lasso?lasso.state:'-')); }
  return o.join('\n'); }).catch(e=>String(e).slice(0,600)); console.log(r); await b.close(); })();
