/* PLANE_BEGIN ===== AIRPLANE (v1233, Eric: "I want to create a new level. It's got to be awesome airplane. It starts on the floor of a plane then
   up the blue and silver seats and dividers ... Then using a tiny portal on the window onto the wing with clouds and blue sky and sun and movement") =====
   The rows face us; he crosses the plane from the left wall to the right-hand window: over the seat tops, over the seats and the
   dividers between them, or under the seats, where big feet slide in from the row behind. The drinks cart fills the second aisle, so
   that one is crossed over the top. Now and then the air gets bumpy: the cabin rocks and the loose things (and he) slide. By the last
   window a tiny portal lets him out onto the wing, where he walks into the wind and clouds fly into him, to the gate on the engine.
   (No oxygen masks: "Why would I want the plane crashing".) Models: tools/plane */
const PLN={ on:false, yaw:0, pit:0, dz:0, roll:0 };
window.__plnState=()=>PLN;
if(window.POSTFX && !window.POSTFX.plane) window.POSTFX.plane={ exp:1.03, con:1.09, sat:1.07, shadow:[0.94,0.97,1.08], high:[1.05,1.0,0.93], thr:0.80, chroma:0, bloom:0.26, bloomR:1.7, bloomTint:[1.0,0.94,0.84], twinkle:0, dof:0, dofR:1, band:0.12, vig:0.42, motes:0, moteC:[1,0.93,0.78], mini:1 };
function PLY(){ const L=LEVELS[levelIdx]; return !!(L && L.three && L.theme==="plane"); }
{ const _items=themedItems;
  themedItems=function(L){ _items(L); const was=PLN.on; PLN.on=PLY();
    if(!PLN.on){ if(was){ window.__plMixAdd=0; } PLN.yaw=PLN.pit=PLN.dz=PLN.roll=0; return; }
    const P=PLANE_PARAMS;
    Object.assign(PLN, { t:0, wing:false, wy:0, lane:0, roll:0, turb:0, tw:9, sl:0, slv:0, port:0, pt:0, white:0, gustT:2.5, push:0, bump:0, arrived:0 });
    PLN.feet=P.feet.map(([x,sd],i)=>({ x, sd, i, t:i*1.37, per:4.6+(i%3)*0.7, y:4, tw:0 }));
    PLN.cl=[]; }; }
/* the wing's top (in rows) under x (px): what he walks on is the skin itself */
function plnTop(xp){ const P=PLANE_PARAMS, x=xp/TILE; const tab=P.surf, i=Math.floor(x-P.sx0-0.5), f=x-P.sx0-0.5-i;
  if(i<0 || i+1>=tab.length) return null; const a=tab[i], b=tab[i+1]; if(a==null || b==null) return null;
  return (Math.abs(b-a)>1.6 ? (f<0.5?a:b) : a+(b-a)*f)*TILE; }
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
{ const _tick=themedTick;
  themedTick=function(dt){ _tick(dt);
    if(!PLN.on){ if(PLN.veil) plnVeilSet(0); return; }
    if(state!=="play") return;
    const P=PLANE_PARAMS, entry=(typeof ENTRY!=="undefined" && ENTRY.on); PLN.t+=dt;
    const cx=player.x+player.w/2, foot=player.y+player.h, x=cx/TILE, z=P.GR-foot/TILE;
    PLN.up=!!input.up;
    /* running or leaping past a scarf he goes on past it: he takes hold when he means to (up), or comes to it slowly */
    if(!player.onVine && !input.up && Math.abs(player.vx)>150) player.vineLock=Math.max(player.vineLock, 0.05);
    /* long climbs up the seats: he goes up (and down) them quicker than a vine, stopped by anything over him */
    if(player.onVine && !entry && PLN.vy0!=null){ const d=player.y-PLN.vy0; if(Math.abs(d)>0.2 && Math.abs(d)<8){ const ny=player.y+Math.sign(d)*150*dt, c=Math.floor(cx/TILE), r=Math.floor((d<0 ? ny : ny+player.h)/TILE); if(grid[r] && grid[r][c]!=="#" && (d<0 || grid[r][c]==="|")) { player.y=ny; player.handY=player.y+player.h*0.5; } } }
    PLN.vy0=player.onVine ? player.y : null;
    /* the strap off the very first seat, by the window: up over the front of the cushion */
    if(player.onVine && !entry && PLN.up && PLN.b0 && z>P.cush-3.3){ player.onVine=false; player.vineLock=0.6; player.grounded=false; player.cuttable=false; player.vx=0; player.vy=-690; PLN.vy0=null; PLN.b0t=0; }
    /* at the end of a climb he swings himself up onto what is there */
    if(player.onVine && !entry && PLN.up){ const seat=z>P.top-2.5, belt=!seat && z>P.arm-2.2 && x<P.B[2]+P.BW+2 && P.belts.some(b=>Math.abs(x-b-0.5)<1.2);
      if(seat || belt){ player.onVine=false; player.vineLock=0.5; player.grounded=false; player.cuttable=false; player.vy=seat ? -610 : -560; if(belt){ const b=P.belts.find(b=>Math.abs(x-b-0.5)<1.2), sd=P.B.includes(b+1) ? 1 : -1; player.vx=sd*190; player.dir=sd; PLN.swing=0.32; PLN.sd=sd; } else player.vx=0; PLN.vy0=null; } }
    if(PLN.swing>0){ PLN.swing-=dt; player.vx=PLN.sd*190; }
    if(window.POSTFX && window.POSTFX.plane){ const Q=window.POSTFX.plane, w=x>P.split; if(PLN.fxW!==w){ PLN.fxW=w; Object.assign(Q, w ? { exp:0.93, con:1.12, sat:1.12, bloom:0.05, thr:0.97, vig:0.28 } : { exp:1.03, con:1.09, sat:1.07, bloom:0.26, thr:0.80, vig:0.42 }); } }
    PLN.wing = x>P.split; PLN.white=Math.max(0, PLN.white-dt*1.1); PLN.bump=Math.max(0, PLN.bump-dt);
    /* where his path lies in depth: on the seats' cushions; back against the seat to climb; on along the top */
    if(PLN.b0 && (z>P.cush+0.05 || player.grounded && z<1 || PLN.b0t>1.2)) PLN.b0=0; if(player.onVine && Math.abs(x-P.belt0-0.5)<1 && z<P.cush-0.5){ PLN.b0=1; PLN.b0t=0; } else PLN.b0t=(PLN.b0t||0)+dt;
    const want = PLN.wing ? 0 : PLN.b0 ? -9 : z>P.top-1.2 ? 5 : player.onVine && z>P.cush+0.4 ? 2.1 : z>P.top-6 ? 2.6 : 0;
    PLN.lane += (want-PLN.lane)*Math.min(1, dt*(player.onVine?7:9)); if(Math.abs(want-PLN.lane)<0.01) PLN.lane=want;
    window.__plMixAdd = PLN.lane/LEVELS[levelIdx].backD;
    /* the camera: a touch above; by the last seat it swings round to the window; out on the wing it looks down along it */
    if(PLN.wing){ PLN.yaw=0; PLN.pit=3.2; PLN.dz=0.45; } else { const k=Math.max(0, Math.min(1, (x-(P.B[2]+30))/12)), e=k*k*(3-2*k); PLN.yaw=-42*e; PLN.pit=8; PLN.dz=0.40-0.12*e; }
    /* ---- the bumpy air */
    if(!PLN.wing && !entry){ PLN.tw-=dt; if(PLN.tw<=0 && PLN.turb<=0){ PLN.turb=2.6; PLN.tw=11+Math.random()*5; PLN.pop=0; }
      if(PLN.turb>0){ PLN.turb-=dt; const q=2.6-PLN.turb, a=Math.sin(Math.PI*Math.min(1, q/2.6)); PLN.roll=a*0.055*Math.sin(q*3.4); cam.shake=Math.max(cam.shake||0, 0.55*a); PLN.amp=a;
        if(player.grounded){ player.vx += Math.sin(q*3.4)*a*900*dt; if(q>0.55+PLN.pop*0.75 && PLN.pop<2){ PLN.pop++; player.vy=-300; player.grounded=false; squashKick(8); } } }
      else { PLN.roll*=Math.max(0, 1-dt*5); PLN.amp=Math.max(0, (PLN.amp||0)-dt*2); } } else { PLN.roll=0; PLN.amp=0; }
    /* the loose things slide with the lean and spring home */
    { const f=PLN.roll*150-PLN.sl*26-PLN.slv*4.2; PLN.slv+=f*dt; PLN.sl=Math.max(-0.7, Math.min(0.7, PLN.sl+PLN.slv*dt)); }
    /* ---- feet from the row behind: a twitch, then in they come, rest, and go */
    for(const F of PLN.feet){ F.t+=dt; const u=F.t%F.per, s=(q)=>{ q=Math.max(0, Math.min(1, q)); return q*q*(3-2*q); };
      const out=s((u-0.9)/0.38)*(1-s((u-2.5)/0.8)); F.tw=(u<0.9 && u>0.25) ? Math.sin((u-0.25)*24)*(1-(u-0.25)/0.65) : 0; F.k=out; F.y=5.6-8.4*out+F.tw*0.35;
      if(!PLN.wing && !entry && z<2.9 && Math.abs(x-F.x)<2.0 && F.y<1.0 && F.y>-9 && player.invuln<=0 && !player.dead){ const sd=x<F.x?-1:1; hurt(); player.vx=sd*300; player.vy=-360; squashKick(-10); } }
    /* ---- the tiny portal on the window */
    if(!PLN.wing && !PLN.port && !entry && x>P.port[0]-1.7 && z>P.top-1.5 && z<P.top+6){ PLN.port=1; PLN.pt=0; PLN.px=player.x; PLN.py=player.y; try{ sfx("bubblePop",0,0.3); }catch(e){} }
    if(PLN.port===1){ PLN.pt+=dt; const k=Math.min(1, PLN.pt/0.55), e=k*k; player.vx=player.vy=0; player.x=PLN.px+(P.port[0]*TILE-player.w/2-PLN.px)*Math.min(1,k*1.5); player.y=PLN.py+((P.GR-P.port[1]-0.4)*TILE-PLN.py)*Math.min(1,k*1.5)-Math.sin(k*3.14)*10; PLN.white=Math.max(PLN.white, e*1.05); if(PLN.pt>0.62) plnArrive(); }
    if(PLN.port===2){ PLN.pt+=dt; if(PLN.pt>1) PLN.port=3; }
    if(!PLN.wing && PLN.port===3) PLN.port=0;
    /* ---- the wing: clouds come at him on the wind. Little ones he can hop; a big one swallows him for a moment and shoves him back */
    if(PLN.wing){ PLN.arrived+=dt; PLN.gustT-=dt;
      if(PLN.arrived>1.4 && PLN.gustT<=0 && PLN.cl.length<4){ const big=Math.random()<0.45, sx=Math.min(P.gate+14, x+15), top=plnTop(cx); const base=top!=null ? P.GR-top/TILE : z;
        PLN.cl.push({ x:sx, z:base+(big ? 1.6 : 0.9)+(Math.random()<0.25 ? 2.4 : 0), r:big ? 3.1 : 1.7, v:9.5+Math.random()*3.5, q:Math.floor(Math.random()*4), hit:false, a:0, big }); PLN.gustT=1.7+Math.random()*1.7; }
      for(const C of PLN.cl){ C.x-=C.v*dt; C.a=Math.min(1, C.a+dt*1.8); const g=plnTop(C.x*TILE); if(g!=null){ const w=P.GR-g/TILE+(C.big?1.6:0.9); if(C.z<w) C.z+=(w-C.z)*Math.min(1,dt*4); }
        const dx=(C.x-x)/(C.r*0.95), dy=(C.z-(z+0.7))/(C.r*0.62); if(!C.hit && dx*dx+dy*dy<1){ C.hit=true; PLN.push=C.big ? 0.55 : 0.28; PLN.pv=C.big ? 330 : 240; PLN.hits=(PLN.hits||0)+1; PLN.white=Math.max(PLN.white, C.big ? 0.85 : 0.35); if(player.rolling>0) endRoll(); squashKick(C.big?12:7); }
        if(C.hit) C.a=Math.max(0, C.a-dt*2.6); }
      PLN.cl=PLN.cl.filter(C=>C.x>x-22 && C.x>P.wte-14 && !(C.hit && C.a<=0));
      if(PLN.push>0){ PLN.push-=dt; player.vx=Math.min(player.vx, -PLN.pv*Math.min(1, PLN.push*4+0.25)); } } else PLN.cl.length=0;
    plnVeilSet(Math.min(1, PLN.white)); }; }
/* PLANE_END */
