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
function monSfx(){ try{ rexSfx(); }catch(e){} if(typeof SFX==="undefined" || (SFX.monOw && (MONV.done || !MONV.src))) return; if(MONV.src && sfxCtx()) MONV.done=true;
  SFX.monOw=(c,d,t)=>{ const o=c.createOscillator(), g=c.createGain(), f1=c.createBiquadFilter(), f2=c.createBiquadFilter(), v=c.createOscillator(), vg=c.createGain(); o.type="sawtooth"; o.frequency.setValueAtTime(330,t); o.frequency.linearRampToValueAtTime(620,t+0.09); o.frequency.exponentialRampToValueAtTime(260,t+0.62);
    v.frequency.value=7; vg.gain.value=14; v.connect(vg); vg.connect(o.frequency); f1.type=f2.type="bandpass"; f1.Q.value=5; f2.Q.value=7; f1.frequency.setValueAtTime(880,t); f1.frequency.linearRampToValueAtTime(420,t+0.5); f2.frequency.setValueAtTime(1400,t); f2.frequency.linearRampToValueAtTime(820,t+0.5);
    g.gain.setValueAtTime(0.0001,t); g.gain.linearRampToValueAtTime(0.9,t+0.04); g.gain.setValueAtTime(0.8,t+0.3); g.gain.exponentialRampToValueAtTime(0.0004,t+0.66); o.connect(f1); o.connect(f2); f1.connect(g); f2.connect(g); g.connect(d); o.start(t); v.start(t); o.stop(t+0.7); v.stop(t+0.7); };
  SFX.monScreech=(c,d,t)=>{ for(const [a,b,q] of [[520,760,0.10],[790,1130,0.07]]){ const o=c.createOscillator(), g=c.createGain(), l=c.createOscillator(), lg=c.createGain(); o.type="sawtooth"; o.frequency.setValueAtTime(a,t+0.1); o.frequency.linearRampToValueAtTime(b,t+0.5); o.frequency.exponentialRampToValueAtTime(a*0.6,t+2.1); l.frequency.value=31; lg.gain.value=60; l.connect(lg); lg.connect(o.frequency);
      g.gain.setValueAtTime(0.0001,t+0.1); g.gain.linearRampToValueAtTime(q,t+0.35); g.gain.exponentialRampToValueAtTime(0.0004,t+2.1); o.connect(g); g.connect(d); o.start(t+0.1); l.start(t+0.1); o.stop(t+2.2); l.stop(t+2.2); } };
  SFX.monSlap=(c,d,t)=>{ sNoise(c,d,t,"bandpass",1700,0.7,1.1,0.001,0.09); sNoise(c,d,t,"highpass",3800,0.7,0.5,0.001,0.035); sOsc(c,d,t,"sine",150,0.8,0.002,0.16,{to:55}); };
  for(const n of ["hey1","rude1","what1","hey2","rude2","what2"]) SFX["monV"+n]=(c,d,t)=>{ const b=MONV.buf[n]; if(!b){ SFX.monOw(c,d,t); return; } const s=c.createBufferSource(), g=c.createGain(); s.buffer=b; s.playbackRate.value=0.99+0.02*Math.random(); g.gain.value=1.2; s.connect(g); g.connect(d); s.start(t); };
  if(MONV.src) for(const n in MONV.src) try{ const a=atob(MONV.src[n]), u=new Uint8Array(a.length); for(let i=0;i<a.length;i++) u[i]=a.charCodeAt(i); const p=sfxCtx().decodeAudioData(u.buffer, b=>{ MONV.buf[n]=b; }, ()=>{}); if(p && p.catch) p.catch(()=>{}); }catch(e){}
  SFX.monCan=(c,d,t)=>{ for(const [f,g,l] of [[1240,0.20,0.16],[2310,0.14,0.22],[3480,0.10,0.12]]) sOsc(c,d,t,"triangle",f*(0.96+0.08*Math.random()),g,0.002,l,{to:f*0.94}); sNoise(c,d,t,"bandpass",4200,2.2,0.30,0.001,0.06); };
  SFX.monPlop=(c,d,t)=>{ sOsc(c,d,t,"sine",190,0.55,0.003,0.16,{to:80}); sNoise(c,d,t,"bandpass",1500,1.4,0.28,0.002,0.07); }; }
/* the orbs he needs at the little portal on the window: what the last gate asks, less what still lies out on the wing */
function plnNeed(){ return PLN.on && PORTAL.on ? PLN.nc||50 : 0; }
/* (v1255, Eric: "How can we gate the experience so that players must defeat Monica to go outside?") both: she is beaten, and he has the orbs */
function monUp(){ return !!(PLN.mon && PLN.mon.st!=="done"); }
function plnLocked(){ return PLN.on && !PLN.wing && (monUp() || collected<plnNeed()); }
/* her voice */
const MONV={ src:null, buf:{} };
function monVoice(v){ if(v) MONV.src=v; }

function monTop(f, x, z0){ const T=PLANE_PARAMS.shoe[5], u=(x-f.x)*f.sd, back=-f.y; if(back<0 || Math.abs(u-0.3)>2.6) return null; const k=Math.min(6, Math.floor(back/0.5)); let h=0; for(let i=0;i<21;i++){ const v=T[k][i]; if(v>0) h=Math.max(h, v-1.6*Math.max(0, Math.abs(u-(-1.6+0.2*i))-0.35)); } return h>0.04 ? h+f.lf : null; }
/* the kicked case: straight out from under the seat first, and only in the open does it rise and tumble */
function monFly(cs, dt){ cs.y+=cs.vy*dt; if(cs.y>-6.4){ cs.z=cs.rz=cs.rx=0; return; } cs.x+=cs.vx*dt; cs.z+=cs.vz*dt; cs.vz-=30*dt; cs.rx-=6.2*dt; cs.rz-=3.4*dt; cs.ry+=2.2*dt; }
/* (v1255, Eric: "Maybe her hand swipes players when they approach the window if not defeated" / "It needs to swat him to the bottom floor") she sits behind that seat: the hand comes up over its top, waits a moment with its fingers
   drumming, and comes down like a fly swatter. He tumbles down in front of the seats and lands on the floor, before her suitcase. It costs no heart: it shows him the way */
function monHand(dt, x, z, entry, M, E, stop){ const P=PLANE_PARAMS, H=M.hd||(M.hd={st:"",t:0,cd:0}); H.cd=Math.max(0,H.cd-dt); H.t+=dt; const go=(s)=>{ H.st=s; H.t=0; }, c01=(v)=>Math.max(0,Math.min(1,v));
  if(!H.st){ if(monUp() && M.st!=="beaten" && !H.cd && !entry && !player.dead && !PLN.port && x>P.port[0]-3.6 && z>P.top-1 && z<P.top+9){ go("up"); H.x=Math.min(160.3,x+2.3); H.px=player.x; H.py=player.y; H.air=!player.grounded; H.r1=-Math.atan2(H.x-x-0.25,8.6); H.ry=0; monSfx(); sfx("woosh"); } else return; }
  const y0=6.6+7.4, zt=(P.GR-(player.y+player.h)/TILE);
  if(H.st==="up" || H.st==="hang"){      /* he sees it coming, and cannot help but stare */
    player.vx=0; player.vy=0; player.x=H.px; player.y=H.py+(H.air ? Math.sin(H.t*9)*1.5 : 0); player.rolling=0; player.onVine=false; player.vineLock=0.4; if(PLN.cs) PLN.cs.st=0; player.invuln=Math.max(player.invuln||0,0.2); player.dir=-1; H.z0=zt; }
  if(H.st==="up"){ const u=E(0,0.42,H.t); H.y=y0; H.z=11+(23.4+Math.max(0,H.z0-28)-11)*u; H.ry=H.r1*0.5*u; H.a=1.72-0.10*u; H.w=0.35-0.55*u; H.k=0.9-0.8*u; if(H.t>0.42) go("hang"); }
  else if(H.st==="hang"){ const b=E(0.12,0.34,H.t); H.a=1.62+0.26*b; H.w=-0.20-0.32*b; H.k=0.10-0.18*b+0.16*Math.max(0,Math.sin(H.t*26))*(1-b); H.zh=H.z; if(H.t>0.40){ go("slap"); sfx("woosh"); } }
  else if(H.st==="slap"){ const u=c01(H.t/0.10), q=u*u; H.a=1.88-1.95*q; H.ry=H.r1*(0.5+0.5*q); H.w=-0.52+0.80*q; H.k=-0.08+0.14*q; H.z=H.zh+(Math.max(30.2,H.z0+2.3)-H.zh)*q; player.vx=player.vy=0; player.x=H.px; player.y=H.py;
    if(u>=1){ go("off"); H.hz=H.z; H.fl=0.0001; H.p=[x,H.z0]; stop(120,0.05); cam.shake=Math.max(cam.shake||0,1.0); sfx("monSlap"); sfx("monV"+["hey2","rude2","what2"][(H.n=(H.n||0)+1)%3]); squashKick(-22); PLN.pf.push({x:x,t:0.2}); } }
  else if(H.st==="off"){ const u=E(0.16,0.75,H.t); H.a=-0.07-0.05*E(0,0.1,H.t)+1.75*u; H.w=0.28-0.3*u; H.k=0.06+0.42*u; H.z=H.hz+(9-H.hz)*E(0.45,1.05,H.t); if(H.t>1.1 && !H.fl){ go(""); H.cd=0.6; } }
  if(H.fl){ H.fl+=dt; const D=1.25, u=c01(H.fl/D), [xa,za]=H.p, xb=143.4; player.x=(xa+(xb-xa)*(1-(1-u)*(1-u)*0.55-(1-u)*0.45))*TILE-player.w/2; const zz=za*(1-u*u)+7*u*(1-u); player.y=(P.GR-zz)*TILE-player.h; player.vx=-10; player.vy=0; player.grounded=false; player.dir=1; player.onVine=false; player.invuln=Math.max(player.invuln||0,0.3); player.rolling=0; player.vineLock=0.4; player.spin=true; player.launched=true; PLN.fly=u<0.86 ? 1 : 0;
    if(u>=1){ H.fl=0; PLN.fly=0; player.spin=false; player.launched=false; player.vx=0; player.vy=60; player.y=(P.GR)*TILE-player.h-0.02*TILE; sfx("stomp"); sfx("bounce"); squashKick(20); cam.shake=Math.max(cam.shake||0,0.6); PLN.pf.push({x:xb,t:0}); checkpoint={ x:player.x, y:player.y, plane:0 }; } }
  if(player.dead){ H.fl=0; PLN.fly=0; H.st=""; } }
function monTick(dt, x, z, entry){ const M=PLN.mon, A=MON_A; if(!M || PLN.wing) return; const E=(a,b,t)=>{ const q=Math.max(0,Math.min(1,(t-a)/(b-a))); return q*q*(3-2*q); }, go=(s)=>{ M.st=s; M.t=0; }, f=M.f, low=z<11;
  M.t+=dt; M.sh=Math.max(0,M.sh-dt); if(M.title>0) M.title+=dt; for(const g of f){ g.fl=Math.max(0,g.fl-dt*2.2); g.sk=Math.max(0,g.sk-dt*4); }
  const ease=(g,k,o)=>{ for(const n in o) g[n]+=(o[n]-g[n])*Math.min(1,dt*k); };
  const stop=(ms,k)=>{ M.slU=performance.now()+ms; M.slK=k; };      /* the world holds its breath for a blow */
  const crumbs=(x0,p)=>{ M.cr=M.cr||Array.from({length:16},(_,i)=>({ x:A.r0-1+i*0.68, y:-2.2+((i*2.7)%5), z:0, vz:0, vx:0, a:i*1.3 })); for(const c of M.cr){ const d=Math.abs(c.x-x0); if(d<8){ c.vz=(3+7*Math.random())*p*(1-d/9); c.vx=(c.x<x0?-1:1)*(1+2.5*Math.random())*p*(1-d/9); } } };
  const thud=(g,s,w)=>{ PLN.pf.push({x:g.x, t:0}); M.rg=M.rg||[]; if(M.rg.length<4) M.rg.push({x:g.x, r:1.4, t:0, w:w?1:0}); crumbs(g.x,Math.min(1.2,0.6+s*0.6)); g.sk=Math.max(g.sk,Math.min(1,s)); sfx("stomp",0,0.1); cam.shake=Math.max(cam.shake||0, s); };
  const home=(g,k)=>{ const w=PLN.t*3+g.s*2; ease(g,k,{ x:g.s ? 157.0 : 151.4, y:g.hp>0 ? 3.6 : 4.8, lf:0, mx:0, phi:0, tau:g.hp>0 ? 7*Math.max(0,Math.sin(w*2.1)) : -5-4*Math.sin(w*3) }); g.pv=1; };
  const cs=M.cs; monHand(dt, x, z, entry, M, E, stop);
  if(M.cr) for(const c of M.cr){ if(c.z>0||c.vz>0){ c.vz-=42*dt; c.z+=c.vz*dt; c.x+=c.vx*dt; c.a+=c.vx*dt*3+dt*4; if(c.z<=0){ c.z=0; c.vz=c.vz<-3 ? -c.vz*0.35 : 0; c.vx*=0.5; } } c.x=Math.max(A.x0,Math.min(A.x1,c.x)); }
  M.warn=M.warn||{x:0,a:0}; { let a=0; if(M.st==="fight" && M.kind==="stomp" && (M.ph==="lift"||M.ph==="hang"||M.ph==="slam")){ a=M.ph==="lift" ? 0.25*Math.min(1,M.pt/0.4) : M.ph==="hang" ? 0.3+0.7*Math.min(1,M.pt/(M.hT||0.8)) : 1; M.warn.x=f[M.a].x; } M.warn.a+=(a-M.warn.a)*Math.min(1,dt*(a?16:14)); }
  /* where the camera looks in her scenes, and how near */
  { const px=(player.x+player.w/2)/TILE, T=M.st==="ink" ? [f[0].x+0.05,5.0,-0.56] : M.st==="roar" ? [153.0,5.6,0.92] : M.st==="beaten" ? [154.2,5.6,0.98] : M.cut ? [151.0,5.6,1.06] : M.ph==="ouch" ? [0.5*M.f[M.a].x+0.5*(0.55*154.4+0.45*px),5.3,M.last ? 0.42 : 0.80] : [0.55*154.4+0.45*px,5.6,1.04], k=Math.min(1,dt*(M.st==="ink" ? 7 : M.ph==="ouch" ? 6 : 3.2)); if(!M.cam) M.cam=T.slice(); for(let i=0;i<3;i++) M.cam[i]+=(T[i]-M.cam[i])*k; }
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
    if(M.t>1.75){ go("ink"); M.n=0; } }
  else if(M.st==="ink"){      /* (v1255) a look at who this is: close on her ankle, toes drumming */
    if(cs.on){ monFly(cs,dt); if(cs.y<-75) cs.on=false; } { const g=f[0], w=Math.max(0,Math.sin((M.t-0.35)*15))*(M.t>0.35 && M.t<1.2 ? 1 : 0); g.y=-1.0; g.lf=0; g.mx=0; g.pv=2; g.tau=-9*w; g.phi=-2.5*w; if(w>0.9 && !M.tp){ M.tp=1; sfx("monPlop"); } if(w<0.1) M.tp=0; } if(!M.n){ M.n=1; sfx("woosh"); }
    if(M.t>1.45){ go("roar"); M.n=0; M.title=0.001; sfx("rexRoar",{len:2.3}); sfx("monScreech"); } }
  else if(M.st==="roar"){ if(cs.on){ monFly(cs,dt); if(cs.y<-75 || M.t>1) cs.on=false; }
    const k=E(0.1,0.4,M.t)*(1-E(2.0,2.4,M.t)); for(const g of f){ g.y=-1.0; g.lf=0; g.mx=0; g.pv=2; g.phi=-(13+3*Math.sin(M.t*41+g.s))*k; g.tau=-(13+5*Math.sin(M.t*37+g.s*2))*k; } if(M.t>0.4 && M.t<2.1) cam.shake=Math.max(cam.shake||0,0.4);
    if(M.t>2.6 || (M.again && M.t>1.1)){ go("fight"); M.cut=0; M.ph="gap"; M.pt=0; M.n=0; checkpoint={ x:(A.x0+0.6)*TILE, y:player.y, plane:0 }; } }
  else if(M.st==="fight"){
    if(player.dead){ M.st="again"; M.t=0; M.rg=[]; M.quick=false; M.sg=null; if(M.can) M.can.go=true; return; }
    if(low){ const lo=A.x0*TILE, hi=A.x1*TILE-player.w; if(player.x<lo){ player.x=Math.min(lo, player.x+9*TILE*dt); if(player.vx<0) player.vx=0; } if(player.x>hi){ player.x=hi; if(player.vx>0) player.vx=0; } }
    M.pt+=dt; const tot=f[0].hp+f[1].hp, sp=1+0.085*(6-tot), g=f[M.a], o=f[1-M.a], nx=(ph)=>{ M.ph=ph; M.pt=0; }; const lo=M.a ? A.r0+A.gap : A.r0, hi=M.a ? A.r1 : A.r1-A.gap; let hit=0;
    if(!(M.kind==="tantrum" && (M.ph==="lift" || M.ph==="slam") && o.hp>0)) home(o, 5);
    if(M.ph==="gap"){ home(g,6); if(M.pt>(M.n?0.42:0.9)/sp){ const al=f.filter(q=>q.hp>0), sg=tot>=6 ? 0 : tot>=4 ? 1 : 2; M.n++;
        /* she learns: only stamps at first; hurt, she kicks a can and throws tantrums; near the end the stamps come double and send a wave along the floor to hop over */
        const cyc=[["stomp"],["can","stomp","tantrum","stomp"],["double","can","tantrum","stomp"]][sg]; if(M.sg!==sg){ M.sg=sg; M.ix=0; } else M.ix++; let kd=cyc[M.ix%cyc.length];
        if(al.length===2){ const near=x<154.2 ? 0 : 1; M.a=kd==="can" ? 1-near : near; if(kd!=="can" && M.la===M.a && M.lc>=2) M.a=1-M.a; M.lc=M.la===M.a ? (M.lc||1)+1 : 1; M.la=M.a; } else M.a=al[0].s;
        M.dbl=kd==="double" ? 1 : 0; M.wv=sg===2; if(kd==="double") kd="stomp"; M.kind=kd; nx("lift"); } }
    else if(M.kind==="can"){ const dir=M.a ? -1 : 1, hx=M.a ? 157.0 : 151.4; M.can=M.can||{};
      if(M.ph==="lift"){ const c=M.can, u=Math.min(1,M.pt/0.55); if(!c.on || c.go){ Object.assign(c,{on:true,go:false,z:0,vz:0,vx:0,vy:0,n:0,a:0}); } c.x=hx+dir*2.55; const y0=c.y; c.y=9*(1-u)*(1-u); c.a+=dt*7*(1-u); ease(g,7,{x:hx-dir*0.2, y:-1.2, lf:0.9, phi:-8, tau:-7}); g.pv=2; g.mx=0.3; if(M.pt>0.72) nx("hang"); }
      else if(M.ph==="hang"){ ease(g,12,{x:hx-dir*0.75, y:-1.2, lf:1.1, phi:-14, tau:-10}); g.mx=0.4; if(M.pt>0.34/sp) nx("slam"); }
      else if(M.ph==="slam"){ const u=Math.min(1,M.pt/0.13); g.x+=((hx+dir*0.75)-g.x)*Math.min(1,dt*30); g.lf=1.1*(1-u); g.phi=-14*(1-u); g.tau=-4; if(u>0.5 && !M.can.go){ Object.assign(M.can,{go:true,vx:dir*11.5*Math.sqrt(sp),vz:3.2,y:0}); sfx("monCan"); sfx("woosh"); cam.shake=Math.max(cam.shake||0,0.3); stop(60,0.1); } if(u>=1){ g.lf=0; nx("down"); } }
      else if(M.ph==="down"){ ease(g,5,{x:hx}); g.lf=0; g.phi=g.mx=0; g.pv=1; g.tau=-4*Math.max(0,Math.sin(M.pt*9)); if(M.pt>2.5/Math.sqrt(sp)) nx("gap"); } }
    else if(M.kind==="stomp"){
      if(M.ph==="lift"){ const k=E(0,0.5/sp,M.pt); ease(g,9,{x:Math.max(lo,Math.min(hi,x)), y:-1.2, lf:3.7, phi:-13, tau:-9}); g.pv=2; g.mx=k; if(M.pt>0.55/sp) nx("hang"); }
      else if(M.ph==="hang"){ const T=(M.quick ? 0.42 : 0.85)/sp; M.hT=T; if(M.pt<T-0.22) ease(g,5.5*sp,{x:Math.max(lo,Math.min(hi,x))}); ease(g,9,{y:-1.2, lf:3.7+0.7*E(T-0.22,T,M.pt), phi:-13-7*E(T-0.22,T,M.pt), tau:-9-7*E(T-0.3,T,M.pt)+3*Math.sin(M.pt*19)}); g.mx=1; if(M.pt>T){ nx("slam"); g.l0=g.lf; } }
      else if(M.ph==="slam"){ const k=Math.min(1,M.pt/0.13); g.lf=(g.l0||4)*(1-k*k); g.phi=-16*(1-k); g.tau=-9*(1-k); g.mx=1-k; if(Math.abs(x-g.x)<1.9 && z<g.lf+1.0 && z+player.h/TILE>g.lf) hit=x<g.x?-1:1; if(k>=1){ thud(g,0.85,M.wv); stop(55,0.08); if(M.dbl){ M.dbl=0; M.quick=true; nx("lift"); } else { M.quick=false; nx("down"); } } }
      else if(M.ph==="down"){ g.lf=0; g.phi=0; g.mx=0; g.pv=1; g.tau=-4*Math.max(0,Math.sin(M.pt*9)); if(M.pt>1.9/Math.sqrt(sp)) nx("gap"); } }
    else {      /* (v1253) the tantrum: both feet stamp by turns, left, right, left, right, faster and faster; the floor between them is the safe place. The last one down stays down. (It was a sweep across the floor, but one leg cannot pass through the other) */
      if(M.ph==="lift"){ for(const q of f) if(q.hp>0){ ease(q,8,{x:q.s ? 156.9 : 151.3, y:-1.2, lf:0.7, phi:-6*Math.abs(Math.sin(M.pt*26)), tau:-9}); q.pv=2; q.mx=0; } if(M.pt>0.75/sp){ nx("slam"); M.k=0; for(const q of f) q.dn=true; } }
      else if(M.ph==="slam"){ const T=0.36/Math.sqrt(sp), n=Math.floor(M.pt/T); for(const q of f){ if(q.hp<=0) continue; const u=(M.pt/T-(q.s===M.a ? 0 : 1))/2, w=u-Math.floor(u), up=u<0 ? 0 : w<0.5 ? Math.sin(Math.PI*w*2) : 0; q.x+=((q.s ? 156.9 : 151.3)-q.x)*Math.min(1,dt*9); q.y=-1.2; q.lf=2.5*up; q.phi=-9*up; q.tau=-8*up; q.pv=2; q.mx=0.6*up;
          if(up>0.15) q.dn=false; if(u>=0 && w<0.5 && w>0.27 && Math.abs(x-q.x)<1.85 && z<q.lf+0.9 && z+player.h/TILE>q.lf) hit=x<q.x?-1:1; if(up<=0 && !q.dn){ q.dn=true; thud(q,0.42); M.k++; if(M.k>=(al2=>al2===2 ? 6 : 4)(f.filter(v=>v.hp>0).length)){ M.a=q.s; for(const v of f) v.lf=0; nx("down"); } } } }
      else if(M.ph==="down"){ g.phi=g.mx=0; g.pv=1; g.lf=0; g.tau=-4*Math.max(0,Math.sin(M.pt*9)); if(M.pt>1.9/Math.sqrt(sp)) nx("gap"); } }
    /* the waves she sends out: low, he hops them */
    /* jumped on */
    const soft=M.ph==="down", tp=soft ? monTop(g,x) : null;
    if(tp!=null && player.vy>60 && PLN.pz>=tp-0.45 && z<=tp+0.12 && !player.dead){ hit=0; g.hp--; g.fl=1; g.hot=(3-g.hp)/3; g.sk=1; player.y=(PLANE_PARAMS.GR-tp)*TILE-player.h; player.vy=-540; player.grounded=false; player.cuttable=false; player.invuln=Math.max(player.invuln||0,0.7); squashKick(12); sfx("bounce"); M.vn=(M.vn||0)+1; sfx("monV"+["hey1","rude1","what1","rude2","what2","hey2"][(M.vn-1)%6],0,0.1); cam.shake=Math.max(cam.shake||0,0.6); M.last=f[0].hp+f[1].hp<=0; if(M.last){ stop(850,0.16); sfx("rexBurst"); player.vy=-640; } else stop(95,0.06); PLN.pf.push({x:g.x,t:0}); crumbs(g.x,0.9); nx("ouch"); }
    else if(tp!=null && z<tp-0.12 && Math.abs(x-g.x)<1.75 && player.grounded){ player.x+=(x<g.x?-1:1)*3.2*TILE*dt; }      /* beside its toes he is only pushed off */
    if(M.ph==="ouch"){ const u=M.pt/1.05, w=Math.max(0,1-u), up=E(0,0.12,M.pt)*(1-E(0.72,1.0,M.pt)); /* snatched up off the floor, shaken, and set down gently, further back */ g.pv=2; g.lf=(2.6+0.35*Math.sin(M.pt*21))*up; g.phi=(-22*Math.exp(-M.pt*3.2)+5*Math.sin(M.pt*34)*w)*up; g.tau=(-15+6*Math.sin(M.pt*41))*up; g.mx=0.7*up; g.y+=(3.4-g.y)*Math.min(1,dt*2.6); { const b=o; if(b.hp>0){ b.tau=-10*Math.max(0,Math.sin(M.pt*16))*w; } } if(u>=1){ if(M.last){ go("beaten"); M.cut=1; M.n=0; sfx("rexRoar",{len:1.3}); } else nx("gap"); } }
    /* her legs never pass through one another, nor through the seat's */
    { const a=f[0], b=f[1]; a.x=Math.max(A.r0,Math.min(A.r1-A.gap,a.x)); b.x=Math.min(A.r1,Math.max(A.r0+A.gap,b.x)); if(b.x-a.x<A.gap){ if(M.a) a.x=b.x-A.gap; else b.x=a.x+A.gap; } }
    if(M.rg) for(const r of M.rg) if(r.w && !r.h && player.grounded && z<0.5 && r.r>1.9 && Math.abs(Math.abs(x-r.x)-r.r)<0.42){ r.h=1; hit=x<r.x?-1:1; }
    if(M.can && M.can.on && M.can.go){ const c=M.can; if(Math.abs(c.y)<1.4 && Math.abs(c.x-x)<1.12 && z<1.45+c.z && !c.h){ if(player.vy>40 && z>0.75){ player.vy=-470; player.grounded=false; c.h=1; c.vx*=0.35; c.n=2; sfx("monCan"); squashKick(8); } else if(Math.abs(c.vx)>3){ hit=Math.sign(c.vx); } } }
    if(hit && player.invuln<=0 && !player.dead){ stop(70,0.08); hurt(); player.vx=hit*360; player.vy=-380; player.grounded=false; squashKick(-10); } }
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
  if(M.rg){ for(const r of M.rg){ r.t+=dt; r.r+=(r.w ? 8.4 : 11)*dt*(r.w ? 1 : Math.max(0.35,1-r.t*1.6)); } M.rg=M.rg.filter(r=>r.r<(r.w?7.5:4.3) && r.t<1.2); }
  /* the can: bounces off the seat's posts, loses heart, and rolls away toward us */
  if(M.can && M.can.on && M.can.go){ const c=M.can; c.x+=c.vx*dt; c.a-=c.vx*dt/0.82; c.vz-=34*dt; c.z+=c.vz*dt; if(c.z<0){ c.z=0; if(c.vz<-2.4) sfx("monCan",0,0.05); c.vz=c.vz<-2 ? -c.vz*0.42 : 0; } const lo=A.x0-0.2, hi=A.x1+0.2; if((c.x<lo && c.vx<0) || (c.x>hi && c.vx>0)){ c.vx*=-0.6; c.vz=2.6; c.n++; c.h=0; sfx("monCan"); cam.shake=Math.max(cam.shake||0,0.12); } c.vx*=1-Math.min(1,dt*(c.n ? 0.9 : 0.05)); if(c.n>=2 || (c.n && Math.abs(c.vx)<3.4) || M.st!=="fight"){ c.vy=(c.vy||0)-dt*16; } c.y+=(c.vy||0)*dt; if(c.y<-26){ c.on=false; c.h=0; } }
  M.F.x=f[0].x; M.F.y=f[0].y;
  /* the orbs: up in a fountain, a moment in the air, then to him */
  for(const s of M.orbs){ if(s.hid || s.got) continue; s.at+=dt; if(s.at<0.85){ s.vy2+=560*dt; s.x+=s.vx2*dt; s.y+=s.vy2*dt; const fl=(PLANE_PARAMS.GR-3.3)*TILE; if(s.y>fl){ s.y=fl; s.vy2*=-0.45; } } else { const dx=player.x+player.w/2-s.x, dy=player.y+player.h/2-s.y, d=Math.hypot(dx,dy)||1, v=(260+900*(s.at-0.85))*dt; s.x+=dx/d*Math.min(d,v); s.y+=dy/d*Math.min(d,v); } }
  if(window.POSTFX && window.POSTFX.plane && (M.q>0.01 || M.gr)){ const q=M.q, P2=window.POSTFX.plane, b=M.fl2=Math.max(0,(M.fl2||0)-dt*3); M.gr=q>0.01; P2.vig=0.42+0.22*q; P2.exp=1-0.05*q; P2.con=1.09+0.07*q; }
  { const on=M.st!=="wait" && M.st!=="done" && low; M.q+=((on?1:0)-M.q)*Math.min(1,dt*(on?2.6:1.6)); } if(M.cut){ player.invuln=Math.max(player.invuln||0,0.2); player.vx*=Math.max(0,1-dt*9); } }
function monRelease(M, g){ const left=M.orbs.filter(s=>s.hid), need=M.rel ? Math.max(8, M.want-M.rel) : 0; if(!M.rel){ M.want=Math.min(60, Math.max(18, plnNeed()-collected)); } const n=Math.min(left.length, M.rel ? need : Math.ceil(M.want/2)); M.rel+=n;
  for(let k=0;k<n;k++){ const s=left[k], a=Math.PI*(0.18+0.64*(k+Math.random())/n); s.hid=false; s.at=-0.02*k; s.x=g.x*TILE; s.y=(PLANE_PARAMS.GR-3.4)*TILE; s.vx2=Math.cos(a)*(120+Math.random()*70); s.vy2=-(230+Math.random()*170); } }
{ const _ps=portalSetup; portalSetup=function(){ _ps(); if(PLN.on && PORTAL.on){ const sp=PLANE_PARAMS.split*TILE, out=spores.filter(s=>s.plane===0 && !s.hid && s.x>sp).length; PLN.nc=50; PORTAL.need=PLN.nc+Math.round(out*0.6); } }; }      /* (v1254) 50 for the window, and most, not all, of those on the wing for the last gate */
{ const _si=syncInput; syncInput=function(){ _si.apply(this,arguments); if(PLN.on && PLN.mon && PLN.mon.cut && !PLN.wing){ for(const k of ["left","right","up","down","jump","run"]) if(k in input) input[k]=false; } }; }
{ const _zb=window.__zfBrace; window.__zfBrace=function(){ const r=_zb ? _zb() : null; if(r) return r; const M=PLN.on && PLN.mon; if(!M || !M.cut || (M.st!=="burst" && M.st!=="ink" && M.st!=="roar")) return null; return { dx:153.6*TILE-(player.x+player.w/2), dy:-70 }; }; }
{ const _cf=window.__camFocus; window.__camFocus=function(){ const r=_cf ? _cf() : null; if(r && r.k>0) return r; const M=PLN.on && !PLN.wing && PLN.mon; if(!M || M.q<0.01) return r; const px=(player.x+player.w/2)/TILE; return { x:(M.cam ? M.cam[0] : 151)*TILE, y:(PLANE_PARAMS.GR-(M.cam ? M.cam[1] : 5.6))*TILE, k:M.q*M.q*(3-2*M.q), zk:0 }; }; }
