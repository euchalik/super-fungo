/* (v1271, Eric: "all the objects need some bump and jump physics when running into them. The cans should be knockable over with enough force but other just some interaction") Each grocery is
   a real body on the belt: its corners meet the belt, so it rocks, hops and slides. Run into one and it is shoved, tips and settles back; land on one and it gives. Cans have no such manners:
   hit one at a run (or rolling, or with something the ant threw) and it goes over, clatters, and stays down. */
const BPH={ /* weight, give (1 = springy), sound */ can:[0.8,0,1], soda:[0.6,0,1], eggs:[0.7,0.15,0], cheese:[1.5,0.2,0], bread:[0.6,1,0], donuts:[0.9,0.2,0], ketchup:[0.9,0.2,0], pbjar:[1.2,0,0.5], jam:[1.3,0,0.8], tub:[1.3,0,0.2], tpack:[0.5,1,0], netbag:[1.8,0.35,0], sixpack:[2.2,0,1], chips:[0.4,0.8,0], pine:[1.6,0.1,0], cereal:[0.7,0.1,0.2], milk:[1.6,0.05,0.1], pizza:[0.8,0.1,0.2] };
function bpInit(it){ const q=BPH[it.k]||[1,0,0]; it.M=q[0]; it.soft=q[1]; it.snd=q[2]; it.tin=it.k==="can"||it.k==="soda"; it.px=it.x+it.w/2; it.py=it.h/2; it.a=0; it.vx=0; it.vy=0; it.va=0; it.sq=0; it.sv=0; it.sp=0; it.spv=0; it.hit=0; it.cr=Math.atan(it.w/it.h); }
function bpBox(it){ const c=Math.abs(Math.cos(it.a)), s=Math.abs(Math.sin(it.a)); it.hw=it.w/2*c+it.h/2*s; it.hh=it.h/2*c+it.w/2*s; }
/* a knock: s which way, f how hard (px/s) */
function bpKick(it, s, f, roll){ const q=f/250, near=Math.abs(it.px-player.x-player.w/2)<12*TILE; it.hit=0.24; it.wake=1; if(it.tin && it.py-it.hh>6){ it.vx+=s*f*0.25; return; }
  if(it.tin && (q>0.70 || roll)){ const down=Math.abs(Math.sin(it.a))>0.7; it.vx=s*Math.min(300,f*(down ? 0.75 : 0.62)+40); it.vy=Math.max(it.vy,(down ? 90 : 130)+110*Math.min(1.6,q)+(roll ? 130 : 0)); it.va=s*(down ? (roll ? 6 : 0.6) : 4.6+2.2*Math.min(1.6,q)); it.spv=s*7*q; if(near){ sfx("rattle",0,0.15); MK.fx.push({k:"set", x:it.px, y:0}); } }
  else { it.vx+=s*f*0.62/(0.45+it.M); it.vy=Math.max(it.vy,(45+95*q)/(0.55+0.45*it.M)+(roll ? 45 : 0)); it.va+=s*Math.min(2.1,(0.7+1.7*q)/(0.6+0.4*it.M)); it.sv-=(0.7+1.6*it.soft)*q; if(near) sfx("clack",0.15+0.6*it.snd,0.09); } }
function bpStep(it, dt, v){ it.hit=Math.max(0,it.hit-dt); it.sv+=(-it.sq*(300-170*it.soft)-it.sv*(15-8*it.soft))*dt; it.sq=Math.max(-0.35,Math.min(0.25,it.sq+it.sv*dt)); it.sp+=it.spv*dt; it.spv*=Math.exp(-2.6*dt); it.px+=v*dt;
  if(!it.wake) return; const n=Math.max(1,Math.ceil(dt*240)), h=dt/n, W=it.w/2, H=it.h/2, I=(it.w*it.w+it.h*it.h)/12, mu=it.tin ? 0.20 : 0.26;
  for(let k=0;k<n;k++){ it.vy-=1700*h; it.px+=it.vx*h; it.py+=it.vy*h; it.a+=it.va*h; const c=Math.cos(it.a), s=Math.sin(it.a); let pen=0;
    if(!it.tin){ it.va-=it.a*70*h; const L=it.cr*0.55; if(Math.abs(it.a)>L){ it.a=Math.sign(it.a)*L; if(it.va*it.a>0) it.va*=-0.25; } }
    for(let q=0;q<4;q++){ const x0=q&1 ? W : -W, y0=q&2 ? H : -H, x=x0*c+y0*s, y=-x0*s+y0*c, p=it.py+y; if(p>=0) continue; pen=Math.max(pen,-p); const vn=it.vy-it.va*x; if(vn<0){ const e=vn<-90 ? 0.24 : 0, jn=-(1+e)*vn/(1+x*x/I); it.vy+=jn; it.va-=x*jn/I; if(vn<-150 && it.snd>0.4 && Math.abs(it.px-player.x)<12*TILE) sfx("clack",Math.min(1,-vn/400),0.07);
        const vt=it.vx+it.va*y; let jt=-vt/(1+y*y/I); const m=mu*jn; jt=Math.max(-m,Math.min(m,jt)); it.vx+=jt; it.va+=y*jt/I; } }
    if(pen>0) it.py+=pen*0.6; it.va*=1-0.9*h; }
  const r=Math.round(it.a/(Math.PI/2))*(Math.PI/2); if(Math.abs(it.a-r)<0.035 && Math.abs(it.va)<0.5 && Math.abs(it.vy)<26 && Math.abs(it.vx)<9){ it.a=r; bpBox(it); if(Math.abs(it.py-it.hh)<2.5){ it.py=it.hh; it.va=it.vy=it.vx=0; it.wake=0; } } }
function beltTick(dt, P, onPath, foot){ const B=P.belt, bx0=B.x0*TILE, bx1=B.x1*TILE, by=B.row*TILE, v=B.v*TILE, L=[]; let on=null, rolly=player.rolling>0 || MK.rollGrace>0;
  for(const it of MK.items){ if(it.M===undefined) bpInit(it); if(it.bag>0){ it.bag+=dt/0.75; continue; }
    if(it.drop<1){ it.drop=Math.min(1,it.drop+dt/0.34); if(it.drop>=1){ it.wake=1; it.vy=60; it.va=((it.id*37)%5-2)*0.35; it.sv=-1.6*(0.4+it.soft); if(Math.abs(player.x-it.px)<14*TILE) sfx("clack",0,0.1); } continue; }
    bpStep(it, dt, v); bpBox(it); if(it.px-it.hw<bx0){ it.px=bx0+it.hw; if(it.vx<0) it.vx*=-0.3; } if(it.px>=bx1){ it.bag=0.001; continue; } L.push(it); }
  /* they jostle each other */
  L.sort((a,b)=>a.px-b.px); for(let k=0;k<2;k++) for(let i=0;i+1<L.length;i++){ const a=L[i], b=L[i+1], o=a.px+a.hw-(b.px-b.hw); if(o<=0) continue; const s=1/a.M+1/b.M; a.px-=o/a.M/s; b.px+=o/b.M/s; const rv=a.vx-b.vx; if(rv>0){ const j=1.25*rv/s; if(rv>70 && a.hit<=0 && b.hit<=0){ if(a.vx>-b.vx) bpKick(b,1,rv,0); else bpKick(a,-1,rv,0); } a.vx-=j/a.M; b.vx+=j/b.M; a.wake=b.wake=1; } }
  /* what the ant throws knocks them too */
  for(const o of MK.rollers){ if(!o.th || o.boom || o.dead>0) continue; for(const it of L){ if(o.hitI===it.id || Math.abs(o.x-it.px)>it.hw+o.r*0.8 || Math.abs(o.y-(by-it.py))>it.hh+o.r*0.8) continue; o.hitI=it.id; bpKick(it, Math.sign(o.vx)||1, Math.min(330,Math.abs(o.vx)+60), 0); o.vx*=-0.35; o.vy=-220; } }
  if(onPath) for(const it of L){ const ix0=it.px-it.hw, ix1=it.px+it.hw, top=by-it.py-it.hh; if(player.x+player.w<=ix0+1 || player.x>=ix1-1 || foot<=top-0.5 || player.y>=by) continue;
    if(player.vy>=-Math.max(0,it.vy) && foot-top < 13+Math.max(0,player.vy)*dt*1.6+Math.max(0,it.vy)*dt*2){      /* onto its top: it gives, and carries him */
      const vy=player.vy, new_=MK.onItem!==it.id && !player.grounded; player.y=top-player.h; if(new_){ const off=Math.max(-1,Math.min(1,(player.x+player.w/2-it.px)/it.hw)); it.sv-=(0.9+2.6*it.soft)*Math.min(1,vy/600); if(Math.abs(Math.cos(it.a))>0.9 || !it.tin){ it.wake=1; it.va+=off*Math.min(1.5,vy/420)/(0.6+0.5*it.M); } if(vy>160) sfx("clack",0.1+0.5*it.snd,0.12);
        if(it.soft>0.7 && vy>170){ player.vy=-Math.min(620,250+vy*0.55); player.grounded=false; squashKick(9); on=null; continue; } squashKick(-5); }
      player.vy=0; player.grounded=true; player.coyote=Math.max(player.coyote||0, COYOTE); player.launched=false; player.x+=(v+it.vx)*dt; on=it; }
    else { const s=player.x+player.w/2<it.px ? 1 : -1, cl=(player.vx-it.vx)*s;
      if(cl>45 && it.hit<=0){ const f=Math.abs(cl); bpKick(it, s, f, rolly); squashKick(-5); if(rolly && it.M<1){ player.vx*=0.8; } else { player.vx=-s*Math.min(120,f*(0.10+0.22*it.M)); if(rolly && it.M>1.2) player.vx*=1.6; } }
      if(s>0) player.x=Math.min(player.x,it.px-it.hw-player.w-0.3); else player.x=Math.max(player.x,it.px+it.hw+0.3);
      if(player.vx*s>0){ const p=95/(0.6+0.55*it.M); if(it.vx*s<p){ it.vx+=(s*p-it.vx)*Math.min(1,dt*9); it.wake=1; } player.vx=s*Math.min(Math.abs(player.vx),Math.max(30,it.vx*s)); } } }
  for(const it of MK.items) if(it.M!==undefined && !it.bag) it.x=it.px-it.w/2;
  MK.items=MK.items.filter(it=>it.bag<1); return on; }
