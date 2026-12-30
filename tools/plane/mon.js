/* ---------- (v1252, Eric: "I want to create a boss battle with the feet. Do the title thing and the roar 'Inconsiderate Monica!' Jump on each foot 3 times and then she put her
   shoes back on and you get enough orbs" / "An entrance too, so maybe it's blocked by a suitcase and then bursts out of the way") Under the last seat a carry-on stands across his way.
   He walks up; something thumps behind it; a bare foot kicks it out past the camera, the other slams down, she roars, her name tears across the picture. Then her feet take
   turns: one hangs over him and stamps, or sweeps along the floor. While it rests on the carpet its toes are there to be jumped on, three times each. Beaten, she steps
   back into her red flats and the orbs he still needs for the window burst out. ---------- */
const MON_A={ x0:148.5, x1:160.4, r0:150.3, r1:157.8, gap:4.5, cx:151, cw:2.35, trig:145.6 };
function monInit(){ const F=PLN.feet.find(f=>f.i===5); F.mon=true; F.solid=0; F.k=0; PLN.mon={ F, st:"wait", t:0, cut:0, q:0, title:0, n:0, a:0, ph:"", pt:0, sh:0, orbs:[], rel:0,
    cs:{x:MON_A.cx,y:0.2,z:0,rx:0,ry:0,rz:0,vx:0,vy:0,vz:0,on:true},
    f:[0,1].map(s=>({ s, sd:s ? -F.sd : F.sd, x:s ? 156.6 : 151.4, y:7.4, lf:0, phi:0, tau:0, pv:1, mx:0, hp:3, hot:0, fl:0, shoe:false, sx:s ? 156.4 : 152.0, sy:-1.2, sk:0 })) };
  for(let k=0;k<60;k++){ const s={x:0, y:-99999, got:false, ph:k, plane:0, hid:true, mon:true}; spores.push(s); PLN.mon.orbs.push(s); } }
function monSfx(){ try{ rexSfx(); }catch(e){} if(typeof SFX==="undefined" || SFX.monOw) return;
  SFX.monOw=(c,d,t)=>{ const o=c.createOscillator(), g=c.createGain(), f1=c.createBiquadFilter(), f2=c.createBiquadFilter(), v=c.createOscillator(), vg=c.createGain(); o.type="sawtooth"; o.frequency.setValueAtTime(330,t); o.frequency.linearRampToValueAtTime(620,t+0.09); o.frequency.exponentialRampToValueAtTime(260,t+0.62);
    v.frequency.value=7; vg.gain.value=14; v.connect(vg); vg.connect(o.frequency); f1.type=f2.type="bandpass"; f1.Q.value=5; f2.Q.value=7; f1.frequency.setValueAtTime(880,t); f1.frequency.linearRampToValueAtTime(420,t+0.5); f2.frequency.setValueAtTime(1400,t); f2.frequency.linearRampToValueAtTime(820,t+0.5);
    g.gain.setValueAtTime(0.0001,t); g.gain.linearRampToValueAtTime(0.9,t+0.04); g.gain.setValueAtTime(0.8,t+0.3); g.gain.exponentialRampToValueAtTime(0.0004,t+0.66); o.connect(f1); o.connect(f2); f1.connect(g); f2.connect(g); g.connect(d); o.start(t); v.start(t); o.stop(t+0.7); v.stop(t+0.7); };
  SFX.monScreech=(c,d,t)=>{ for(const [a,b,q] of [[520,760,0.10],[790,1130,0.07]]){ const o=c.createOscillator(), g=c.createGain(), l=c.createOscillator(), lg=c.createGain(); o.type="sawtooth"; o.frequency.setValueAtTime(a,t+0.1); o.frequency.linearRampToValueAtTime(b,t+0.5); o.frequency.exponentialRampToValueAtTime(a*0.6,t+2.1); l.frequency.value=31; lg.gain.value=60; l.connect(lg); lg.connect(o.frequency);
      g.gain.setValueAtTime(0.0001,t+0.1); g.gain.linearRampToValueAtTime(q,t+0.35); g.gain.exponentialRampToValueAtTime(0.0004,t+2.1); o.connect(g); g.connect(d); o.start(t+0.1); l.start(t+0.1); o.stop(t+2.2); l.stop(t+2.2); } };
  SFX.monPlop=(c,d,t)=>{ sOsc(c,d,t,"sine",190,0.55,0.003,0.16,{to:80}); sNoise(c,d,t,"bandpass",1500,1.4,0.28,0.002,0.07); }; }
/* the orbs he needs at the little portal on the window: what the last gate asks, less what still lies out on the wing */
function plnNeed(){ if(!PLN.on || !PORTAL.on) return 0; const sp=PLANE_PARAMS.split*TILE; let out=0; for(const s of spores) if(!s.got && !s.hid && s.plane===0 && s.x>sp) out++; return Math.max(1, PORTAL.need-out); }
function plnLocked(){ return PLN.on && !PLN.wing && collected<plnNeed(); }
function monTop(f, x, z0){ const T=PLANE_PARAMS.shoe[5], u=(x-f.x)*f.sd, back=-f.y; if(back<0 || Math.abs(u-0.3)>2.6) return null; const k=Math.min(6, Math.floor(back/0.5)); let h=0; for(let i=0;i<21;i++){ const v=T[k][i]; if(v>0) h=Math.max(h, v-1.6*Math.max(0, Math.abs(u-(-1.6+0.2*i))-0.35)); } return h>0.04 ? h+f.lf : null; }
/* the kicked case: straight out from under the seat first, and only in the open does it rise and tumble */
function monFly(cs, dt){ cs.y+=cs.vy*dt; if(cs.y>-6.4){ cs.z=cs.rz=cs.rx=0; return; } cs.x+=cs.vx*dt; cs.z+=cs.vz*dt; cs.vz-=30*dt; cs.rx-=6.2*dt; cs.rz-=3.4*dt; cs.ry+=2.2*dt; }
function monTick(dt, x, z, entry){ const M=PLN.mon, A=MON_A; if(!M || PLN.wing) return; const E=(a,b,t)=>{ const q=Math.max(0,Math.min(1,(t-a)/(b-a))); return q*q*(3-2*q); }, go=(s)=>{ M.st=s; M.t=0; }, f=M.f, low=z<11;
  M.t+=dt; M.sh=Math.max(0,M.sh-dt); if(M.title>0) M.title+=dt; for(const g of f){ g.fl=Math.max(0,g.fl-dt*2.2); g.sk=Math.max(0,g.sk-dt*4); }
  const ease=(g,k,o)=>{ for(const n in o) g[n]+=(o[n]-g[n])*Math.min(1,dt*k); };
  const thud=(g,s)=>{ PLN.pf.push({x:g.x, t:0}); sfx("stomp",0,0.1); cam.shake=Math.max(cam.shake||0, s); };
  const home=(g,k)=>{ const w=PLN.t*3+g.s*2; ease(g,k,{ x:g.s ? 157.0 : 151.4, y:g.hp>0 ? 3.6 : 4.8, lf:0, mx:0, phi:0, tau:g.hp>0 ? 7*Math.max(0,Math.sin(w*2.1)) : -5-4*Math.sin(w*3) }); g.pv=1; };
  const cs=M.cs;
  if(cs.on && M.st!=="burst"){ if(x>A.cx-A.cw-0.55 && low && x<A.cx+3){ player.x=(A.cx-A.cw-0.55)*TILE-player.w/2; if(player.vx>0) player.vx=0; } }
  if(M.st==="wait"){ monSfx(); for(const g of f){ g.x=g.s ? 155.2 : 151.2; g.y=7.4; g.lf=0; } f[0].hid=f[1].hid=true; cs.rz=cs.z=0; if(low && x>A.trig && !player.dead && !entry && !player.onVine){ go("thump"); M.n=0; } }
  else if(M.st==="thump"){ M.cut=1; const T=[0.55,1.15,1.6]; if(M.n<3 && M.t>T[M.n]){ M.n++; sfx("stomp",0,0.1); cam.shake=Math.max(cam.shake||0,0.16+0.08*M.n); PLN.pf.push({x:A.cx-1.4,t:0.15}); }
    cs.z=0; cs.rz=0; T.forEach((q,i)=>{ const u=(M.t-q)/0.42; if(u>0 && u<1){ cs.z=(0.12+0.09*i)*Math.sin(Math.PI*u); cs.rz=(i%2?1:-1)*(0.03+0.02*i)*Math.sin(Math.PI*u*2)*(1-u*0.4); } });
    { const g=f[0], b=E(1.6,2.05,M.t); g.x=151.2; g.y=7.4+0.8*b; g.lf=1.6*b; g.phi=22*b; g.mx=b; g.pv=0; } if(M.t>2.1){ go("burst"); M.n=0; } }
  else if(M.st==="burst"){ const g=f[0]; g.hid=false; const k=Math.min(1,M.t/0.12), h=E(0.55,0.95,M.t); g.y=6.2+(-2.0-6.2)*k*k+1.0*h; g.lf=(1.2+1.8*k)*(1-h); g.phi=22-44*k+22*h; g.pv=h>0.5 ? 2 : 0; g.mx=1-h; g.tau=-14*k*(1-h);
    if(M.t>0.07 && !M.n){ M.n=1; Object.assign(cs,{vx:7.5,vy:-31,vz:15}); sfx("rexBurst"); sfx("woosh"); cam.shake=Math.max(cam.shake||0,1.1); for(const q of [-2,0,2]) PLN.pf.push({x:A.cx+q,t:0}); }
    if(M.n){ monFly(cs,dt); if(cs.y<-75 || M.t>2.6) cs.on=false; }
    if(M.n===1 && M.t>0.92){ M.n=2; thud(g,0.6); g.lf=0; }
    { const r=f[1], o=E(0.75,1.25,M.t), d=Math.max(0,Math.min(1,(M.t-1.38)/0.11)); r.x=156.4; r.y=6.0-7.2*o; r.lf=(5.5-1.7*o)*(1-d*d); r.hid=M.t<0.75; r.phi=-14*o*(1-d); r.tau=-9*o*(1-d); r.pv=2; r.mx=1-d; if(d>=1 && M.n===2){ M.n=3; thud(r,1.0); } }
    if(M.t>1.75){ go("roar"); M.n=0; M.title=0.001; sfx("rexRoar",{len:2.3}); sfx("monScreech"); } }
  else if(M.st==="roar"){ if(cs.on){ monFly(cs,dt); if(cs.y<-75 || M.t>1) cs.on=false; }
    const k=E(0.1,0.4,M.t)*(1-E(2.0,2.4,M.t)); for(const g of f){ g.y=-1.0; g.lf=0; g.mx=0; g.pv=2; g.phi=-(13+3*Math.sin(M.t*41+g.s))*k; g.tau=-(13+5*Math.sin(M.t*37+g.s*2))*k; } if(M.t>0.4 && M.t<2.1) cam.shake=Math.max(cam.shake||0,0.4);
    if(M.t>2.6 || (M.again && M.t>1.1)){ go("fight"); M.cut=0; M.ph="gap"; M.pt=0; M.n=0; checkpoint={ x:(A.x0+0.6)*TILE, y:player.y, plane:0 }; } }
  else if(M.st==="fight"){
    if(player.dead){ M.st="again"; M.t=0; return; }
    if(low){ const lo=A.x0*TILE, hi=A.x1*TILE-player.w; if(player.x<lo){ player.x=Math.min(lo, player.x+9*TILE*dt); if(player.vx<0) player.vx=0; } if(player.x>hi){ player.x=hi; if(player.vx>0) player.vx=0; } }
    M.pt+=dt; const tot=f[0].hp+f[1].hp, sp=1+0.09*(6-tot), g=f[M.a], o=f[1-M.a], nx=(ph)=>{ M.ph=ph; M.pt=0; }; const lo=M.a ? A.r0+A.gap : A.r0, hi=M.a ? A.r1 : A.r1-A.gap; let hit=0;
    if(!(M.kind==="tantrum" && (M.ph==="lift" || M.ph==="slam") && o.hp>0)) home(o, 5);
    if(M.ph==="gap"){ home(g,6); if(M.pt>(M.n?0.45:0.9)/sp){ const al=f.filter(q=>q.hp>0); M.n++; if(al.length===2){ M.a=x<154.2 ? 0 : 1; if(M.la===M.a && M.lc>=2){ M.a=1-M.a; } M.lc=M.la===M.a ? (M.lc||1)+1 : 1; M.la=M.a; } else M.a=al[0].s; M.kind=M.n%3===0 ? "tantrum" : "stomp"; nx("lift"); } }
    else if(M.kind==="stomp"){
      if(M.ph==="lift"){ const k=E(0,0.5/sp,M.pt); ease(g,9,{x:Math.max(lo,Math.min(hi,x)), y:-1.2, lf:3.7, phi:-13, tau:-9}); g.pv=2; g.mx=k; if(M.pt>0.55/sp) nx("hang"); }
      else if(M.ph==="hang"){ const T=0.85/sp; if(M.pt<T-0.22) ease(g,5.5*sp,{x:Math.max(lo,Math.min(hi,x))}); ease(g,9,{y:-1.2, lf:3.7+0.5*E(T-0.22,T,M.pt), phi:-13-6*E(T-0.22,T,M.pt), tau:-9}); g.mx=1; if(M.pt>T){ nx("slam"); g.l0=g.lf; } }
      else if(M.ph==="slam"){ const k=Math.min(1,M.pt/0.13); g.lf=(g.l0||4)*(1-k*k); g.phi=-16*(1-k); g.tau=-9*(1-k); g.mx=1-k; if(Math.abs(x-g.x)<1.9 && z<g.lf+1.0 && z+player.h/TILE>g.lf) hit=x<g.x?-1:1; if(k>=1){ thud(g,0.7); nx("down"); } }
      else if(M.ph==="down"){ g.lf=0; g.phi=0; g.mx=0; g.pv=1; g.tau=-4*Math.max(0,Math.sin(M.pt*9)); if(M.pt>1.9/Math.sqrt(sp)) nx("gap"); } }
    else {      /* (v1253) the tantrum: both feet stamp by turns, left, right, left, right, faster and faster; the floor between them is the safe place. The last one down stays down. (It was a sweep across the floor, but one leg cannot pass through the other) */
      if(M.ph==="lift"){ for(const q of f) if(q.hp>0){ ease(q,8,{x:q.s ? 156.9 : 151.3, y:-1.2, lf:0.7, phi:-6*Math.abs(Math.sin(M.pt*26)), tau:-9}); q.pv=2; q.mx=0; } if(M.pt>0.75/sp){ nx("slam"); M.k=0; for(const q of f) q.dn=true; } }
      else if(M.ph==="slam"){ const T=0.36/Math.sqrt(sp), n=Math.floor(M.pt/T); for(const q of f){ if(q.hp<=0) continue; const u=(M.pt/T-(q.s===M.a ? 0 : 1))/2, w=u-Math.floor(u), up=u<0 ? 0 : w<0.5 ? Math.sin(Math.PI*w*2) : 0; q.x+=((q.s ? 156.9 : 151.3)-q.x)*Math.min(1,dt*9); q.y=-1.2; q.lf=2.5*up; q.phi=-9*up; q.tau=-8*up; q.pv=2; q.mx=0.6*up;
          if(up>0.15) q.dn=false; if(u>=0 && w<0.5 && w>0.27 && Math.abs(x-q.x)<1.85 && z<q.lf+0.9 && z+player.h/TILE>q.lf) hit=x<q.x?-1:1; if(up<=0 && !q.dn){ q.dn=true; thud(q,0.42); M.k++; if(M.k>=(al2=>al2===2 ? 6 : 4)(f.filter(v=>v.hp>0).length)){ M.a=q.s; for(const v of f) v.lf=0; nx("down"); } } } }
      else if(M.ph==="down"){ g.phi=g.mx=0; g.pv=1; g.lf=0; g.tau=-4*Math.max(0,Math.sin(M.pt*9)); if(M.pt>1.9/Math.sqrt(sp)) nx("gap"); } }
    /* jumped on */
    const soft=M.ph==="down", tp=soft ? monTop(g,x) : null;
    if(tp!=null && player.vy>60 && PLN.pz>=tp-0.45 && z<=tp+0.12 && !player.dead){ hit=0; g.hp--; g.fl=1; g.hot=(3-g.hp)/3; g.sk=1; player.y=(PLANE_PARAMS.GR-tp)*TILE-player.h; player.vy=-540; player.grounded=false; player.cuttable=false; player.invuln=Math.max(player.invuln||0,0.7); squashKick(12); sfx("bounce"); sfx("monOw",0,0.1); cam.shake=Math.max(cam.shake||0,0.45); pops.push({x:g.x*TILE, y:player.y, n:3-g.hp, t:0.9}); nx("ouch"); }
    else if(tp!=null && z<tp-0.12 && Math.abs(x-g.x)<1.75 && player.grounded){ player.x+=(x<g.x?-1:1)*3.2*TILE*dt; }      /* beside its toes he is only pushed off */
    if(M.ph==="ouch"){ const k=M.pt/0.75; g.pv=2; g.phi=-24*Math.sin(Math.PI*Math.min(1,k))+3*Math.sin(M.pt*60)*(1-k); g.tau=-14*Math.sin(Math.PI*Math.min(1,k)); g.lf=1.2*Math.sin(Math.PI*Math.min(1,k)); g.y+=(3.6-g.y)*Math.min(1,dt*3); g.mx=0; if(k>=1){ if(f[0].hp+f[1].hp<=0){ go("beaten"); M.cut=1; M.n=0; sfx("rexRoar",{len:1.3}); } else nx("gap"); } }
    /* her legs never pass through one another, nor through the seat's */
    { const a=f[0], b=f[1]; a.x=Math.max(A.r0,Math.min(A.r1-A.gap,a.x)); b.x=Math.min(A.r1,Math.max(A.r0+A.gap,b.x)); if(b.x-a.x<A.gap){ if(M.a) a.x=b.x-A.gap; else b.x=a.x+A.gap; } }
    if(hit && player.invuln<=0 && !player.dead){ hurt(); player.vx=hit*360; player.vy=-380; player.grounded=false; squashKick(-10); } }
  else if(M.st==="again"){ home(f[0],5); home(f[1],5); for(const g of f){ g.hp=3; g.hot=0; } M.cut=0; if(!player.dead && low && x>A.x0-0.4 && M.t>1){ M.again=true; go("roar"); M.cut=1; sfx("rexRoar",{len:1.0}); } }
  else if(M.st==="beaten"){      /* (v1253, Eric: "Improve quality of Monica defeat show sequence. There's clipping and overlapping") one thing at a time, each with room of its own:
      her sore feet pull back; she drops her flats in front of the seat, they bounce and skid home; toe first each foot slips in and its heel goes down; two happy taps. He stands between them, where nothing passes */
    const t=M.t, X=[151.4,157.0], Y=-2.9; { const c=(player.x+player.w/2)/TILE, d=154.2-c; if(Math.abs(d)>0.05){ player.x+=Math.sign(d)*Math.min(Math.abs(d),dt*(t<1.6 ? 7 : 3))*TILE; } player.vx=0; if(t>1.8) player.dir=t<3.9 ? -1 : 1; }
    for(const g of f){ const a=g.s, land=1.75+0.24*a, fall=0.42, st=2.95+0.95*a;
      /* the shoe */
      { const u=(t-(land-fall))/fall, v=t-land; g.sx=X[a]; g.sv=u>0; if(u<1){ g.sz=9.5*(1-Math.max(0,u)*Math.max(0,u)); g.sy=-10.4; g.sr=-0.32*(1-Math.max(0,u)); }
        else { const sk=E(0.04,0.62,v), b=(p,l,h)=>{ const q=(v-p)/l; return q>0 && q<1 ? h*4*q*(1-q) : 0; }; g.sz=b(0,0.26,0.85)+b(0.26,0.15,0.22); g.sr=0.16*Math.sin(Math.min(1,v/0.41)*Math.PI*2)*(v<0.41?1:0); g.sy=-10.4+(Y+10.4)*sk; if(!g.cl){ g.cl=1; sfx("monPlop"); PLN.pf.push({x:g.sx,t:0.3}); cam.shake=Math.max(cam.shake||0,0.16); } } }
      /* the foot */
      if(t<st){ const w=Math.max(0,1-t/1.5), h=E(0,0.55,t); g.x+=(X[a]-g.x)*Math.min(1,dt*5); g.y+=(5.2-g.y)*Math.min(1,dt*6*h); g.lf=0.5*w*Math.abs(Math.sin(t*9+a*1.57)); g.phi=7*w*Math.sin(t*33+a*2); g.tau=-11*w-(t>st-0.5 ? 6*E(st-0.5,st,t) : 0); g.pv=1; g.mx=0; g.y0=g.y; }
      else { const v=t-st, up=E(0,0.34,v), fw=E(0.12,0.62,v), dn=E(0.42,0.72,v), hl=Math.max(0,Math.min(1,(v-0.72)/0.13)); g.x=g.sx; g.y=(g.y0||5.2)+(Y-(g.y0||5.2))*fw; g.lf=2.5*up*(1-dn); g.phi=20*up*(1-hl*hl); g.pv=0; g.mx=0; g.sq=0.15*E(0.05,0.35,v)*(1-hl); g.tau=-6*(1-up); g.hot*=1-Math.min(1,dt*1.6);
        if(hl>=1 && !g.shoe){ g.shoe=true; g.sk=0.8; g.phi=0; g.lf=0; g.pv=1; sfx("monPlop"); PLN.pf.push({x:g.x,t:0.25}); cam.shake=Math.max(cam.shake||0,0.2); monRelease(M,g); }
        if(g.shoe){ g.hot*=1-Math.min(1,dt*4); g.pv=2; g.phi=t>5.15 && t<6.15 ? -9*Math.pow(Math.abs(Math.sin((t-5.15)*Math.PI*2)),1.3) : 0; } } }
    if(t>6.3){ go("done"); M.cut=0; for(const g of f){ g.phi=g.tau=g.lf=g.mx=0; g.hot=0; g.pv=1; g.y=Y; } M.F.solid=2; checkpoint={ x:(A.x0-3)*TILE, y:player.y, plane:0 }; } }
  else if(M.st==="done"){ for(const g of f){ const w=(PLN.t*0.21+g.s*0.5)%1; g.pv=1; g.tau=0; g.phi=PLN.on1 ? 0 : 6*Math.max(0,Math.sin(w*40))*(w<0.16?1:0); } }
  M.F.x=f[0].x; M.F.y=f[0].y;
  /* the orbs: up in a fountain, a moment in the air, then to him */
  for(const s of M.orbs){ if(s.hid || s.got) continue; s.at+=dt; if(s.at<0.85){ s.vy2+=560*dt; s.x+=s.vx2*dt; s.y+=s.vy2*dt; const fl=(PLANE_PARAMS.GR-3.3)*TILE; if(s.y>fl){ s.y=fl; s.vy2*=-0.45; } } else { const dx=player.x+player.w/2-s.x, dy=player.y+player.h/2-s.y, d=Math.hypot(dx,dy)||1, v=(260+900*(s.at-0.85))*dt; s.x+=dx/d*Math.min(d,v); s.y+=dy/d*Math.min(d,v); } }
  { const on=M.st!=="wait" && M.st!=="done" && low; M.q+=((on?1:0)-M.q)*Math.min(1,dt*(on?2.6:1.6)); } if(M.cut){ player.invuln=Math.max(player.invuln||0,0.2); player.vx*=Math.max(0,1-dt*9); } }
function monRelease(M, g){ const left=M.orbs.filter(s=>s.hid), need=M.rel ? Math.max(8, M.want-M.rel) : 0; if(!M.rel){ M.want=Math.min(60, Math.max(18, plnNeed()-collected)); } const n=Math.min(left.length, M.rel ? need : Math.ceil(M.want/2)); M.rel+=n;
  for(let k=0;k<n;k++){ const s=left[k], a=Math.PI*(0.18+0.64*(k+Math.random())/n); s.hid=false; s.at=-0.02*k; s.x=g.x*TILE; s.y=(PLANE_PARAMS.GR-3.4)*TILE; s.vx2=Math.cos(a)*(120+Math.random()*70); s.vy2=-(230+Math.random()*170); } }
{ const _ps=portalSetup; portalSetup=function(){ _ps(); if(PLN.on && PORTAL.on){ const n=spores.filter(s=>s.plane===0 && !s.hid && !s.belt).length; PORTAL.need=Math.max(1, Math.round(n*(LEVELS[levelIdx].portalShare||0.5))); } }; }
{ const _si=syncInput; syncInput=function(){ _si.apply(this,arguments); if(PLN.on && PLN.mon && PLN.mon.cut && !PLN.wing){ for(const k of ["left","right","up","down","jump","run"]) if(k in input) input[k]=false; } }; }
{ const _zb=window.__zfBrace; window.__zfBrace=function(){ const r=_zb ? _zb() : null; if(r) return r; const M=PLN.on && PLN.mon; if(!M || !M.cut || (M.st!=="burst" && M.st!=="roar")) return null; return { dx:153.6*TILE-(player.x+player.w/2), dy:-70 }; }; }
{ const _cf=window.__camFocus; window.__camFocus=function(){ const r=_cf ? _cf() : null; if(r && r.k>0) return r; const M=PLN.on && !PLN.wing && PLN.mon; if(!M || M.q<0.01) return r; const px=(player.x+player.w/2)/TILE; return { x:(M.cut ? (M.st==="beaten" ? 154.2 : 151.0) : 0.55*154.4+0.45*px)*TILE, y:(PLANE_PARAMS.GR-5.6)*TILE, k:M.q*M.q*(3-2*M.q), zk:0 }; }; }
