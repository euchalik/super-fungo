/* SAND_BEGIN  (v1276, Eric: "Add ants to it, and have them be like hiding in the sand and they jump out")
   One more habit for the ant, on any level with loose ground: antxAdd(x, row, {k:"dig"}).
   He sits buried to the eyes in a heap of sand, watching. Come close and he ducks, the heap shivers, and he bursts out in front of you; {late:1} lets you walk by first and comes up behind.
   Then he is the ordinary ant. Lose him and he digs himself in again where he stands. Land on the heap, or roll through it, and he pops out sitting in stars. */
const DIG={ EYES:0.60, TIPS:1.02, UNDER:2.10, OUT:0.08, LAND:0.72, LEN:1.0, TOP:2.4, bits:[] }; window.DIG=DIG;
function digSpray(x, y, n, up, dir){ DIG.bits.push({ x, y, n, up, dir:dir||0 }); }
function digTick(e, dt){ const A=e.ax, cx=e.x+e.w/2, foot=e.y+e.h, px=player.x+player.w/2, pf=player.y+player.h, dx=px-cx, ad=Math.abs(dx)/TILE, dy=(pf-foot)/TILE, S=player.plane===0 && !player.dead && state==="play", go=(s)=>{ e.pds=e.ds; e.ds=s; e.stT=0; }, ease=(v,k)=>{ e.hy+=(-v*TILE-e.hy)*Math.min(1,dt*k); }; e.stT=(e.stT||0)+dt; e.dg=A; if(e.hy===undefined) e.hy=-DIG.EYES*TILE; if(A.mx===undefined){ A.mx=cx; A.md=1; }
  if(e.ds==="hide"){ e.vx=0; const near=S && ad<11 && Math.abs(dy)<5; ease(near ? DIG.EYES : DIG.TIPS, 5); if(near && ad>0.5) e.sd=Math.sign(dx)||e.sd; A.md=Math.min(1,A.md+dt*3);
    const on=S && Math.abs(dy)<2.6 && !player.onVine && (player.invuln||0)<=0.3 && e.stT>0.5, cl=-player.vx*Math.sign(dx)/TILE; let trig=false;
    if(!on || ad>7){ A.wt=0; if(ad>7) A.sd0=0; } else { A.wt=(A.wt||0)+dt; if(!A.sd0 && ad>0.8) A.sd0=Math.sign(dx); if(A.late) trig=(Math.sign(dx)!==A.sd0 && ad>1.5) || (A.wt>3.2 && ad<4); else trig=ad<3.3+Math.max(0,Math.min(9,cl))*0.34 || (A.wt>3.2 && ad<6); }
    if(trig){ A.sd0=0; A.wt=0; go("duck"); } }
  else if(e.ds==="duck"){ e.vx=0; ease(DIG.UNDER, 17); if(e.stT>0.44){ go("burst"); A.up=0; A.dn=0; A.got=0; const d=Math.sign(dx)||e.sd, to=px+Math.max(-200,Math.min(200,player.vx))*0.40-d*1.25*TILE; e.sd=d; A.vx=Math.max(-3.4,Math.min(3.4,(to-cx)/TILE))*TILE/(DIG.LAND-DIG.OUT); } }
  else if(e.ds==="burst"){ const T=DIG.LAND-DIG.OUT, y0=-1.75, a=Math.sqrt(DIG.TOP-y0), g=2*Math.pow((a+Math.sqrt(DIG.TOP))/T,2), s=Math.max(0,Math.min(T,e.stT-DIG.OUT)), h=y0+a*Math.sqrt(2*g)*s-0.5*g*s*s; e.hy=(e.stT<DIG.OUT ? Math.max(-DIG.UNDER,y0-0.2) : e.stT>=DIG.LAND ? 0 : h)*TILE; e.vx=e.stT>DIG.OUT+0.05 && e.stT<DIG.LAND ? A.vx : 0;
    if(!A.up && e.hy>-1.1*TILE){ A.up=1; A.md=0; A.cr=0.001; digSpray(A.mx, foot, 20, 1, Math.sign(A.vx)); bdS(e,"woosh",0,0.1); if(ad<8) cam.shake=Math.max(cam.shake||0,0.18); } if(!A.dn && e.stT>=DIG.LAND){ A.dn=1; e.sq=0.8; digSpray(cx, foot, 4, 0.35, 0); }
    if(e.stT>=DIG.LEN){ e.hy=0; e.ax=null; e.home=e.x+e.w/2; e.nx=2.5; e.cool=0; e.sd=Math.sign(dx)||e.sd; if(A.got) go("laugh"); else { go(A.met ? "run" : "spot"); A.met=1; } } }
  else if(e.ds==="dig"){ e.vx=0; const u=Math.min(1,e.stT/1.25), k=Math.max(0,(u-0.18)/0.82); e.hy=-DIG.UNDER*k*k*(3-2*k)*TILE; A.mx=cx; A.cr=0; A.md=0.25+0.75*u; A.sp=(A.sp||0)-dt; if(A.sp<=0 && u<0.9){ A.sp=0.13; digSpray(cx-e.sd*0.35*TILE, foot, 3, 0.45, -e.sd); } if(u>=1){ go("hide"); A.sd0=0; A.wt=0; } }
  else { e.hy=-DIG.UNDER*TILE; go("hide"); }
  e.ex= e.ds==="hide" ? (ad<11 ? (e.stT%4.5>3 ? "Curious" : "Smug") : "Neutral") : e.ds==="duck" ? "Blink" : e.ds==="burst" ? (e.stT<0.4 ? "Excited" : "Angry") : "Angry"; e.lx=e.ds==="hide" && ad<11 ? 0.5 : 0; e.ly=e.ds==="hide" ? 0.25 : 0; }
/* out of the sand, nobody left to chase: back in. true: he has started digging */
function digBack(e, dt){ const A=e.dg; if(A.cr>0) A.cr+=dt; if(e.hy){ const up=e.hy<0; e.hv=up ? 0 : (e.hv||0)-1700*dt; e.hy=up ? Math.min(0,e.hy+dt*240) : Math.max(0,e.hy+e.hv*dt); if(e.hy===0) e.hv=0; } const cx=e.x+e.w/2, ad=Math.abs(player.x+player.w/2-cx)/TILE, dy=Math.abs(player.y+player.h-e.y-e.h)/TILE; A.lone=(ad>6.5 || dy>3.2 || player.plane!==0) ? (A.lone||0)+dt : 0;
  if((e.ds==="walk" || e.ds==="idle") && A.lone>1.1 && !spores.some(s=>s.plane===0 && !s.hid && Math.abs(s.x-cx)<0.9*TILE && Math.abs(s.y-e.y-e.h)<2*TILE)){ A.lone=0; A.sp=0; e.ax=A; e.ds="dig"; e.stT=0; e.vx=0; return true; } return false; }
/* touched while he is at it. true: dealt with */
function digHit(e, prevBottom, ey){ const A=e.ax, roll=player.rolling>0 || player.launched, stomp=player.vy>0 && prevBottom<=ey+14, foot=e.y+e.h;
  if(roll || stomp){ if(e.ds==="hide" || e.ds==="duck"){ A.md=0; A.cr=0.001; e.hy=-0.8*TILE; digSpray(A.mx, foot, 14, 0.7, 0); } e.ax=null; e.home=e.x+e.w/2; e.vx=0; return false; }
  if(e.ds==="burst" && !A.got && e.stT<DIG.LAND+0.1 && player.invuln<=0){ A.got=1; hurt(); } return true; }
/* SAND_END */
