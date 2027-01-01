# (v1282, Eric: "Blanket statement. Ants should never clip inside objects or, fly in the air when running away. They should follow rules like the other enemies do")
# One set of rules for every critter, on every level: it stands on the surface you see, stops at walls and edges (its whole body, claws too), falls when there is nothing under it, and a knocked-out one obeys the same
R('function bdKoTick(e, dt){ const K=e.ko; K.t+=dt;\n','''/* (v1282) CRITTER RULES. critPad: how far its body reaches past its box. critBlock: is there a wall, or no ground, just ahead. critLift: how far the surface you see stands above the level's own grid where it is */
function critPad(e){ return e.bd==="ant" ? 15 : e.bd==="turtle" ? 12 : 3; }
function critSol(c, r){ const g=tileAt(c, r); return g==="#" || g==="="; }
function critBlock(e, d, edge){ const ax=d>0 ? e.x+e.w+critPad(e) : e.x-critPad(e), c=Math.floor(ax/TILE), foot=Math.round((e.y+e.h)/TILE); const r1=Math.floor((e.y+e.h-7)/TILE); for(let r=Math.max(0,Math.floor((e.y+2)/TILE));r<=r1;r++) if(solidAt(c,r)) return 1; if(edge && !critSol(c,foot)) return 2; return critRise(e, ax) ? 1 : 0; }
function critSurf(x, foot){ if(typeof window.__liveSurf!=="function") return null; let s=null; try{ s=window.__liveSurf(x, foot-TILE*1.25); }catch(_){} return s!==null && s<foot+TILE*0.6 && s>foot-TILE*1.25 ? s : null; }
function critRise(e, ax){ const foot=e.y+e.h, a=critSurf(ax, foot), b=critSurf(e.x+e.w/2, foot), d=Math.max(8,Math.abs(ax-e.x-e.w/2)); return a!==null && (b===null ? foot : b)-a>d*1.1+4; }
function critNudge(e, dt){ const a=critBlock(e,1,false)===1, b=critBlock(e,-1,false)===1; if(a!==b) e.x+=(a ? -1 : 1)*150*dt; }      /* too close to a wall: it shuffles clear */
/* put down by hand a little off: every critter starts on real ground */
function critSettle(e){ if(e.zfly || e.swim!=null || e.plane!==0) return; const c=Math.floor((e.x+e.w/2)/TILE), f=Math.round((e.y+e.h)/TILE); if(c<1 || c>W-2) return; for(let d=0;d<4;d++) for(const r of [f+d,f-d]) if(critSol(c,r) && !solidAt(c,r-1)){ if(r!==f) e.y=r*TILE-e.h; for(let i=0;i<40;i++) critNudge(e,1/20); return; } }
{ const _b=buildWorld; buildWorld=function(){ const r=_b.apply(this,arguments); try{ for(const e of enemies) if(e.duo) critSettle(e); }catch(_){} return r; }; }
function critLift(e, dt){ if(e.duo) critNudge(e, dt); const foot=e.y+e.h, s=e.plane===0 && !e.zfly && e.swim==null ? critSurf(e.x+e.w/2, foot) : null, want=s===null ? 0 : Math.max(0, foot-s); e.sf=e.sf===undefined ? want : e.sf+(want-e.sf)*Math.min(1,dt*22); return e.sf; }
/* knocked out and off he goes: thrown, landing, then running for it. Walls stop him, edges turn him, he drops if the ground is gone */
function bdFlee(e, dt){ const K=e.ko, wet=(c,r)=>typeof npcRaw==="function" && npcRaw(c,r)==="~", cc=()=>Math.floor((e.x+e.w/2)/TILE);
  if(K.st==="fly" || K.st==="fall"){ const d=Math.sign(K.vx); if(d && critBlock(e, d, false)===1){ K.vx=-K.vx*0.4; K.away=-d; } e.x+=K.vx*dt; const f0=e.y+e.h; K.vy=Math.max(-900, K.vy-1500*dt); let f1=f0-K.vy*dt; K.spin+=(K.st==="fly" ? K.sv : 0)*dt;
    const r0=Math.floor((e.y)/TILE); if(K.vy>0 && solidAt(cc(), Math.floor((f1-e.h)/TILE))){ K.vy=0; f1=f0; }
    if(K.vy<=0) for(let r=Math.max(0,Math.ceil((f0-1)/TILE)); r*TILE<=f1+0.01; r++){ if(wet(cc(),r)){ e.y=r*TILE-e.h; K.st="sink"; K.t=0; try{ sfx("splash",0,0.2); }catch(_){} return; } if(critSol(cc(),r)){ f1=r*TILE; K.st="run"; K.t=Math.min(K.t,0.01); K.spin=0; K.vy=0; e.sq=1; break; } }
    e.y=f1-e.h; if(e.y>H*TILE+200){ e.dead=-1; e.ko=null; } return; }
  /* running */ e.hy=0; K.bk=(K.bk||0)+dt; const b=critBlock(e, K.away, true); if(b){ if(K.bk<0.25){ e.vx=0; K.stuck=(K.stuck||0)+dt; } else { K.away=-K.away; K.bk=0; } } else { e.vx=K.away*170; e.x+=e.vx*dt; }
  e.sd=K.away; const foot=Math.round((e.y+e.h)/TILE); if(!critSol(cc(),foot)){ K.st="fall"; K.vx=K.away*60; K.vy=0; return; }
  const far=Math.abs(e.x+e.w/2-player.x-player.w/2)>11*TILE; if(far || K.t>6 || (K.stuck||0)>0.6){ K.gone=(K.gone||0)+dt; if(far || K.gone>0.45){ e.dead=-1; e.ko=null; e.hy=0; } } }
function bdKoTick(e, dt){ const K=e.ko; K.t+=dt; critLift(e, dt); if(K.st==="fly" || K.st==="run" || K.st==="fall"){ bdFlee(e, dt); return; }
''')
R('  if(K.st==="fly"){ e.x+=K.vx*dt; e.hy=(e.hy||0)+K.vy*dt; K.vy-=1500*dt; K.spin+=K.sv*dt; if(e.hy<=0 && K.vy<0){ e.hy=0; K.st="run"; K.t=0; K.spin=0; } }\n  else { e.vx=K.away*170; e.x+=e.vx*dt; e.hy=Math.abs(Math.sin(K.t*9))*10; if(K.t>2.2){ e.dead=-1; e.ko=null; e.hy=0; } } }','  }')
R('e.ko={ st:"fly", t:0, vx:dir*230, vy:520, spin:0, sv:dir*-11, away:dir }; e.hopT=-1;','e.y-=(e.hy||0); e.hy=0; e.ko={ st:"fly", t:0, vx:dir*230, vy:520, spin:0, sv:dir*-11, away:dir }; e.hopT=-1;')
# the shared walk: the big ones turn before their claws go in, and never step through a wall or off an edge
R('''    e.x += e.vx*dt;
    const footR = Math.floor((e.x+(e.vx>0?e.w+2:-2))/TILE);''','''    critLift(e, dt); if(e.duo && e.vx && critBlock(e, Math.sign(e.vx), true)){ e.vx=-e.vx; if(e.ax && e.ax.vx) e.ax.vx=0; continue_duo(e); } else e.x += e.vx*dt;
    const footR = Math.floor((e.x+(e.vx>0?e.w+2:-2))/TILE);''')
R('if(!(e.bd && e.bnc) && (!groundAhead','if(!(e.bd && e.bnc) && !e.duo && (!groundAhead')
R('function bdPost(e){','function continue_duo(e){ if(e.ds==="burst" || e.ds==="swipe") e.vx=0; }\nfunction bdPost(e){ if(e.duo) return;')
R('const ey=e.y-(e.hy||0);','const ey=e.y-(e.hy||0)-(e.sf||0);')
# (on a cushion the cloth is above the grid everywhere: only a real rise ahead is a wall)
R('return s!==null && s<foot-5 && s>foot-TILE*2.5; }','if(s===null || s>=foot-5 || s<=foot-TILE*2.5) return false; const b=critSurf(e.x+e.w/2, foot); return (b===null ? foot : b)-s>Math.max(8,Math.abs(ax-e.x-e.w/2))*1.1; }')
R('if(vis!==null && Math.abs(vis-fy0)<TL*1.2) g.position.y=-vis;','if(o.sf>0.5 && (vis===null || fy0-o.sf<vis)) vis=fy0-o.sf; if(o.ko && (o.ko.st==="fly" || o.ko.st==="fall")) g.position.y=-Math.min(fy0, vis===null ? fy0 : vis); else if(vis!==null && Math.abs(vis-fy0)<TL*1.3) g.position.y=-vis;')
R('else { const f=Math.max(0,1-Math.max(0,o.ko.t-1.6)/0.6); g.scale.set(f,f,f); }','else { const f=Math.max(0.001,1-(o.ko.gone||0)/0.45); g.scale.set(f,f,f); }')
