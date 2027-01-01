/* CAROUSEL_BEGIN  (v1286, Eric: "Super improve carousel. Remove any Christmas element from it ... hand crafted wood. It's old and classic. Rework the game play too adding ants and scenarios that make sense with the movement")
   He is aboard the real thing. The deck carries him; the hall goes round. The animals rise and fall on their cranks, a wave running along the row: get on at the bottom, leap from a head at the top.
   An iron arm hangs in the hall, so it comes sweeping past: snatch the brass ring from it. Three rings and the machine gallops. Ants ride, nap, march and throw. */
const CR={ on:false, t:0, ph:0, sp:1, gal:0, hall:0, lane:0, ride:null, pf:0, an:[], arm:[], rings:0, fx:[], msg:0 }; window.CR=CR;
function CRY(){ const L=LEVELS[levelIdx]; return !!(L && L.three && L.theme==="carousel") && typeof CR_PARAMS!=="undefined"; }
const crKind=(n)=>n.split("_")[0];
function crOff(A){ const P=CR_PARAMS; return A.bob ? P.lift+P.amp*(1+CR.ga)*(1+Math.sin(CR.ph+A.ph)) : 0; }
/* the top of a figure at column c, tiles above the deck (null: not over it) */
function crTop(A, c){ if(A.k==="tub"){ const r=Math.abs(c-A.x)/2.55; return r>1 ? null : 3.1+0.36*Math.pow(1-Math.pow(r,3.2),0.5)-A.dip; } const I=(window.CR_AN||{})[A.kd]; if(!I) return null; const f=(c-A.x-I.x0)/I.dx, i=Math.floor(f); if(i<0 || i+1>=I.top.length) return null; const a=I.top[i], b=I.top[i+1]; if(a===null || b===null) return null; return a+(b-a)*(f-i)+A.off-A.dip; }
const crSeat=(A)=>{ const k=A.kd; return k==="dragon" ? [-4.6,-0.9] : k==="giraffe" ? [-2.7,-0.6] : k==="rooster" ? [-2.9,0.4] : [-3.3,-0.7]; };
{ const _items=themedItems; themedItems=function(L){ _items(L); const was=CR.on; CR.on=CRY(); CR.ga=0; if(was && !CR.on) window.__plMixAdd=0; if(!CR.on) return; const P=CR_PARAMS, G=P.GR; Object.assign(CR,{ t:0, ph:0, sp:1, gal:0, hall:0, lane:0, ride:null, pf:0, rings:0, fx:[], msg:0 });
    CR.an=P.row.map((k,i)=>({ i, k, kd:crKind(k), x:P.X0+P.DP*i, bob:k==="tub"||k==="giraffe" ? 0 : 1, ph:-i*1.9, off:0, dip:0, dv:0 })); for(const A of CR.an) A.off=crOff(A);
    CR.arm=[0,1,2,3].map(j=>({ j, x:0, has:1, t:0, sw:0, sv:0, rung:0 })); }; }
{ const _b=buildWorld; buildWorld=function(){ const r=_b.apply(this,arguments); if(CR.on){ const P=CR_PARAMS, G=P.GR;
    const at=(i,d)=>P.X0+P.DP*i+d;   /* beside which animal, how far along */
    for(const [x,ax,rg] of [[at(1,7),{k:"carry",load:"roll"},2.5],[at(2,8),{k:"kick",ball:"berry"}],[at(5,7),{k:"throw",ball:"seed",up:12}],[at(6,7),{k:"carry",load:"roll"},2.5],[at(7,4),{k:"nap"},1.2],[at(9,6),{k:"stomp"}],[at(10,4.5),{k:"kick",ball:"berry"}],[at(12,5),{k:"carry",load:"roll"},2.5],[at(13,4.5),{k:"throw",ball:"pea",up:12}],[at(15,3),{k:"stomp"}],[at(15,11),{k:"nap"},1.2]]) antxAdd(x,G,ax,rg);
    for(const [x,ax,rg] of [[at(4,6),{k:"nap"},3],[at(6,6.5),{k:"carry",load:"roll"},3],[at(9,6.5),{k:"throw",ball:"berry",up:12}],[at(12,6.5),{k:"nap"},3]]) antxAdd(x,G-P.HB,ax,rg).rwD=P.ld;
    for(const i of [3,6,10,14]){ const A=CR.an[i], q=crSeat(A), e=antxAdd(A.x+(q[0]+q[1])/2,G-9,{k:"nap"},0.8); e.rwD=P.ld+0.1; e.cr=A; } } return r; }; }
/* the riders: each stays on his mount, asleep till you land by him */
function crAnts(dt){ const P=CR_PARAMS; for(const e of enemies){ const A=e.cr; if(!A || e.ko || e.dead<0) continue; const q=crSeat(A), c=Math.max(A.x+q[0]+0.2,Math.min(A.x+q[1]-0.1,(e.x+e.w/2)/TILE)); e.x=c*TILE-e.w/2; const t=crTop(A,c); if(t!==null) e.y=(P.GR-t)*TILE-e.h+2; e.home=A.x*TILE+(q[0]+q[1])/2*TILE; } }
function crRing(a){ const P=CR_PARAMS; a.has=0; a.t=9; a.sv=7; CR.rings++; collected+=5; chain++; chainT=CHAIN_TIME; bestChain=Math.max(bestChain,chain); bonus+=5; pops.push({x:player.x+player.w/2, y:player.y-TILE, n:5, t:1.2}); sfx("chime"); sfx("spore"); try{ syncHUD(); }catch(e){} squashKick(-10); CR.fx.push({ x:(player.x+player.w/2)/TILE, h:P.ringH, d:P.ld, n:26 });
  if(CR.rings%3===0){ CR.gal=15; sfx("win"); cam.shake=Math.max(cam.shake||0,0.25); const px=player.x/TILE; for(const s of spores) if(!s.got && !s.hid && Math.abs(s.x/TILE-px)<16 && s.y<(P.GR-7)*TILE) s.crm=1; } }
{ const _tick=themedTick; themedTick=function(dt){ _tick(dt); if(!CR.on){ return; } if(state!=="play") return; const P=CR_PARAMS, G=P.GR, was=CR.ride; CR.t+=dt; CR.gal=Math.max(0,CR.gal-dt);
    const to=CR.gal>0 ? 2.1 : 1; CR.sp+=(to-CR.sp)*Math.min(1,dt*0.9); CR.ga+=((CR.gal>0 ? 0.22 : 0)-CR.ga)*Math.min(1,dt*0.9); CR.ph+=dt*6.28318/P.bob*CR.sp; CR.hall+=dt*P.DP*P.N/P.rev*CR.sp;
    for(const A of CR.an){ A.o0=A.off; A.off=crOff(A); A.dv+=(-A.dip*(A.k==="tub" ? 130 : 70)-A.dv*(A.k==="tub" ? 7 : 8))*dt; A.dip+=A.dv*dt; }
    const entry=typeof ENTRY!=="undefined" && ENTRY.on, free=player.plane===0 && !player.onVine && !player.dead && !entry && !(lasso && lasso.state==="attached"); let cx=player.x+player.w/2, foot=player.y+player.h, on=null, over=null, overT=null;
    for(const A of CR.an){ if(Math.abs(cx/TILE-A.x)>7) continue; const tp=crTop(A,cx/TILE); if(tp===null){ A.pt=null; continue; } over=A; overT=tp; const ty=(G-tp)*TILE; let ok=free && (was===A ? player.vy>=-40 && foot>ty-30 && foot<ty+40 : player.vy>=0 && CR.pf<=(A.pt==null ? ty : Math.max(A.pt,ty))+10 && foot>=ty-2 && foot<ty+46); A.pt=ty;
      if(ok && was===A && CR.px!=null && Math.abs(cx-CR.px)>0.01){ const s0=crTop(A,CR.px/TILE); if(s0!==null && tp-s0>Math.max(0.26,Math.abs(cx-CR.px)/TILE*1.7)){ player.x+=CR.px-cx; cx=CR.px; player.vx=0; over=A; overT=crTop(A,cx/TILE); } }
      if(!ok) continue; const y=(G-crTop(A,cx/TILE))*TILE;
      if(A.k==="tub"){ A.dv+=9; player.y=y-player.h; player.vy=-Math.sqrt(2*GRAV*gK()*(input.jumpHeld||player.buffer>0 ? 9.6 : 7.4)*TILE); player.grounded=false; player.coyote=0; player.cuttable=false; player.launched=false; squashKick(-16); sfx("boing"); CR.fx.push({ x:cx/TILE, h:3.5, d:P.ld, n:8 }); foot=player.y+player.h; break; }
      if(was!==A){ A.dv+=1.2+Math.max(0,player.vy)*0.004; squashKick(-6); sfx("knock",0.05,0.1); CR.fx.push({ x:cx/TILE, h:crTop(A,cx/TILE), d:P.ld-0.6, n:5 }); }
      player.y=y-player.h; player.vy=0; player.grounded=true; player.launched=false; player.coyote=Math.max(player.coyote||0,COYOTE); foot=y; on=A; break; }
    if(!on && was && player.vy<-250 && !CR.flung){ const up=was.bob ? Math.max(0,Math.cos(CR.ph+was.ph)) : 0.4; CR.flung=1; was.dv-=3; if(cx/TILE>was.x+0.6 || cx/TILE<was.x-2.9){ player.vy*=1.05+0.11*up; CR.fl=0.9; } } if(on || player.grounded) CR.flung=0;
    if(CR.fl>0){ CR.fl-=dt; if(!player.grounded && (input.right||input.left)) player.x+=(input.right ? 1 : -1)*TILE*1.5*dt; else CR.fl=0; }      /* leaving a moving back carries a little of its swing */
    CR.ride=on; CR.px=on ? cx : null;
    /* how far back he is: in front of the animals on the deck, over their backs up there, on the beams too */
    const h=G-foot/TILE; let back=player.onVine || on || h>P.HB-1.2 ? 1 : 0; if(!back && !player.grounded){ if(over) back=h>overT-0.25 ? 1 : 0; else back=h>5.2 ? 1 : 0; if(CR.lane>P.ld*0.6 && h>4.2 && !over) back=1; } if(player.dead || entry) back=0; if(player.grounded && !on && h<4.5) back=0;
    CR.lane+=(back*P.ld-CR.lane)*Math.min(1,dt*(back ? 15 : 11)); if(Math.abs(back*P.ld-CR.lane)<0.01) CR.lane=back*P.ld; window.__plMixAdd=CR.lane/LEVELS[levelIdx].backD;
    crAnts(dt);
    /* the arms come by */
    const L=P.DP*P.N, px=cx/TILE; for(const a of CR.arm){ let x=((a.j*L/4+P.X0+20-CR.hall)%L+L)%L; while(x<px-L/2) x+=L; while(x>px+L/2) x-=L; a.x=x; a.sv+=(-a.sw*60-a.sv*1.6)*dt; a.sw+=a.sv*dt; if(!a.has){ a.t-=dt; if(a.t<=0){ a.has=1; a.sv=3; } }
      const dx=x-px; if(dx<15 && dx>0 && !a.rung && a.has){ a.rung=1; if(h>2) sfx("chime",0.35,0.1); a.sv+=2; } if(dx<-6 || dx>20) a.rung=0;
      if(a.has && !entry && !player.dead && Math.abs(dx)<1.35 && Math.abs(h+0.8-P.ringH)<1.55) crRing(a); }
    for(const s of spores) if(s.crm && !s.got){ const dx=cx-s.x, dy=player.y+player.h/2-s.y, d=Math.hypot(dx,dy)||1, v=Math.min(d,dt*520); s.x+=dx/d*v; s.y+=dy/d*v; }
    CR.pf=player.y+player.h; }; }
{ const _ls=window.__liveSurf; window.__liveSurf=function(cx, footY){ let b=_ls ? _ls(cx, footY) : null; if(!CR.on || player.plane!==0) return b; for(const A of CR.an){ if(A.k==="tub" || Math.abs(cx/TILE-A.x)>7) continue; const t=crTop(A,cx/TILE); if(t===null) continue; const y=(CR_PARAMS.GR-t)*TILE; if(y>=footY-8 && (b===null || y<b)) b=y; } return b; }; }
{ const _cf=window.__camFocus; window.__camFocus=function(){ const r=_cf ? _cf() : null; if(r && r.k>0) return r; if(!CR.on || state!=="play") return r; const hx=player.x+player.w/2, hy=player.y+player.h/2; return { x:hx, y:hy, z:0.80, k:0, zk:(typeof ENTRY!=="undefined" && ENTRY.on) ? 0 : 1, free:false }; }; }
/* CAROUSEL_END */
