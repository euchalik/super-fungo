/* PLANE_BEGIN ===== AIRPLANE (v1233, Eric: "I want to create a new level. It's got to be awesome airplane. It starts on the floor of a plane then
   up the blue and silver seats and dividers ... Then using a tiny portal on the window onto the wing with clouds and blue sky and sun and movement") =====
   The rows face us; he crosses the plane from the left wall to the right-hand window: over the seat tops, over the seats and the
   dividers between them, or under the seats, where big feet slide in from the row behind. The drinks cart fills the second aisle, so
   that one is crossed over the top. Now and then the air gets bumpy: the cabin rocks and the loose things (and he) slide. By the last
   window a tiny portal lets him out onto the wing, where he walks into the wind and clouds fly into him, to the gate on the engine.
   (No oxygen masks: "Why would I want the plane crashing".) Models: tools/plane */
const PLN={ on:false, yaw:0, pit:0, dz:0, roll:0 };
window.__plnState=()=>PLN;
if(window.POSTFX && !window.POSTFX.plane) window.POSTFX.plane={ exp:1.00, con:1.09, sat:1.07, shadow:[0.94,0.97,1.08], high:[1.05,1.0,0.93], thr:0.88, chroma:0, bloom:0.16, bloomR:1.7, bloomTint:[1.0,0.94,0.84], twinkle:0, dof:0, dofR:1, band:0.12, vig:0.42, motes:0, moteC:[1,0.93,0.78], mini:1 };
function PLY(){ const L=LEVELS[levelIdx]; return !!(L && L.three && L.theme==="plane"); }
{ const _items=themedItems;
  themedItems=function(L){ _items(L); const was=PLN.on; PLN.on=PLY();
    if(PLN.on){ const P=PLANE_PARAMS; for(const [x,z,rt] of P.orbs) spores.push({ x:x*TILE, y:(P.GR-z)*TILE, got:false, ph:x+z, plane:0, pl:1, rt }); for(const L of letters) L.rwD=plnOrbDepth(L.x,L.y+0.0*TILE); }      /* (v1254, Eric: "Relay all orbs in the level and make it make sense for jumping or crawling or showing a place to climb or swing": tools/plane/orbs.py) */
    if(!PLN.on){ if(was){ window.__plMixAdd=0; } PLN.yaw=PLN.pit=PLN.dz=PLN.roll=0; return; }
    const P=PLANE_PARAMS;
    Object.assign(PLN, { t:0, wing:false, wy:0, lane:0, roll:0, turb:0, tw:9, sl:0, slv:0, port:0, pt:0, white:0, gustT:2.5, push:0, bump:0, arrived:0 });
    PLN.feet=P.feet.map(([x,sd],i)=>({ x, sd, i, t:i*1.37, kick:i%2===1, y:6.2, tw:0, lift:0, toe:0, solid:0, wait:0, pet:true, near:7+i%3 })); PLN.pf=[]; PLN.on1=null; PLN.pz=0;
    PLN.cl=[]; PLN.toss=0; PLN.lid=null; PLN.ok=false; monInit(); }; }
/* a shoe's top (tiles over the floor) under x, where his path crosses it, or null. s 1: the one of the pair that rests. Its sides are eased, so he strolls up them */
const PLN_REST=-1.2;
function plnShoe(F, s, x){ if(F.mon) return PLN.mon && PLN.mon.st==="done" ? monTop(PLN.mon.f[s], x) : null; const T=PLANE_PARAMS.shoe[F.i%6], sd=s ? -F.sd : F.sd, fx=s ? F.x-4.2*F.sd : F.x, u=(x-fx)*sd, back=-(s ? PLN_REST : F.y); if(!s && !F.solid) return null;
  if(back<0 || Math.abs(u-0.3)>2.7) return null; const b=Math.min(6.999, back/0.5), k=Math.floor(b), f=b-k; let h=0;
  for(let i=0;i<21;i++){ const v=T[k][i]*(1-f)+T[k+1][i]*f; if(v>0) h=Math.max(h, v-2.2*Math.max(0, Math.abs(u-(-1.6+0.2*i))-0.25)); }
  return h>0.04 ? h+(s ? 0 : F.lift) : null; }
{ const _ls=window.__liveSurf;       /* his shadow falls on the shoes too */
  window.__liveSurf=function(cx, footY){ const r=_ls ? _ls(cx, footY) : null; if(!PLN.on || PLN.wing || player.plane!==0 || !PLN.feet) return r; let best=r; const P=PLANE_PARAMS;
    for(const F of PLN.feet) for(const s of [0,1]){ const t=plnShoe(F, s, cx/TILE); if(t==null) continue; const y=(P.GR-t)*TILE; if(y>=footY-4 && (best===null || y<best)) best=y; } return best; }; }
/* (v1238, Eric: "Number of spots that fungo is floating or not adhering correctly to slopes") the real top of what is under x, for drawing him and for
   each of his feet: the wing's own curve, a shoe, or the seats and things as measured off the models (tools/plane/ground.py) */
function plnVis(xs, surf){ const P=PLANE_PARAMS, xp=xs[xs.length>>1], x=xp/TILE;
  if(x>P.split){ const t=plnTop(xp); return t!=null && Math.abs(t-surf)<1.8*TILE ? t : null; }
  if(PLN.on1!=null && PLN.feet){ const z=P.GR-surf/TILE; let b=null; for(const F of PLN.feet) for(const s of [0,1]){ const t=plnShoe(F, s, x); if(t!=null && Math.abs(t-z)<1.1 && (b==null || t>b)) b=t; } if(b!=null) return (P.GR-b)*TILE; }
  const r=Math.round(surf/TILE); if(Math.abs(surf/TILE-r)>0.12) return null; const Q=P.gnd[r]; if(!Q) return null;
  const f=x*4-0.5-Q[0], i=Math.max(0, Math.min(Q.length-3, Math.floor(f))), k=Math.max(0, Math.min(1, f-i)); return r*TILE-(Q[1+i]*(1-k)+Q[2+i]*k)*TILE; }
/* the wing's top (in rows) under x (px): what he walks on is the skin itself */
/* how deep the cloth's front lies where he hangs on it (measured off the model, tools/plane/ground.py), a hand's breadth in front of it */
function plnCloth(x,z){ const P=PLANE_PARAMS; for(const q of P.cloth||[]){ if(x<q.x-0.6 || x>q.x+q.nx*0.5+0.6) continue; const u=Math.max(0,Math.min(q.nx-1.001,(x-q.x)*2)), v=Math.max(0,Math.min(q.nz-1.001,(z+0.6-q.z)*2)), i=Math.floor(u), j=Math.floor(v), a=u-i, b=v-j, d=q.d, n=q.nx; return (d[j*n+i]*(1-a)+d[j*n+i+1]*a)*(1-b)+(d[(j+1)*n+i]*(1-a)+d[(j+1)*n+i+1]*a)*b; } return 2.1; }
/* (v1254, Eric: "Something is wrong with orb placement. For example why is this one not collected?") an orb hangs at the depth he has when he is there. They all hung at the front, so over the seat tops, on
   the cloths and in the bins, where he goes further back, one could look as if it lay on him and be two tiles away */
function plnOrbDepth(px, py){ const P=PLANE_PARAMS, x=px/TILE, z=P.GR-py/TILE-0.7; if(x>P.split) return 0; if(Math.abs(x-P.belt0-0.5)<1 && z<P.cush-0.5) return -9; const tw=x>P.tow[0]-0.6 && x<P.tow[1]+0.6 && z>P.tow[2]-0.4; if(tw) return plnCloth(x,z); if(z>37.5) return 7.2; if(z>P.top-1.2) return 6.6;
  if(z>P.cush+0.4){ if(P.belts.some(b=>Math.abs(x-b-0.5)<1.2)) return 0; for(const k in P.vines){ const c=P.sc[k]; if(Math.abs(x-c)<0.9 && z>P.cush+1.2) return P.fab.some(w=>x>w[0]-0.3 && x<w[1]+0.3) ? plnCloth(x,z) : +k===8 && z<19.4 ? 0.9 : 2.1; } } return z>P.top-6 ? 2.6 : 0; }
function plnTop(xp){ const P=PLANE_PARAMS, x=xp/TILE; const tab=P.surf, i=Math.floor(x-P.sx0-0.5), f=x-P.sx0-0.5-i;
  if(i<0 || i+1>=tab.length) return null; const a=tab[i], b=tab[i+1]; if(a==null || b==null) return null;
  return (Math.abs(b-a)>1.6 ? (f<0.5?a:b) : a+(b-a)*f)*TILE; }
/* (v1257, Eric: "Trying to walk or run outside on wing makes strange bumps in surface") the wing is one smooth floor, as the dunes are on the beach: its tiles do not hold him while he is at or above its skin. From
   under the wing they still do */
function plnSkin(c){ if(!PLN.on || !PLN.wing) return false; const x=Math.max(player.x, Math.min(player.x+player.w, (c+0.5)*TILE)), t=plnTop(player.x+player.w/2); return t!=null && plnTop(x)!=null && player.y+player.h<t+1.5*TILE; }
function plnFloor(wg){ const cx=player.x+player.w/2, t=plnTop(cx), foot=player.y+player.h; if(t==null || foot>t+1.5*TILE) return;
  if(foot>=t-0.01){ if(player.vy>=0 || foot>t+2){ player.y=t-player.h; if(player.vy>=0){ player.vy=0; player.grounded=true; } } }
  else if(wg && player.vy>=0 && t-foot<=0.7*TILE){ player.y=t-player.h; player.vy=0; player.grounded=true; } }
{ const _su=curveStepUp;
  curveStepUp=function(c, r){
    if(_su(c, r)) return true;
    if(!PLN.on || c<PLANE_PARAMS.split || !player.grounded || player.vy<0 || !player.vx || state!=="play") return false;
    let rt=r; while(rt>0 && solidAt(c, rt-1)) rt--;
    const foot=player.y+player.h, top=rt*TILE, rise=foot-top; if(rise<=0.5 || rise>TILE+0.5) return false;
    const ny=top-player.h, a=Math.floor(player.x/TILE), b=Math.floor((player.x+player.w-1)/TILE);
    for(let rr=Math.floor(ny/TILE); rr<=rt-1; rr++) for(let cc=Math.min(a,c); cc<=Math.max(b,c); cc++) if(solidAt(cc, rr)) return false;
    player.y=ny; player.vy=0; CURVE.stepped=rise; if(typeof C3D!=="undefined" && C3D._gnd) C3D._gnd.dy+=rise; return true; }; }
function plnVeil(){ let d=PLN.veil; if(!d){ d=PLN.veil=document.createElement("div"); d.id="plnVeil";
    d.style.cssText="position:fixed;left:0;top:0;width:100vw;height:100vh;z-index:0;pointer-events:none;opacity:0;visibility:hidden;background:radial-gradient(ellipse at 60% 45%, #ffffff 0%, #eef5fc 70%, #dbe9f7 100%);";
    const w3=document.getElementById("world3d"); if(w3 && w3.parentNode) w3.parentNode.insertBefore(d, w3.nextSibling); else document.body.appendChild(d); }
  return d; }
function plnVeilSet(k){ const d=k>0.004 || PLN.veil ? plnVeil() : null; if(!d) return; d.style.opacity=k.toFixed(3); d.style.visibility=k>0.004 ? "visible" : "hidden"; }
function plnArrive(){ const P=PLANE_PARAMS, ox=player.x, oy=player.y; player.x=P.arr[0]*TILE; player.y=plnTop(player.x+player.w/2)-player.h-1.2*TILE; player.vx=60; player.vy=0; player.dir=1; player.onVine=false; player.rolling=0;
  player.handX=player.x+player.w/2; player.handY=player.y+player.h*0.5; checkpoint={ x:player.x, y:player.y, plane:0 }; PLN.wing=true; PLN.arrived=0; PLN.port=2; PLN.pt=0;
  cam.x=player.x+player.w/2-cam.vw/2+cam.lead; cam.y=player.y+player.h/2-cam.vh*0.56; }
/* (v1243, Eric: "Fabric stuff like this should be a back to you climb over a side climb if it's not thin") on the scarf, the hoodie and the blanket he climbs with his back to us,
   close against the cloth, and can move across; cords and belts from the side. (While he hangs on something themedTick is not reached, so this has its own turn.) */
{ const _up=updatePlayer; updatePlayer=function(dt){ if(PLN.on && PLY()) plnGrip(); _up(dt); if(PLN.on && PLY() && player.onVine && state==="play") plnHang(dt); if(PLN.on && !PLN.wing && PLY() && state==="play" && player.y<TILE+1 && player.x<PLANE_PARAMS.wr*TILE){ player.y=TILE+1; if(player.vy<0) player.vy=0; } if(PLN.on && !PLN.wing && PLY() && state==="play" && player.x<PLANE_PARAMS.wl*TILE+1){ player.x=PLANE_PARAMS.wl*TILE+1; if(player.vx<0) player.vx=0; } }; }      /* (v1251) nothing swings him through the roof */
function plnGrip(){ const P=PLANE_PARAMS, L=LEVELS[levelIdx], x=(player.x+player.w/2)/TILE; if(!player.onVine || x>P.split) return; const f=P.fab.find(q=>x>=q[0]-0.3 && x<=q[1]+0.3 && (P.GR-(player.y+player.h)/TILE)>P.cush-0.5)||null; PLN.fab=f; PLN.fabT=0.35; L.climbSide=!f; L.latClimb=!!f; }
const plnSS=(a,b,v)=>{ const t=Math.max(0,Math.min(1,(v-a)/(b-a))); return t*t*(3-2*t); };
function plnHang(dt){ plnGrip(); const P=PLANE_PARAMS, x=(player.x+player.w/2)/TILE, z=P.GR-(player.y+player.h)/TILE; if(x>P.split) return; { const y0=PLN.syaw||0, on=PLN.fab && x>P.tow[0]-1 && x<P.tow[1]+1 && z>P.top; PLN.syaw=y0+((on ? 30*plnSS(31,37,z) : 0)-y0)*Math.min(1,dt*2.6); PLN.yaw+=PLN.syaw-y0; if(on){ PLN.cxm=5.6*plnSS(24,31,z); if(PLN.lid) for(const q of PLN.lid) q.t=Math.max(0,q.t-dt/0.6);
    /* up the towel to the open side of the bin, then a hop in over its edge: when he steers left, or when he has climbed well past the floor of it */
    if((input.left && z>P.zb-0.6) || (input.up && z>P.zb+1.3)){ player.onVine=false; player.vineLock=0.7; player.grounded=false; player.cuttable=false; player.dir=-1; player.vx=-250; player.vy=-330; PLN.toss=0.42; PLN.vy0=null; try{ sfx("jump"); }catch(e){} return; } } } const b0=Math.abs(x-P.belt0-0.5)<1 && z<P.cush-0.5; const want=b0 ? -9 : z>P.cush+0.2 && !P.belts.some(b=>Math.abs(x-b-0.5)<1.2) ? (PLN.fab ? plnCloth(x,z) : z<19.4 && Math.abs(x-P.sc[8])<1.6 ? 0.9 : 2.6) : 0;      /* beside the camera he hangs in front of it */
  PLN.lane+=(want-PLN.lane)*Math.min(1,dt*7); if(Math.abs(want-PLN.lane)<0.01) PLN.lane=want; window.__plMixAdd=PLN.lane/LEVELS[levelIdx].backD; }
{ const _tick=themedTick;
  themedTick=function(dt){ _tick(dt);
    if(!PLN.on){ if(PLN.veil) plnVeilSet(0); return; }
    if(state!=="play") return;
    const P=PLANE_PARAMS, entry=(typeof ENTRY!=="undefined" && ENTRY.on); PLN.t+=dt;
    const cx=player.x+player.w/2, foot=player.y+player.h, x=cx/TILE, z=P.GR-foot/TILE;
    PLN.up=!!input.up;
    /* running or leaping past a scarf he goes on past it: he takes hold when he means to (up), or comes to it slowly */
    if(!player.onVine && !input.up && Math.abs(player.vx)>150) player.vineLock=Math.max(player.vineLock, 0.05);
    if(!player.onVine && !input.up && !input.down && z>P.zb-1 && x>P.tow[0]-1.5 && x<P.tow[1]+1.5) player.vineLock=Math.max(player.vineLock, 0.05);      /* leaping out of the bin he goes past the towel */
    /* long climbs up the seats: he goes up (and down) them quicker than a vine, stopped by anything over him */
    if(player.onVine && !entry && PLN.vy0!=null){ const d=player.y-PLN.vy0; if(Math.abs(d)>0.2 && Math.abs(d)<8){ const ny=player.y+Math.sign(d)*150*dt, c=Math.floor(cx/TILE), r=Math.floor((d<0 ? ny : ny+player.h)/TILE); if(grid[r] && grid[r][c]!=="#" && (d<0 || grid[r][c]==="|")) { player.y=ny; player.handY=player.y+player.h*0.5; } } }
    PLN.vy0=player.onVine ? player.y : null;
    /* the strap off the very first seat, by the window: up over the front of the cushion */
    if(player.onVine && !entry && PLN.up && PLN.b0 && z>P.cush-3.3){ player.onVine=false; player.vineLock=0.6; player.grounded=false; player.cuttable=false; player.vx=0; player.vy=-690; PLN.vy0=null; PLN.b0t=0; }
    /* at the end of a climb he swings himself up onto what is there */
    if(player.onVine && !entry && PLN.up){ const tow=z>P.top+1.5, seat=z>P.top-2.5 && !tow, belt=!seat && z>P.arm-2.2 && x<P.B[2]+P.BW+2 && P.belts.some(b=>Math.abs(x-b-0.5)<1.2);
      if(seat || belt){ player.onVine=false; player.vineLock=0.5; player.grounded=false; player.cuttable=false; player.vy=seat ? -610 : -560; if(belt){ const b=P.belts.find(b=>Math.abs(x-b-0.5)<1.2), sd=P.B.includes(b+1) ? 1 : -1; player.vx=sd*190; player.dir=sd; PLN.swing=0.32; PLN.sd=sd; } else player.vx=0; PLN.vy0=null; } }
    if(PLN.swing>0){ PLN.swing-=dt; player.vx=PLN.sd*190; }
    if(window.POSTFX && window.POSTFX.plane){ const Q=window.POSTFX.plane, w=x>P.split; if(PLN.fxW!==w){ PLN.fxW=w; Object.assign(Q, w ? { exp:0.96, con:1.20, sat:1.12, bloom:0.09, thr:0.94, vig:0.30 } : { exp:1.00, con:1.09, sat:1.07, bloom:0.16, thr:0.88, vig:0.42, shadow:[0.94,0.97,1.08], high:[1.05,1.0,0.93] }); if(w) PLN.fly=0; } }
    PLN.wing = x>P.split; PLN.white=Math.max(0, PLN.white-dt*1.1); PLN.bump=Math.max(0, PLN.bump-dt);
    /* where his path lies in depth: on the seats' cushions; back against the seat to climb; on along the top */
    PLN.fabT=Math.max(0,(PLN.fabT||0)-dt); if(PLN.fabT<=0 && PLN.fab){ PLN.fab=null; LEVELS[levelIdx].climbSide=true; LEVELS[levelIdx].latClimb=false; }
    if(PLN.b0 && (z>P.cush+0.05 || player.grounded && z<1 || PLN.b0t>1.2)) PLN.b0=0; if(player.onVine && Math.abs(x-P.belt0-0.5)<1 && z<P.cush-0.5){ PLN.b0=1; PLN.b0t=0; } else PLN.b0t=(PLN.b0t||0)+dt;
    const pch=P.perch.find(q=>x>=q[0]-0.4 && x<=q[1]+0.4 && z>=q[2]-0.3 && z<q[2]+2.5);      /* (v1250) on the headphones' band and on the camera he stands as deep as they are */
    const want = PLN.wing ? 0 : PLN.fly ? -10 : PLN.b0 ? -9 : pch && !player.onVine ? pch[3] : z>37.5 ? (x>P.tow[0]-0.9 && x<P.tow[1]+0.9 && PLN.toss>0 ? 0.2 : 7.2) : z>P.top-1.2 ? 6.6 : player.onVine && z>P.cush+0.4 ? (PLN.fab ? plnCloth(x,z) : z<19.4 && Math.abs(x-P.sc[8])<1.6 ? 0.9 : 2.1) : z>P.top-6 ? 2.6 : 0;
    PLN.lane += (want-PLN.lane)*Math.min(1, dt*(player.onVine?7:9)); if(Math.abs(want-PLN.lane)<0.01) PLN.lane=want;
    window.__plMixAdd = PLN.lane/LEVELS[levelIdx].backD;
    /* the camera: a touch above; by the last seat it swings round to the window; out on the wing it looks down along it */
    if(PLN.wing){ PLN.yaw=0; PLN.pit=3.2; PLN.dz=0.45; } else { const k=Math.max(0, Math.min(1, (x-(P.B[2]+30))/12)), e=k*k*(3-2*k); PLN.yaw=-42*e; { const u=Math.max(0, Math.min(1, (z-32)/7)), q=u*u*(3-2*u); PLN.pt9=(PLN.pt9==null?q:PLN.pt9+(q-PLN.pt9)*Math.min(1,dt*3)); PLN.pit=8-6.5*PLN.pt9; } PLN.dz=0.40-0.12*e; }
    /* ---- the bumpy air */
    if(!PLN.wing && !entry){ PLN.tw-=dt; if(PLN.tw<=0 && PLN.turb<=0){ PLN.turb=2.6; PLN.tw=11+Math.random()*5; PLN.pop=0; }
      if(PLN.turb>0){ PLN.turb-=dt; const q=2.6-PLN.turb, a=Math.sin(Math.PI*Math.min(1, q/2.6)); PLN.roll=a*0.055*Math.sin(q*3.4); cam.shake=Math.max(cam.shake||0, 0.55*a); PLN.amp=a;
        if(player.grounded){ player.vx += Math.sin(q*3.4)*a*900*dt; if(q>0.55+PLN.pop*0.75 && PLN.pop<2){ PLN.pop++; player.vy=-300; player.grounded=false; squashKick(8); } } }
      else { PLN.roll*=Math.max(0, 1-dt*5); PLN.amp=Math.max(0, (PLN.amp||0)-dt*2); } } else { PLN.roll=0; PLN.amp=0; }
    /* (v1251, Eric: "The light is good for seatbelt sign when there's turbulence") the sign comes on with its chime just before the air gets rough, and goes out after it */
    { const on=!PLN.wing && !entry && (PLN.turb>0 || PLN.tw<1.4); if(on && !PLN.belt){ try{ sfx("callChime"); }catch(e){} } PLN.belt=on; }
    /* (v1251) up the towel to the open side of the bin, then a hop in over its edge: when he steers left, or when he has climbed well past the floor of it */
    if(PLN.toss>0){ PLN.toss-=dt; if(player.grounded && PLN.toss<0.3) PLN.toss=0; else if(!player.grounded) player.vx=Math.min(player.vx,-215); }
    /* (v1251, Eric: "The side profile of the bin should be a transition") from outside a bin is shut at our end. As he goes in at its side the end panel opens round him and the
       view moves in; when he leaves it closes. On his way up the towel, and across the aisle, the view turns so one looks in at the open side he is headed for */
    { const ib=PLN.wing ? -1 : P.bins.findIndex(b=>z>P.zb-0.8 && x>b[0]-0.2 && x<b[1]+0.1 && !player.onVine); if(!PLN.lid) PLN.lid=[0,1].map(()=>({t:0,x:0,h:0})); PLN.lid.forEach((q,i)=>{ const on=ib===i; if(on || q.t>0.02){ if(on || Math.abs(x-q.x)<60){ q.x=on ? x : Math.max(P.bins[i][0], Math.min(P.bins[i][1], x)); q.h=Math.max(P.zb, Math.min(47, z+0.9)); } } q.t=Math.max(0, Math.min(1, q.t+(on ? dt/0.85 : -dt/0.6))); });
      const ss=plnSS; let ty=0; if(ib<0 && !PLN.wing){ if(z>36){ if(x>34 && x<58) ty=20*Math.max(-1,Math.min(1,(46-x)/7)); else if(x>106 && x<118) ty=18*(1-ss(110,117,x)); } }
      PLN.syaw=(PLN.syaw||0)+(ty-(PLN.syaw||0))*Math.min(1,dt*2.6); PLN.yaw+=PLN.syaw; if(PLN.mon && PLN.mon.q>0.01){ const q=PLN.mon.q; PLN.yaw*=1-q; PLN.dz+=((PLN.mon.cam ? PLN.mon.cam[2] : 1.06)-PLN.dz)*q; PLN.pit+=(6-PLN.pit)*q; } PLN.bz=(PLN.bz||0)+((ib>=0?1:0)-(PLN.bz||0))*Math.min(1,dt*2.4); PLN.dz-=0.10*PLN.bz; PLN.cxm=5.6*ss(24,31,z); }
    /* the loose things slide with the lean and spring home */
    { const f=PLN.roll*150-PLN.sl*26-PLN.slv*4.2; PLN.slv+=f*dt; PLN.sl=Math.max(-0.7, Math.min(0.7, PLN.sl+PLN.slv*dt)); }
    /* ---- the feet. (v1236, Eric: "I should be able to jump and stand on the shoes. Ankles shouldn't be walls", "Feet should kick and step on")
       One of each pair rests there: a thing to hop onto or stroll over. The other takes turns: it lifts, hangs over the floor and STEPS (under it, a heart;
       once it is down he can stand on it, and rides it up), or draws back and KICKS. Only the sole coming down and the kick hurt; nothing here is a wall. */
    { const q01=(q)=>{ q=Math.max(0, Math.min(1, q)); return q*q*(3-2*q); }; PLN.pf=PLN.pf.filter(p=>(p.t+=dt)<0.7);
      let hit=0, hsd=0, kick=false;
      for(const F of PLN.feet){ if(F.mon) continue; F.t+=dt; const L=F.kick ? 3.5 : 6.9; if(F.t>=L){ F.t=0; F.kick=!F.kick; F.dn=false; F.wait=0; F.pet=Math.random()<0.7; F.near=(F.kick ? 6 : 8)+(Math.random()*5-2.5); }
        /* it bides its time: it stirs as he comes, or now and then on its own */
        if(F.t>0.2 && F.t<0.3 && F.wait<4){ F.wait+=dt; const dd=Math.abs(x-F.x); let go=dd<=F.near && dd>=2.4; if(!go && F.pet && F.wait>0.8 && dd<17) for(const e of enemies) if(e.bd==="fuzz" && !e.dead && !e.pk && e.fz!=="flat" && Math.abs((e.x+e.w/2)/TILE-F.x)<1.6){ go=true; break; } if(!go) F.t=0.2; } const u=F.t, dx=x-F.x; F.lift=0; F.solid=0; F.mix=0;
        /* (v1239, Eric: "make the movement more human") F.phi: the foot's pitch, + with the heel up; F.tau: the toes against it; F.pv: what it turns over (1 the ball, 2 the
           heel, 0 the ankle). A person gathers first (the heel peels up over the toes), swings from the knee, lands heel first, and rolls off the toes again to leave */
        const E=(a,b)=>q01((u-a)/(b-a)); F.phi=F.tau=0; F.pv=1;
        if(F.kick){ const back=E(0.85,1.5), go=Math.max(0, Math.min(1, (u-1.60)/0.17)), g2=go*go*(3-2*go), home=E(2.05,2.95), hang=E(1.77,1.95);
          F.y=3.9-0.4*back-5.1*g2+5.5*home; F.lift=(0.35*back*(1-g2)+0.75*g2+0.55*hang)*(1-home)+0.45*Math.sin(Math.PI*home);
          const peel=E(0.22,0.80); F.phi=(26*peel+12*back)*(1-g2)+(-6*g2-13*hang)*(1-home)+9*Math.sin(Math.PI*home); F.tau=-F.phi*(back>0.35 || go>0 ? 0.35 : 1); F.pv=back>0 ? 0 : 1; if(back>0) F.mix=back; else F.mix=0; if(home>0) F.mix=1-home;
          if(u>=1.62 && !F.dn){ F.dn=true; if(Math.abs(dx)<26) sfx("woosh",0.3); }
          if(u>1.64 && u<1.92 && Math.abs(dx)<1.95 && z<2.8){ hit=1; hsd=dx<0?-1:1; kick=true; } }
        else { const peel=E(0.22,0.85), out=E(0.90,1.72), up=E(0.80,1.45), gather=E(1.80,2.14), fall=Math.max(0, Math.min(1, (u-2.15)/0.13)), slap=E(2.27,2.36), off=E(4.95,5.42), home=E(5.36,6.25), set=E(6.12,6.5);
          F.y=3.9-5.1*out+5.1*home; F.lift=(1.75*up+0.25*gather)*(1-fall*fall)+0.95*Math.sin(Math.PI*E(5.30,6.30));
          if(u>1.72 && u<2.15) F.lift+=0.07*Math.sin(u*6.3);
          if(u<2.15){ F.phi=26*peel*(1-out)-15*out-5*gather; F.tau=-F.phi*(up<0.15 ? 1 : 0.35)-6*out; F.pv=1; F.mix=up; }
          else if(u<4.9){ F.phi=-20+13*fall+7*slap; F.tau=-6*(1-slap); F.pv=2; F.mix=0; }
          else { F.phi=17*off*(1-0.75*home)*(1-set)+0; F.tau=-F.phi*(home>0 ? Math.max(0.3,1-home*2) : 1); F.pv=1; F.mix=Math.min(1,home*3)*(1-set); }
          F.solid=u<1.2 ? 0 : u<2.15 ? 1 : u<2.30 ? 1 : 2;           /* 1: he can be on top of it; 2: it is down, and he goes up over it from any side */
          if(u>=2.28 && !F.dn){ F.dn=true; PLN.pf.push({x:F.x, t:0}); if(Math.abs(dx)<30){ sfx("stomp",0,0.3); cam.shake=Math.max(cam.shake||0, 0.35*(1-Math.abs(dx)/30)); } }
          if(u>2.15 && u<2.30 && Math.abs(dx)<1.75 && z<F.lift+0.9 && z+player.h/TILE>F.lift && PLN.on1!==F){ hit=1; hsd=dx<0?-1:1; } }
        F.k=F.y<3.8 ? 1 : 0; }
      if(!PLN.wing && !entry && hit && player.invuln<=0 && !player.dead){ hurt(); player.vx=hsd*(kick?430:300); player.vy=kick ? -640 : -330; player.grounded=false; PLN.on1=null; squashKick(-10); }
      else if(!PLN.wing && !entry && !player.onVine && !player.dead && z<9){
        const was=PLN.on1; let on=null, top=-1, foot3=null;
        for(const F of PLN.feet) for(const s of [0,1]){ const t=plnShoe(F, s, x); if(t==null || t<=0.04) continue; const me=was===(s ? F.i : F), id=s ? F.i : F, solid=s || F.mon ? 2 : F.solid;
          const land=player.vy>=0 && PLN.pz>=t-0.35 && z<=t+0.05, stay=me && player.vy>=-40 && z>t-2.2 && z<t+0.9, over=solid===2 && player.vy>=0 && z<t;
          if((land || stay || over) && t>top){ on=id; top=t; foot3={over:over && !land && !stay, F, s}; } }
        if(on!=null){ let nz=top; if(z<top-0.02 && (foot3.over || (was===on && (foot3.s || foot3.F.solid===2) && (foot3.F.mon || foot3.F.lift<0.02)))) nz=Math.min(top, Math.max(z, Math.min(PLN.pz, top))+15*dt);
          if(was==null && player.vy>200){ squashKick(-6); sfx("land",0,0.05); }
          player.y=(P.GR-nz)*TILE-player.h; player.vy=0; player.grounded=true; player.coyote=Math.max(player.coyote||0, 0.1); }
        PLN.on1=on; }
      else PLN.on1=null;
      monTick(dt, x, z, entry);
      PLN.pz=P.GR-(player.y+player.h)/TILE;
      /* the little ones: they go round a shoe that is in their way, and (v1237, Eric: "Allow the little dudes to be squashed by being kicked or stepped on")
         a foot that comes down on one leaves it flat till it lifts again, a kick squashes it and sends it tumbling. Neither ever dies: they pop back up */
      if(!PLN.wing) for(const e of enemies){ if(e.bd!=="fuzz" || e.dead) continue; const ex=(e.x+e.w/2)/TILE;
        const squash=(d)=>{ if(e.fz!=="flat"){ if(e.emb) emHit(e, d, true); else { e.fz="flat"; e.flatK=0; bdS(e,"snailSquish",0,0.15); } } e.fz="flat"; e.fzT=0; e.vx=0; e.kbT=0; };
        if(e.pk){ const k=e.pk, nx=e.x+k.vx*dt, lead=(k.vx<0 ? nx : nx+e.w)/TILE; k.vy-=1500*dt; k.h+=k.vy*dt;
          if(solidAt(Math.floor(lead), Math.floor((e.y+e.h-6)/TILE)) || lead<P.wl+0.3 || lead>P.wr-0.3) k.vx*=-0.35; else e.x=nx;
          e.fz="flat"; e.fzT=0; e.vx=0; if(k.h<=0){ if(k.n++<1){ k.h=0; k.vy=210; k.vx*=0.45; bdS(e,"snailSquish",0,0.15); } else { e.pk=null; k.h=0; } } e.hy=k.h; continue; }
        let gone=false;
        for(const F of PLN.feet){ if(F.mon){ const M=PLN.mon; if(M && M.st==="fight" && M.kind==="stomp" && M.ph==="slam" && Math.abs(ex-M.f[M.a].x)<1.8) squash(ex<M.f[M.a].x?-1:1); continue; } const u=F.t, dm=ex-F.x;
          if(F.kick && u>1.64 && u<1.86 && Math.abs(dm)<1.9){ const d=Math.abs(dm)<0.25 ? (Math.random()<0.5 ? -1 : 1) : Math.sign(dm); squash(d); e.pk={ vx:d*(250+Math.random()*90), vy:470+Math.random()*110, h:1, n:0 }; e.sd=d; gone=true; break; }
          if(!F.kick && u>2.15 && u<2.34 && F.lift<1.1 && Math.abs(dm)<1.8){ squash(dm<0 ? -1 : 1); e.under=F; }
          if(e.under===F){ if(!F.kick && u>2.1 && u<5.45){ if(e.fz==="flat") e.fzT=Math.min(e.fzT, 0.7); } else e.under=null; } }
        if(gone || e.fz==="flat") continue;
        for(const F of PLN.feet) if(!F.mon) for(const fx of (F.solid===2 ? [F.x-4.2*F.sd, F.x] : [F.x-4.2*F.sd])){ const d=ex-fx; if(Math.abs(d)<2.3){ const g=d<0?-1:1; e.x+=g*Math.min(2.3-Math.abs(d), 5*dt)*TILE; if(e.vx*g<0) e.vx=-e.vx; if(e.sd*g<0) e.sd=g; } } } }
    /* ---- (v1244, Eric: "Add a trampoline cup if you're on the cushion up to the portal") he sinks into the skin, it gathers, and throws him up to the portal */
    { const C=P.cup, S=PLN.cs||(PLN.cs={d:0,v:0,st:0,t:0}), top=C[2]+P.cush; S.v+=(-420*(S.d-(S.st===1?0.62:0))-(S.st===1?30:9)*S.v)*dt; S.d=Math.max(-0.35,Math.min(0.9,S.d+S.v*dt)); if(Math.abs(S.d)<0.002 && Math.abs(S.v)<0.02) S.d=S.v=0; PLN.cupD=S.d;
      if(S.st===0 && !entry && !PLN.wing && !PLN.port && !player.dead && !player.onVine){ const dx=C[0]-x, toward=dx>0 ? (input.right||keys.right) : (input.left||keys.left);
        if(player.grounded && Math.abs(z-P.arm)<0.3 && Math.abs(dx)<2.35 && Math.abs(dx)>1.2 && toward){ player.vy=-430; player.grounded=false; player.cuttable=false; S.hop=0.5; }      /* walking up to it he hops on */
        S.hop=Math.max(0,(S.hop||0)-dt); S.off=Math.max(0,(S.off||0)-dt); if(S.off>0 && !player.grounded && Math.abs(dx)<2.4) player.vx=Math.min(player.vx,-150); if(!(S.off>0) && !player.grounded && Math.abs(dx)<(S.hop>0?2.6:2.0) && z>top-0.9 && z<top+4 && player.vy>-330){ player.vx=dx*TILE*7; } }      /* over it, it draws him in */
      if(S.st===0 && !entry && !PLN.wing && !PLN.port && player.vy>=0 && Math.abs(x-C[0])<1.75 && z<top+0.12 && z>top-0.6 && !player.dead){ S.st=1; S.t=0; S.v=Math.max(S.v,Math.min(14,4+player.vy/70)); player.vx=0; player.rolling=0; sfx("bounce"); squashKick(-14); }
      if(S.st===1){ S.t+=dt; player.vx=0; player.vy=0; player.x+=((C[0]*TILE-player.w/2)-player.x)*Math.min(1,dt*16); player.y=(P.GR-top)*TILE-player.h; player.grounded=true;
        if(S.t>0.17){ S.st=2; S.t=0; const h=(P.port[1]+0.9-top)*TILE; player.vy=-Math.sqrt(2*GRAV*h); player.grounded=false; player.coyote=0; player.cuttable=false; squashKick(16); try{ sfx("boing"); }catch(e){} } }
      if(S.st===2){ S.t+=dt; player.cuttable=false; player.vineLock=Math.max(player.vineLock,0.1); if(PLN.port || PLN.wing || (S.t>0.2 && player.grounded) || S.t>1.6) S.st=0; else { player.vx=0; player.x+=((P.port[0]*TILE-player.w/2)-player.x)*Math.min(1,dt*3.2); } } }
    /* ---- the tiny portal on the window. (v1252, Eric: "We need to gate the window portal so that you can't get out there without min amount + what's outside to compete the level") */
    { const lk=plnLocked(); if(!PLN.wing && !lk && !PLN.ok && !entry){ PLN.ok=true; try{ syncHUD(); sfx("portalOpen"); portalToast("The window portal is open"); }catch(e){} } PLN.lk=lk; PLN.lkT=Math.max(0,(PLN.lkT||0)-dt);
      if(lk && !monUp() && !PLN.wing && !entry && x>P.port[0]-1.7 && z>P.top-1.5 && z<P.top+6 && !(PLN.lkT>0)){ PLN.lkT=1.8; sfx("portalLocked"); if(PLN.cs) { PLN.cs.st=0; PLN.cs.off=1.4; } player.vx=-190; } }
    if(!PLN.wing && !PLN.lk && !PLN.port && !entry && x>P.port[0]-1.7 && z>P.top-1.5 && z<P.top+6){ PLN.port=1; PLN.pt=0; PLN.px=player.x; PLN.py=player.y; try{ sfx("bubblePop",0,0.3); }catch(e){} }
    if(PLN.port===1){ PLN.pt+=dt; const k=Math.min(1, PLN.pt/0.55), e=k*k; player.vx=player.vy=0; player.x=PLN.px+(P.port[0]*TILE-player.w/2-PLN.px)*Math.min(1,k*1.5); player.y=PLN.py+((P.GR-P.port[1]-0.4)*TILE-PLN.py)*Math.min(1,k*1.5)-Math.sin(k*3.14)*10; PLN.white=Math.max(PLN.white, e*1.05); if(PLN.pt>0.62) plnArrive(); }
    if(PLN.port===2){ PLN.pt+=dt; if(PLN.pt>1) PLN.port=3; }
    if(!PLN.wing && PLN.port===3) PLN.port=0;
    /* ---- the wing: clouds come at him on the wind. Little ones he can hop; a big one swallows him for a moment and shoves him back */
    if(PLN.wing){ PLN.arrived+=dt; PLN.gustT-=dt;
      if(PLN.arrived>1.4 && PLN.gustT<=0 && PLN.cl.length<4){ const big=Math.random()<0.45, sx=Math.min(P.gate+14, x+15), top=plnTop(cx); const base=top!=null ? P.GR-top/TILE : z;
        PLN.cl.push({ x:sx, z:base+(big ? 1.6 : 0.9)+(Math.random()<0.25 ? 2.4 : 0), r:big ? 3.1 : 1.7, v:5.5+Math.random()*2.5, q:Math.floor(Math.random()*6), hit:false, a:0, sd:Math.random(), big }); PLN.gustT=1.7+Math.random()*1.7; }
      for(const C of PLN.cl){ C.x-=C.v*dt; if(!C.hit) C.a=Math.min(1, C.a+dt*0.9); const g=plnTop(C.x*TILE); if(g!=null){ const w=P.GR-g/TILE+(C.big?1.6:0.9); if(C.z<w) C.z+=(w-C.z)*Math.min(1,dt*4); }
        const dx=(C.x-x)/(C.r*0.95), dy=(C.z-(z+0.7))/(C.r*0.62); if(!C.hit && dx*dx+dy*dy<1){ C.hit=true; PLN.push=C.big ? 0.55 : 0.28; PLN.pv=C.big ? 330 : 240; PLN.hits=(PLN.hits||0)+1; if(player.rolling>0) endRoll(); squashKick(C.big?12:7); }
        if(C.hit) C.a=Math.max(0, C.a-dt*0.85);      /* (v1240) it drifts on past him, thinning */ }
      PLN.cl=PLN.cl.filter(C=>C.x>x-22 && C.x>P.wte-14 && !(C.hit && C.a<=0));
      if(PLN.push>0){ PLN.push-=dt; player.vx*=Math.exp(-dt*(PLN.pv>300 ? 5.0 : 3.2));       /* (v1239) a cloud is soft: it slows him, it does not shove him back */ } } else PLN.cl.length=0;
    plnVeilSet(Math.min(1, PLN.white)); }; }
/* PLANE_END */

/* (v1251, Eric: "Swinging = lasso") in the cabin his line holds on the ceiling's and the bins' real undersides */
{ const _lc=lassoCast; lassoCast=function(nx, ny){ let h; if(typeof PLN!=="undefined" && PLN.on && !PLN.wing){ const w=PLANE_PARAMS.tow, sv=[];      /* (v1252) the towel is no place for a hook: the line goes past it to the ceiling */
      for(let r=0;r<PLANE_PARAMS.GR;r++) for(let c=w[0];c<w[1];c++) if(grid[r] && grid[r][c]==="|"){ sv.push([r,c]); grid[r][c]="."; } h=_lc(nx, ny); for(const [r,c] of sv) grid[r][c]="|"; } else h=_lc(nx, ny); if(!h || typeof PLN==="undefined" || !PLN.on) return h; const P=PLANE_PARAMS, x=h.ax/TILE, r=Math.floor(h.ay/TILE); if(x>P.split) return h; const cy=player.y+player.h/2;
    if(r===0){ const inn=P.bins.some(b=>x>=b[0]-0.5 && x<=b[1]+0.5), dr=P.bins.some(b=>x>=b[0]-8 && x<=b[1]+8) && x>P.wl+1; h.ay=(P.GR-(inn ? 47.0 : dr ? 47.25 : 48.6))*TILE; }
    else if(r===P.GR-P.zb && cy>h.ay) h.ay=(P.GR-P.zb+1)*TILE;
    return h; }; }
