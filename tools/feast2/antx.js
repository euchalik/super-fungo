/* ANTX_BEGIN  (v1272, Eric: "Add ant guys. Both in flower and out. They don't have to just throw stuff they can have other interactions we can reuse")
   The ant's other habits, for any level: put one down with antxAdd(x, row, {k:...}).
   carry  marches his stretch with something over his head. It is solid: ride on it. Roll into him and he drops it.
   stomp  jumps up and down on whatever he is standing on. Be on it when he lands and it throws you high.
   kick   has something round at his feet; when he sees you he takes a run-up and kicks it at you. It knocks you back.
   throw  the same, overarm, from higher up.
   nap    asleep. Walk past; run or land near him and he wakes up angry (from there he is the ordinary ant).
   One bop sits him down in stars, the second sends him off, as always. */
const ANTX={ balls:[], LEN:{ stomp:34/25, kick:40/25, shot:62/25, miss:38/25 }, REL:{ kick:0.62, shot:0.785 }, R:{ berry:0.50, pea:0.36, seed:0.36, roll:0.6 }, TOP:{ roll:1.14, petal:0.46 }, HW:{ roll:0.95, petal:1.6 }, HEAD:1.60 };
window.ANTX=ANTX;
function antxAdd(x, row, ax, rg){ const e={ x:x*TILE-18, y:row*TILE-50, w:36, h:50, vx:0, dead:0, plane:0, bd:"ant", duo:1, rg:(rg||0)*TILE, rwD:0, ax, sd:-1, ds:ax.k==="nap" ? "nap" : ax.k==="carry" ? "carry" : "idle", stT:0, hp:2, home:x*TILE }; enemies=enemies.filter(q=>q.bd==="ant" || !(Math.abs((q.x+q.w/2)/TILE-x)<4.5 && Math.abs((q.y+q.h)/TILE-row)<2)); enemies.push(e); return e; }
const ANTX_AT={ vase:[ [92,68,{k:"carry",load:"petal"},3.0], [66.4,67,{k:"stomp"}], [57,57,{k:"kick",ball:"seed"}], [94.2,57,{k:"nap"},2.4], [83,50,{k:"carry",load:"petal"},4.2], [77.3,40,{k:"throw",ball:"seed",up:12}],
  [41.4,112,{k:"throw",ball:"berry",up:9}], [112.6,112,{k:"throw",ball:"pea",up:9}], [180.6,112,{k:"nap"},1], [204.3,112,{k:"carry",load:"roll"},2.2], [98.4,112,{k:"kick",ball:"berry"}] ] };
function antxPlace(){ ANTX.balls=[]; const L=LEVELS[levelIdx]; for(const q of ANTX_AT[(L&&L.theme)||""]||[]) { let x=q[0]; if(q[2].k!=="carry"){ const y=q[1]*TILE, S=spores.filter(s=>s.plane===0 && !s.hid && s.y<y+8 && s.y>y-3.4*TILE); let b=-1; for(let d=-1.2;d<=1.21;d+=0.2){ const m=Math.min(3,...S.map(s=>Math.abs(s.x/TILE-q[0]-d)))-Math.abs(d)*0.08; if(m>b){ b=m; x=q[0]+d; } } } antxAdd(x,q[1],Object.assign({},q[2]),q[3]); } }   /* standing ones keep clear of the crystals */
function antxBall(e, k, vx, vy, y0){ const b={ id:(ANTX.id=(ANTX.id||0)+1), k, r:ANTX.R[k]*TILE, x:e.x+e.w/2+e.sd*0.75*TILE, y:y0, vx, vy, rot:0, t:0, by:e, pop:0 }; ANTX.balls.push(b); if(ANTX.balls.length>14) ANTX.balls.shift(); e.shot=b; return b; }
function antxTick(e, dt){ const A=e.ax, cx=e.x+e.w/2, foot=e.y+e.h, px=player.x+player.w/2, pf=player.y+player.h, dx=px-cx, ad=Math.abs(dx)/TILE, dy=(pf-foot)/TILE, S=player.plane===0 && !player.dead, go=(s)=>{ e.pds=e.ds; e.ds=s; e.stT=0; }; e.stT+=dt; e.cool=Math.max(0,(e.cool||0)-dt); const thr=S && (player.rolling>0 || player.launched) && ad<4;
  if(e.ds==="dazed"){ e.vx=0; if(A.k==="carry" && !A.lost){ A.lost=1; const b=antxBall(e, A.load==="roll" ? "roll" : "petal", -e.sd*120, -260, foot-2.0*TILE); b.r=(ANTX.R[A.load]||0.3)*TILE; e.shot=null; } if(e.stT>2.1){ if(A.k==="nap"){ e.ax=null; go("spot"); return; } go("idle"); e.cool=0.8; } }
  else if(e.ds==="spot"){ e.vx=0; if(e.stT>1.06){ go("idle"); e.cool=0.05; } }
  else if(e.ds==="laugh"){ if(e.stT>1.9) go("idle"); }
  else if(e.ds==="miss"){ if(e.stT>ANTX.LEN.miss) go("idle"); }
  else if(A.k==="carry"){
    if(A.lost){ e.vx=0; if(e.ds!=="idle") go("idle"); else if(e.stT>2.6){ A.lost=0; A.up=0; go("hold"); } }
    else { A.up=Math.min(1,(A.up==null ? 1 : A.up)+dt*2.2); if(e.ds==="hold"){ e.vx=0; if(e.stT>1.3 && A.up>=1) go("carry"); } else { if(e.ds!=="carry") go("carry"); if((cx-e.home)*e.sd>e.rg){ e.sd=-e.sd; go("hold"); e.vx=0; } else { if(e.vx===0 && e.stT>0.4){ e.sd=-e.sd; } e.vx=e.sd*(A.on ? 40 : 54); } }
      /* the load: a step you can ride */
      const hw=ANTX.HW[A.load]*TILE, bob=A.on ? 3 : 0, top=foot-(ANTX.HEAD+ANTX.TOP[A.load])*TILE+bob, was=A.on; A.on=0; const mv=A.px==null ? 0 : e.x-A.px; if(S && A.up>0.9 && !player.onVine && player.vy>=0 && Math.abs(dx)<hw+player.w*0.3 && pf>top-8 && pf<top+13+player.vy*dt*1.6){ if(!was){ squashKick(-5); e.sq=0.6; if(typeof sfx==="function") sfx("land"); } player.y=top-player.h; player.vy=0; player.grounded=true; player.launched=false; player.coyote=Math.max(player.coyote||0, COYOTE); player.x+=Math.max(-8,Math.min(8,mv)); A.on=1; } }
    A.px=e.x; }
  else if(A.k==="stomp"){ e.vx=0; const D=ANTX.LEN.stomp; if(e.ds==="stomp"){ const u=e.stT/D; if(!A.hit && u>=0.555){ A.hit=1; e.sq=1; const G=window.__bqT; if(G && G.plats) for(const F of G.plats) if(F.p && Math.abs(F.p.r-foot/TILE)<0.5 && cx/TILE>F.x0-0.5 && cx/TILE<F.x1+0.5) F.v-=5.5; if(ad<14) bdS(e,"bounce",-0.1,0.05);
          if(S && player.grounded && ad<(A.reach||4.5) && Math.abs(dy)<0.6){ player.vy=-(player.buffer>0 || input.jumpHeld ? 1060 : 900); player.grounded=false; player.coyote=0; player.cuttable=false; player.y-=3; squashKick(14); sfx("boing"); A.got=1; } }
        if(u>=1){ if(A.got){ A.got=0; go("laugh"); } else { go("stomp"); } A.hit=0; } }
    else if(S && ad<13 && Math.abs(dy)<10){ if(e.stT>0.35){ A.hit=0; go("stomp"); } } if(ad>0.6) e.sd=Math.sign(dx)||e.sd; }
  else if(A.k==="kick" || A.k==="throw"){ e.vx=0; const how=A.k==="kick" ? "kick" : "shot", D=ANTX.LEN[how], far=A.far||(A.k==="kick" ? 11 : 10); if(ad>0.8 && !(e.ds===how && e.stT/D>0.5)) e.sd=Math.sign(dx)||e.sd;
    if(e.ds===how){ const u=e.stT/D; A.hold=u<ANTX.REL[how] && u>(how==="shot" ? 0.17 : 0) ? 1 : 0; if(!A.out && u>=ANTX.REL[how]){ A.out=1; if(how==="kick") antxBall(e, A.ball, e.sd*330, -230, foot-ANTX.R[A.ball]*TILE-2); else { const tx=px+Math.max(-150,Math.min(150,player.vx))*0.5, y0=foot-2.2*TILE, d=Math.max(2.2*TILE,Math.min(far*TILE,Math.abs(tx-cx))), tf=0.60+0.05*d/TILE; antxBall(e, A.ball, e.sd*d/tf, (pf-ANTX.R[A.ball]*TILE-y0)/tf-0.5*1700*tf, y0); } bdS(e,"woosh",0.1,0.1); } if(u>=1){ A.out=0; go("idle"); e.cool=1.1; A.wait=1; } }
    else { if(e.ds!=="idle") go("idle"); A.hold=A.k==="kick" && e.cool<=0.5 ? 1 : 0; const b=e.shot; if(b && b.got){ e.shot=null; go("laugh"); } else if(b && (b.pop || b.t>2.2)){ const m=!b.byHim; e.shot=null; if(m && ad<far && Math.random()<0.5) go("miss"); }
      else if(!b && S && ad<far && ad>2.2 && e.cool<=0 && Math.abs(dy)<(A.up||4)){ if(!A.met){ A.met=1; go("spot"); bdS(e,"hedgeHuff",0,0.3); } else { A.out=0; go(how); } } } }
  else if(A.k==="nap"){ e.vx=0; if(e.ds!=="nap") go("nap"); const loud=S && ad<5.5 && Math.abs(dy)<3 && (Math.abs(player.vx)>150 || player.rolling>0 || (player.grounded && !A.wasG && ad<4)); A.wasG=player.grounded; if(loud){ e.ax=null; e.sd=Math.sign(dx)||e.sd; e.cool=0; go("spot"); bdS(e,"hedgeHuff",0.1,0.3); return; } }
  e.ex= e.ds==="dazed" ? (e.stT<0.5 ? "Wince" : "Sleepy") : e.ds==="nap" ? "Blink" : thr ? "Scared" : e.ds==="carry" || e.ds==="hold" ? (A.on ? "Wince" : "Smug") : e.ds==="stomp" ? (e.stT/ANTX.LEN.stomp<0.5 ? "Excited" : "Joy") : e.ds==="kick" || e.ds==="shot" ? (e.stT<0.5 ? "Smug" : "Angry") : e.ds==="laugh" ? "Joy" : e.ds==="miss" ? "Angry" : e.ds==="spot" ? "Surprised" : "Curious";
  if(e.ds==="dazed"){ e.lx=Math.cos(e.stT*7); e.ly=Math.sin(e.stT*7)*0.8; } else if(S && ad<14 && e.ds!=="nap"){ e.lx=0.5; e.ly=Math.max(-0.8,Math.min(0.8,-dy/4)); } else { e.lx=Math.sin(e.bdT*1.1)*0.6; e.ly=0; } }
/* the things in the air and on the floor: they fall, bounce, roll, and knock him back (no heart lost); rolled into, they burst */
{ const _t=themedTick; themedTick=function(dt){ _t(dt); if(!ANTX.balls.length || state!=="play") return; const cx=player.x+player.w/2, cy=player.y+player.h/2, rolly=player.rolling>0 || player.launched; ANTX.cool=Math.max(0,(ANTX.cool||0)-dt);
    for(const b of ANTX.balls){ b.t+=dt; if(b.pop){ b.pop+=dt; continue; } const px=b.x, py=b.y; b.vy=Math.min(950,b.vy+1700*dt); b.x+=b.vx*dt; b.y+=b.vy*dt; b.rot+=b.vx*dt/b.r; const c=Math.floor(b.x/TILE), r0=Math.floor((py+b.r)/TILE), r1=Math.floor((b.y+b.r)/TILE); b.gr=0;
      if(b.vy>0) for(let r=Math.max(0,r0);r<=r1;r++){ const T=tileOn(0,c,r); if((T==="#"||T==="=") && py+b.r<=r*TILE+3){ b.y=r*TILE-b.r; b.gr=1; if(b.vy>260){ b.vy*=-0.38; b.vx*=0.86; b.sq=1; } else b.vy=0; break; } }
      const ws=Math.floor((b.x+Math.sign(b.vx)*b.r)/TILE), wr=Math.floor(b.y/TILE); if(tileOn(0,ws,wr)==="#"){ b.x=px; b.vx*=-0.45; } if(b.gr) b.vx*=1-0.42*dt; b.sq=Math.max(0,(b.sq||0)-dt*5);
      if(player.plane===0 && !(player.shiftT>0) && b.t>0.08){ const d=Math.hypot(b.x-cx,(b.y-cy)*0.85); if(rolly && d<b.r+0.95*TILE){ b.pop=0.001; b.byHim=1; sfx("rollKill"); } else if(d<b.r+0.42*TILE && ANTX.cool<=0 && (player.invuln||0)<=0 && Math.abs(b.vx)+Math.abs(b.vy)>70){ b.got=1; ANTX.cool=1.1; player.vx=(Math.sign(b.vx)||1)*250; player.vy=-280; player.grounded=false; player.onVine=false; squashKick(-10); sfx("tumble"); b.vx*=-0.35; b.vy=-260; } }
      if(b.t>5.5 || b.y>H*TILE+200) b.pop=0.001; }
    ANTX.balls=ANTX.balls.filter(b=>b.pop<0.7); }; }
/* ANTX_END */
