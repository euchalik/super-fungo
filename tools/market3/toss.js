/* MKTOSS_BEGIN */
/* (v1270, Eric: "I want to add Ant guy being the one tossing the food" ... "Every section" ... "I want the ant to be detailed in how its tossing the foods") One of him at each display.
   He spots you, fetches whatever that section sells, shows he has it, winds up and throws it at where you will be; it lands, bounces and rolls on down the display. A soft shadow on the
   ground says where it will come down. Big things he heaves over his head with both hands, middling ones he puts like a shot, flat and long ones he whips out sidearm (bananas come back).
   He laughs if it gets you and throws a fit if it doesn't. Bop him and he sits down in stars, whatever he had bursting on his head; the second one sends him off, and that display goes quiet. */
const TOSS={ REL:{heave:0.768, shot:0.785, side:0.795}, LEN:{heave:66/25, shot:62/25, side:58/25, miss:38/25}, GET:0.17,
  FOOD:{ apple:["heave",1.0], orange:["heave",1.0], melon:["heave",1.22,1], cabbage:["heave",1.5,1], onion:["shot",0.8], tomato:["shot",0.98], potato:["shot",0.95], banana:["side",0.62], pop:["side",0.85], scoop:["shot",0.95], cancan:["shot",0.85], gumbox:["side",0.75] },
  AT:[ { x:22.4, row:44, food:["apple"], far:10, every:1.5 }, { x:47.6, row:36, food:["orange"], far:10.5, every:0.9 }, { x:92.4, row:40, food:["banana"], far:11, every:1.0, up:14 }, { x:122.6, row:43, food:["melon"], far:10.5, every:1.3 },
       { x:171.6, row:38, food:["onion","tomato","onion","cabbage","potato"], far:10.5, every:0.8, up:7 }, { x:237.6, row:39, food:["pop","scoop"], far:10.5, every:1.3, up:10, cold:1 }, { x:302.4, row:44, food:["cancan","gumbox"], far:10.5, every:1.3 } ] };
{ const _items=themedItems; themedItems=function(L){ _items(L); if(MK.on) MK.spawn=[]; }; }      /* the net sacks are gone: he does the throwing */
function tossPlace(){ if(!MK.on) return; try{ rexCamHook(); }catch(e){} tossCamHook(); MK.tcK=0; MK.tcE=null; MK.tossers=[]; enemies=enemies.filter(e=>!TOSS.AT.some(T=>Math.abs((e.x+e.w/2)/TILE-T.x)<4.5 && Math.abs((e.y+e.h)/TILE-T.row)<4));      /* the spot is his alone */
  for(const T of TOSS.AT){ const e={ x:T.x*TILE-18, y:T.row*TILE-50, w:36, h:50, vx:0, dead:0, plane:0, bd:"ant", duo:1, rg:0, rwD:0, th:T, sd:-1, ds:"idle", stT:0, hp:2, cool:0, nth:0 }; enemies.push(e); MK.tossers.push(e); } }
function tossTick(e, dt){ const T=e.th, cx=e.x+e.w/2, px=player.x+player.w/2, dx=px-cx, ad=Math.abs(dx)/TILE, dy=(player.y+player.h-e.y-e.h)/TILE, S=player.plane===0 && !player.dead, go=(s)=>{ e.pds=e.ds; e.ds=s; e.stT=0; };
  e.vx=0; e.stT=(e.stT||0)+dt; e.cool=Math.max(0,(e.cool||0)-dt); const R=MK.rex, quiet=T.cold && ((R && R.st!=="off" && R.st!=="win") || (MK.db && MK.db.st!=="shut" && !(R && R.st==="win")));
  const on=S && !quiet && ad<T.far && ad>2.4 && Math.abs(dy)<(T.up||8) && (dx<0 || ad<9), how=TOSS.LEN[e.ds]!==undefined && e.ds!=="miss" ? e.ds : null;
  if(e.hold && !how){ const h=e.hp3||e; MK.fx.push({k:"pop", x:h.x, y:h.y, id:++MK.id, kind:e.hold, r:TOSS.FOOD[e.hold][1]*TILE, dir:e.sd}); e.hold=null; }      /* interrupted: it bursts over him */
  if(!how && e.ds!=="dazed" && Math.abs(dx)>0.6*TILE && ad<24) e.sd=Math.sign(dx)||e.sd;
  if(how){ const D=TOSS.LEN[how], u=e.stT/D; if(u<0.52 && Math.abs(dx)>TILE) e.sd=Math.sign(dx)||e.sd;
    if(!e.hold && !e.out && u>TOSS.GET){ e.hold=e.food; e.hid=++MK.id; bdS(e,"bounce",0.2,0.1); }
    if(e.hold && u>=TOSS.REL[how]){ tossGo(e, T); }
    if(u>=1){ e.out=false; go("idle"); e.cool=T.every; e.wait=1; } }
  else if(e.ds==="spot"){ if(e.stT>1.06){ go("idle"); e.cool=0.05; } }
  else if(e.ds==="laugh"){ if(e.stT>1.9){ go("idle"); e.cool=0.5; } }
  else if(e.ds==="miss"){ if(e.stT>TOSS.LEN.miss){ go("idle"); e.cool=0.35; } }
  else if(e.ds==="dazed"){ if(e.stT>2.1){ go("spot"); e.sd=Math.sign(dx)||e.sd; } }
  else { if(e.ds!=="idle") go("idle"); const o=e.shot;
    if(o && o.got){ e.shot=null; go("laugh"); }
    else if(o && (o.dead>0 || o.land>1.1)){ e.shot=null; if(!o.pop && ad<T.far && Math.random()<0.6){ go("miss"); bdS(e,"hedgeHuff",0,0.3); } }
    else if(on && e.cool<=0 && !(o && !o.land)){ if(!e.met){ e.met=1; go("spot"); bdS(e,"hedgeHuff",0,0.3); } else { const k=T.food[e.nth++%T.food.length]; e.food=k; e.out=false; go(TOSS.FOOD[k][0]); } } }
  const thr=S && (player.rolling>0 || player.launched) && ad<4;
  const u2=how ? e.stT/TOSS.LEN[how] : 0;
  e.ex = e.ds==="dazed" ? (e.stT<0.5 ? "Wince" : "Sleepy") : thr ? "Scared" : how ? (u2<0.18 ? "Curious" : u2<0.34 ? "Wince" : u2<0.62 ? "Smug" : u2<0.86 ? "Angry" : "Surprised") : e.ds==="laugh" ? "Joy" : e.ds==="miss" ? "Angry" : e.ds==="spot" ? (e.stT<0.3 ? "Surprised" : "Angry") : on ? "Smug" : (e.bdT%9)>6 ? "Curious" : "Neutral";
  if(e.ds==="dazed"){ e.lx=Math.cos(e.stT*7); e.ly=Math.sin(e.stT*7)*0.8; } else if(how && u2<0.2){ e.lx=-0.8; e.ly=0.8; } else if(S && ad<18){ e.lx=0.5; e.ly=Math.max(-0.8,Math.min(0.8,dy/4)); } else { e.lx=Math.sin(e.bdT*1.1)*0.8; e.ly=0; } }
/* lets go: thrown to come down where he is heading, in an arc you can read */
function tossGo(e, T){ const k=e.hold, F=TOSS.FOOD[k], r=F[1]*TILE, h=e.hp3||{ x:e.x+e.w/2+e.sd*TILE, y:e.y-TILE }; e.hold=null; e.out=true; const px=player.x+player.w/2, foot=player.y+player.h, vine=player.onVine;
  let tx=px+Math.max(-150,Math.min(150,player.vx))*0.55; if((tx-h.x)*e.sd<2.2*TILE) tx=h.x+e.sd*2.2*TILE; if(Math.abs(tx-h.x)>T.far*TILE) tx=h.x+e.sd*T.far*TILE;
  const o={ id:++MK.id, k, th:e, r, x:h.x, y:h.y, rot:0, dead:0, big:!!F[2], x0:-1e9, hop:0, path:null, seg:0, age:0, land:0, dirT:e.sd };
  if(k==="banana"){ o.boom=1; o.ax=px; o.ay=vine ? player.y+player.h*0.4 : foot-0.9*TILE; o.sx=h.x; o.sy=h.y; o.vx=e.sd*380; o.vy=0; o.dur=Math.max(1.5, 0.9+Math.abs(px-h.x)/TILE*0.11); }
  else { let c=Math.floor(tx/TILE), q=Math.max(0,Math.floor(foot/TILE)-4); while(q<H && !(tileOn(0,c,q)==="#")) q++; let ty=q<H ? q*TILE : foot; if(ty>foot+9*TILE) ty=foot; const d=Math.abs(tx-h.x)/TILE, tf=0.62+0.050*d; o.tx=tx; o.ty=ty; o.tf=tf; o.vx=(tx-h.x)/tf; o.vy=(ty-r-h.y)/tf-0.5*1700*tf; }
  MK.rollers.push(o); e.shot=o; bdS(e,"woosh",F[2] ? -0.3 : 0.1, 0.1); }
/* what is special to thrown things: called for each before the ordinary rolling rules. true: dealt with */
function tossRoll(o, dt){ if(!o.th) return false; o.age+=dt; const burst=()=>{ o.dead=0.001; o.pop=1; MK.fx.push({k:"pop", x:o.x, y:o.y, id:o.id, kind:o.k, r:o.r, dir:Math.sign(o.vx)||1}); };
  if(o.boom){ /* the banana goes out past him, turns over and comes home */
    const u=o.age/o.dur, s=Math.sin(Math.PI*Math.min(1,u)), e=o.th, bx=e.x+e.w/2, by=e.y+6, g=u<0.5 ? 0 : (u-0.5)*2, sx=o.sx+(bx-o.sx)*g, sy=o.sy+(by-o.sy)*g, X=sx+(o.ax+o.dirT*1.5*TILE-sx)*Math.pow(s,0.8), Y=sy+(o.ay-sy)*Math.pow(s,0.8)+Math.sin(u*6.283)*-1.5*TILE; o.vx=(X-o.x)/Math.max(dt,1e-4); o.x=X; o.y=Y; o.rot+=dt*15; if(o.dead>0) return true;
    if(u>=1 || e.ko){ o.dead=9; o.land=9; return true; }
    if(player.plane===0 && !(player.shiftT>0) && !o.got){ const cx=player.x+player.w/2, cy=player.y+player.h/2, ds=Math.hypot(o.x-cx,(o.y-cy)*0.8), rolly=player.rolling>0 || MK.rollGrace>0 || player.launched;
      if(rolly && ds<1.7*TILE){ burst(); sfx("rollKill"); return true; }
      if(ds<0.95*TILE && (player.onVine || (player.grounded && (MK.kcool||0)<=0))){ o.got=1; sfx("tumble"); squashKick(-10); if(player.onVine) MK.slide=0.28; else { MK.knock=0.26; MK.kcool=1.1; MK.kvx=Math.sign(o.vx)*170; player.vy=-240; player.grounded=false; } } }
    return true; }
  if(o.dead>0) return false; if(o.land>0 || (o.vy>=0 && o.age>o.tf*0.96)) o.land+=dt; if(o.age>o.tf+3.4 || (o.land>0.5 && Math.abs(o.vx)<26)) burst(); return false; }
{ const _t=themedTick; themedTick=function(dt){ _t(dt); if(!MK.on || state!=="play" || !(MK.slide>0)) return;      /* a banana in the back: his grip slips and he slides a way down the bunch, never off it */
    MK.slide-=dt; if(player.onVine){ const c=Math.floor((player.x+player.w/2)/TILE), ny=player.y+8*TILE*dt, r=Math.floor((ny+player.h*0.75)/TILE); if(tileOn(0,c,r)==="|") player.y=ny; else MK.slide=0; } }; }
/* the camera eases back so the two of them share the picture, on a phone held upright too */
function tossCamHook(){ if(window.__camFocus && window.__camFocus.__ts) return; const _cf=window.__camFocus; window.__camFocus=function(){ const r=_cf ? _cf() : null; if(r && r.k>0.02) return r; if(!MK.on || !MK.tossers) return r; const px=player.x+player.w/2, T=TILE; let b=null, bd=1e9;
    for(const e of MK.tossers){ if(e.ko || e.dead || e.hp<=0 || !enemies.includes(e)) continue; const d=Math.abs(e.x+e.w/2-px)/T; if(d<(e.th.far+(MK.tcE===e ? 2.5 : 0)) && d<bd && Math.abs(player.y-e.y)<(e.th.up||8)*T && player.plane===0) { b=e; bd=d; } }
    const now=performance.now(), dt=Math.min(0.05,(now-(MK.tcN||now))/1000); MK.tcN=now; const q=b && b.th.cold && MK.rex && MK.rex.st!=="off" && MK.rex.st!=="win" ? null : b; if(q) MK.tcE=q; MK.tcK=Math.max(0,Math.min(1,(MK.tcK||0)+(q ? dt/0.9 : -dt/0.8))); if(MK.tcK<0.01 || !MK.tcE){ if(!q) MK.tcE=null; return r; }
    const e=MK.tcE, ex=e.x+e.w/2, l=Math.min(px,ex)-2.0*T, rr=Math.max(px,ex)+2.4*T, z=Math.max(0.52,Math.min(1,viewW/((rr-l)*1.06))); if(z>0.985) return r; const k=MK.tcK*MK.tcK*(3-2*MK.tcK), hi=Math.min(player.y,e.y), lo=Math.max(player.y+player.h,e.y+e.h);
    return { x:(l+rr)/2, y:(hi+lo)/2-1.0*T, z, k:0.92*k, free:true }; }; window.__camFocus.__ts=true; }
/* MKTOSS_END */
