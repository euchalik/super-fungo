/* DUO_START */
/* (v1258, Eric: "Need both these guys rigged and added to the tutorial level. Both need eye expressions similar to fungo range or actions. The Ant is going to be a bad dude. The turtle may be playable like fungo.")
   THE ANT AND THE TURTLE in a level. Bodies and moves are Blender's (tools/duo). Their faces are live: real balls with an upper and a lower lid and two gleams, each on its own bone, worn with the same table of expressions
   Fungo has (window.__ZF_EXPR), springing from one to the next, blinking, and looking at things. */
const DUO_K={ ant:1, turtle:1 };
function duoEx(){ return window.__ZF_EXPR||{ Neutral:{} }; }
/* each frame: ease the face toward what he feels. F: {ex, lx, ly} */
function duoFaceTick(o, ex, lx, ly, dt){ const F=o.fc||(o.fc={ p:{}, v:{}, bl:-1, nb:1.5+Math.random()*2, lx:0, ly:0 }), E=duoEx()[ex]||{};
  if(F.ex!==ex){ if(F.ex!==undefined){ F.v.top=(F.v.top||0)+2.4; F.v.bot=(F.v.bot||0)+1.2; if(F.bl<0 && F.nb<1.6 && ex!=="Surprised") F.nb=0.02; } F.ex=ex; }
  for(const [k,s,c] of [["top",340,20],["bot",340,20],["ts",220,17],["big",200,13],["dotsBig",240,14],["dotsSmall",240,14],["topR",340,20],["tsR",220,17],["bigL",200,13]]){ const q=F.p[k]||0; F.v[k]=(F.v[k]||0)+(s*((E[k]||0)-q)-c*(F.v[k]||0))*dt; F.p[k]=q+F.v[k]*dt; }
  F.nb-=dt; if(F.bl<0 && F.nb<=0){ F.bl=0; F.nb=ex==="Sleepy" ? 1.2+Math.random()*1.6 : 2.2+Math.random()*3; }
  let sh=0; if(F.bl>=0){ F.bl+=dt; const a=0.06, h=0.05, b=ex==="Sleepy" ? 0.4 : 0.15; sh=F.bl<a ? Math.pow(F.bl/a,2) : F.bl<a+h ? 1 : Math.max(0,Math.pow(1-(F.bl-a-h)/b,2)); if(F.bl>a+h+b){ F.bl=-1; sh=0; } } F.sh=sh;
  const k=Math.min(1,dt*13); F.lx+=(Math.max(-1,Math.min(1,lx))-F.lx)*k; F.ly+=(Math.max(-1,Math.min(1,ly))-F.ly)*k; }
/* called by bdPose once the bones stand: lids and gleams go where the face puts them, riding the head */
function duoFacePose(o){ const D=o.face, F=o.fc, M=o.M; if(!D || !F) return; const H=D.head*16, P=F.p, sm=(v)=>Math.max(0,Math.min(1,v));
  const rot=(u,a)=>{ const c=Math.cos(a), s=Math.sin(a), t=1-c, [x,y,z]=u; return [t*x*x+c,t*x*y-s*z,t*x*z+s*y, t*x*y+s*z,t*y*y+c,t*y*z-s*x, t*x*z-s*y,t*y*z+s*x,t*z*z+c]; }, mul=(A,B)=>{ const R=[]; for(let i=0;i<3;i++) for(let j=0;j<3;j++) R.push(A[i*3]*B[j]+A[i*3+1]*B[3+j]+A[i*3+2]*B[6+j]); return R; };
  D.eyes.forEach((E,i)=>{ const sd=i ? -1 : 1, R_=i===1, top=sm(((P.top||0)+(R_ ? (P.topR||0) : 0)-0.10*F.ly)/0.56), bot=sm(((P.bot||0)+0.05*F.ly)/0.5), sh=F.sh||0, up=top+(1-top)*sh, dn=bot+(1-bot)*sh, sl=((P.ts||0)+(R_ ? (P.tsR||0) : 0))*(1-0.5*sh)*Math.PI/180*sd;
    const big=1+0.09*((P.big||0)+(R_ ? 0 : (P.bigL||0))), gs=Math.max(0.5,1+0.25*(P.dotsBig||0)-0.35*(P.dotsSmall||0));
    const set=(b,A,s,c)=>{ /* turn A about the ball's middle (scaled s about c), then with the head */ const o_=E.o, w=[0,0,0], B=(D.b+i*3+b)*16; for(let r=0;r<3;r++) w[r]=o_[r]-(A[r*3]*o_[0]+A[r*3+1]*o_[1]+A[r*3+2]*o_[2])*s+(c ? c[r]*(0) : 0);
      for(let col=0;col<4;col++) for(let r=0;r<3;r++){ const v0=col<3 ? A[col]*s : w[0], v1=col<3 ? A[3+col]*s : w[1], v2=col<3 ? A[6+col]*s : w[2]; M[B+col*4+r]=M[H+r]*v0+M[H+4+r]*v1+M[H+8+r]*v2+(col===3 ? M[H+12+r] : 0); } M[B+3]=M[B+7]=M[B+11]=0; M[B+15]=1; };
    const open=72*(1+0.05*Math.max(0,big-1)*10);
    set(0, mul(rot(E.n, sl), rot(E.rt, -(1-up)*open*Math.PI/180)), 1);
    set(1, mul(rot(E.n, sl*0.25), rot(E.rt, (1-dn)*66*Math.PI/180)), 1);
    set(2, mul(rot(E.up, F.lx*0.26), rot(E.rt, -F.ly*0.20)), 1+0.004*(gs-1)); }); }
/* ---- the turtle by the start stone: waves when he comes, watches him, sits, dances, naps when nobody is about */
function turtleTick(e, dt){ const dx=(player.x+player.w/2)-(e.x+e.w/2), ad=Math.abs(dx)/TILE, near=ad<9 && Math.abs(player.y+player.h-e.y-e.h)<5*TILE; e.vx=0; e.stT=(e.stT||0)+dt; const go=(s)=>{ if(e.ds!==s){ e.pds=e.ds; e.ds=s; e.stT=0; } };
  if(!e.ds){ e.ds="idle"; e.greet=0; } e.away=near ? 0 : (e.away||0)+dt; e.cd=(e.cd||0)-dt;
  if(e.ds==="sleep"){ if(near){ go("idle"); e.wk=0.8; e.greet=0; } }
  else if(e.ds==="sit"){ if(e.away>16) go("sleep"); else if(near && ad<6) go("idle"); }
  else if(e.away>7){ go("sit"); }
  else if(e.ds==="idle"){ if(near && !e.greet && e.stT>0.5){ go("wave"); e.greet=1; bdS(e,"snailCoo",0.4,1); } else if(near && e.stT>5.5 && e.cd<=0){ go(Math.random()<0.5 ? "dance" : Math.random()<0.5 ? "cheer" : "wave"); e.cd=6; } }
  else if(e.ds==="wave"){ if(e.stT>1.95) go("idle"); }
  else if(e.stT>3.2) go("idle");
  if(e.wk>0) e.wk-=dt; e.ex = e.ds==="sleep" ? "Blink" : e.wk>0 ? "Surprised" : e.ds==="sit" ? (e.away>11 ? "Sleepy" : "Neutral") : e.ds==="wave" || e.ds==="dance" || e.ds==="cheer" ? "Joy" : player.rolling>0 || player.launched ? "Excited" : near && ad<3 ? "Happy" : (e.stT%7)>5 ? "Curious" : "Neutral";
  e.sd=dx<0 ? -1 : 1; e.yw=(e.ds==="idle" || e.ds==="wave") && near ? e.sd*Math.min(1,0.35+ad*0.12) : 0.25*e.sd; e.lx=near ? Math.max(-1,Math.min(1,dx/TILE/5)) : Math.sin(e.bdT*0.6)*0.6; e.ly=near ? Math.max(-0.7,Math.min(0.9,(e.y+e.h-player.y-player.h)/TILE/4)) : 0; }
/* ---- the ant: struts his stretch, rears up when he sees him, charges with his claws out, rakes at him, gloats if it lands and stands panting if it misses. A bop leaves him sitting in stars; the second one sends him packing */
function antTick(e, dt){ const cx=e.x+e.w/2, dx=(player.x+player.w/2)-cx, ad=Math.abs(dx)/TILE, dy=(player.y+player.h-e.y-e.h)/TILE, S=player.plane===e.plane && !player.dead; e.stT=(e.stT||0)+dt; const go=(s)=>{ e.pds=e.ds; e.ds=s; e.stT=0; }; if(!e.ds){ e.ds="walk"; e.nx=3; e.hp=2; }
  if(!e.home) e.home=cx; e.cool=(e.cool||0)-dt; const sees=S && ad<8.5 && Math.abs(dy)<2.6 && (dx*e.sd>0 || ad<2.6) && (player.invuln||0)<=0.4;
  if(e.vx && Math.sign(e.vx)!==e.sd && e.ds==="run"){ e.sd=Math.sign(e.vx); go("pant"); }      /* an edge or a wall */
  if(e.ds==="walk"){ e.sd=Math.sign(e.vx)||e.sd; if(cx-e.home>e.rg) e.sd=-1; else if(cx-e.home<-e.rg) e.sd=1; e.vx=e.sd*46; if(sees && e.cool<=0){ go("spot"); e.sd=Math.sign(dx)||e.sd; bdS(e,"hedgeHuff",0,0.3); } else if(e.stT>e.nx){ go("idle"); e.nx=1.6+Math.random()*1.2; } }
  else if(e.ds==="idle"){ e.vx=0; if(sees && e.cool<=0){ go("spot"); e.sd=Math.sign(dx)||e.sd; bdS(e,"hedgeHuff",0,0.3); } else if(e.stT>e.nx){ go("walk"); e.nx=2.5+Math.random()*3; if(Math.random()<0.4) e.sd=-e.sd; } }
  else if(e.ds==="spot"){ e.vx=0; if(e.stT>1.06){ e.sd=Math.sign(dx)||e.sd; go("run"); } }
  else if(e.ds==="run"){ const k=Math.min(1,e.stT/0.35); e.vx=e.sd*(60+125*k); if(S && dx*e.sd>0 && ad<1.95 && Math.abs(dy)<2.2) { go("swipe"); e.did=0; } else if(e.stT>2.3 || dx*e.sd<-1.2*TILE) go("pant"); }
  else if(e.ds==="swipe"){ const u=e.stT/0.833; e.vx=u<0.3 ? e.vx*Math.exp(-dt*6) : u<0.5 ? e.sd*90 : e.vx*Math.exp(-dt*12);
    if(!e.did && u>0.38 && u<0.62 && S && dx*e.sd>-0.3*TILE && ad<1.75 && dy>-1.5 && dy<0.8 && (player.invuln||0)<=0 && !(player.rolling>0) && !player.launched){ e.did=1; hurt(); player.vx=e.sd*300; player.vy=-300; player.grounded=false; } if(u===u && u>0.4 && !e.sw){ e.sw=1; bdS(e,"woosh",0,0.2); } if(u>=1){ e.sw=0; go(e.did ? "laugh" : "pant"); } }
  else if(e.ds==="laugh"){ e.vx=0; if(e.stT>2.2){ e.cool=1.2; go("walk"); } }
  else if(e.ds==="pant"){ e.vx*=Math.exp(-dt*7); if(e.stT>1.7){ e.cool=0.5; go("walk"); e.nx=3; } }
  else if(e.ds==="dazed"){ e.vx=0; if(e.stT>2.1){ e.cool=0; go("spot"); e.sd=Math.sign(dx)||e.sd; } }
  const thr=S && (player.rolling>0 || player.launched) && ad<5 && dx*e.sd>0;
  e.ex = e.ds==="dazed" ? (e.stT<0.5 ? "Wince" : "Sleepy") : thr && e.ds!=="run" ? "Scared" : e.ds==="spot" ? (e.stT<0.3 ? "Surprised" : "Angry") : e.ds==="run" ? "Angry" : e.ds==="swipe" ? "Angry" : e.ds==="laugh" ? "Joy" : e.ds==="pant" ? "Sad" : e.ds==="idle" ? "Curious" : "Smug";
  if(e.ds==="dazed"){ e.lx=Math.cos(e.stT*7); e.ly=Math.sin(e.stT*7)*0.8; } else if(S && ad<9){ e.lx=0.5; e.ly=Math.max(-0.8,Math.min(0.8,-dy/3)); } else { e.lx=Math.sin(e.bdT*1.1)*0.8; e.ly=0; } }
/* he touched the ant. true: dealt with here */
function antHit(e, prevBottom, ey){ const dir=player.x+player.w/2<e.x+e.w/2 ? 1 : -1, roll=player.rolling>0 || player.launched, stomp=player.vy>0 && prevBottom<=ey+14;
  if(roll || stomp){ if(e.hitC && e.bdT-e.hitC<0.35) return true; e.hitC=e.bdT; if(stomp){ player.vy=STOMP_V; player.cuttable=false; squashKick(-10); sfx("stomp"); } else { squashKick(7); sfx("rollKill"); if(player.rolling>0){ player.vx=-dir*230; } } e.hp--; if(e.hp>0){ e.ds="dazed"; e.stT=0; e.vx=0; e.sq=1; } else bdKnock(e, stomp ? (player.dir||1) : dir); return true; }
  if(e.ds==="dazed" || e.ds==="pant" || e.ds==="laugh") return true;
  if(player.invuln<=0){ hurt(); e.ds="laugh"; e.stT=0; e.vx=0; } return true; }
/* DUO_END */
