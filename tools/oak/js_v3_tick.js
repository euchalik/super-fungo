    /* (v1189) THE REMAKE, each frame */
    { const T=TH.oak_tree; if(T && T.parts){ const IN=P.inside, MT=OAKTREE_META, fx=(player.x+player.w/2)/TL, ff=(player.y+player.h)/TL;
      const inside = fx>IN.x0-3;
      /* ---- the knotholes: in at the bottom of the trunk's climb, out at the top of the hollow; a fade, and the camera goes with him ---- */
      const goDoor=(to, plane)=>{ T.door={t:0, to, plane}; window.__oakLock=1; };
      if(!T.door && state==="play"){
        const di=IN.doorIn, dout=IN.doorOut;
        if(player.plane===1 && player.grounded && Math.abs(ff-di.row)<0.4 && Math.abs(fx-di.x)<0.7) goDoor(di.to, 0);
        else if(player.plane===1 && player.grounded && Math.abs(ff-dout.row)<0.4 && Math.abs(fx-dout.x)<0.7) goDoor(dout.to, 1); }
      if(T.door){ const D_=T.door; D_.t+=dt;
        if(D_.t<0.42){ T.fade=Math.min(1, D_.t/0.4); player.vx*=0.8; }
        else if(!D_.done){ D_.done=1; const [tx,trow]=D_.to;
          player.x=tx*TILE-player.w/2; player.y=trow*TILE-player.h-1; player.vx=0; player.vy=0; player.plane=D_.plane; grid=grids[D_.plane]; player.shiftT=0; player.leap=null;
          player.handX=player.x+player.w/2; player.handY=player.y+player.h*0.5;
          if(D_.plane===1){ player.backSafe={x:player.x, y:player.y}; player.backY=player.y+player.h; }
          checkpoint={x:player.x, y:player.y, plane:D_.plane};
          cam.x=player.x+player.w/2-cam.vw/2; cam.y=player.y+player.h/2-cam.vh*0.56; T.camI=null; }
        else { T.fade=Math.max(0, 1-(D_.t-0.42)/0.5); if(D_.t>0.95){ T.door=null; window.__oakLock=0; } } }
      if(T.fadeEl) T.fadeEl.style.opacity=T.fade.toFixed(3);
      /* ---- inside: a wide lens close in, the camera inside the hollow with him (its walls are all round it) ---- */
      if(inside){ const cxw=Math.max(IN.cx-5.5, Math.min(IN.cx+5.5, fx)), cyw=Math.max(-IN.r1+5.5, Math.min(-IN.r0-6.0, -ff+1.6));
        const want=[cxw, -8.6, cyw+0.6, cxw, 3.0, cyw-0.2];
        if(!T.camI) T.camI=want.slice(); for(let i=0;i<6;i++) T.camI[i]+=(want[i]-T.camI[i])*Math.min(1, dt*4);
        const c=T.camI; window.__camOv={p:[c[0],c[1],c[2]], l:[c[3],c[4],c[5]], fov:68}; T.camWasIn=1;
        if(O.rain) for(const r of O.rain) r.s.visible=false; }
      else if(T.camWasIn){ T.camWasIn=0; window.__camOv=null; T.camI=null; if(O.rain) for(const r of O.rain) r.s.visible=true; }
      /* ---- the woodpecker: clinging beside the hold you're heading for; when you land on one it hops up to the next and
         drills it (the hold appears when it is done); the holds you've left crumble ---- */
      const ord=P.woodpecker.holds, HD=T.holds;
      for(const n of ord){ const h=HD[n], L_=h.L; h.t+=dt;
        const on=player.plane===1 && player.grounded && Math.abs(ff-L_.row)<0.4 && fx>L_.x0-0.3 && fx<L_.x1+1.3;
        if(h.st==="up" && on){ h.st="stood"; h.t=0; const i=ord.indexOf(n); if(i<ord.length-1 && HD[ord[i+1]].st==="gone" && T.wp && T.wp.at===n){ T.wp.next=ord[i+1]; T.wp.st="hop"; T.wp.t=0; } }
        if(h.st==="stood" && h.t>1.5){ h.st="crumble"; h.t=0; for(let c=L_.x0;c<=L_.x1;c++) grids[1][L_.row][c]="."; if(typeof sfx==="function") sfx("crunch"); }
        if(h.st==="crumble"){ const k=h.t; h.pg.position.y=MT.holds[n].u-0.5*9*k*k; h.pg.rotation.z=k*1.5; h.pg.rotation.x=k*0.8; if(k>1.2){ h.pg.visible=false; h.st="gone"; h.t=0; } }
        if(h.st==="gone" && h.regrow && h.t>5 && !on && Math.abs(ff-L_.row)>3){ h.regrow=0; h.st="up"; h.pg.visible=true; h.pg.position.y=MT.holds[n].u; h.pg.rotation.set(0,0,0); for(let c=L_.x0;c<=L_.x1;c++) grids[1][L_.row][c]="="; }
        if(h.st==="gone" && n!==ord[0] && T.wp && T.wp.done && T.wp.done[n]) h.regrow=1;
        if(n===ord[0] && h.st==="gone") h.regrow=1; }
      if(T.wp){ const W_=T.wp, at=MT.holds[W_.st==="hop"||W_.st==="drill" ? W_.next : W_.at]; W_.t+=dt; W_.done=W_.done||{};
        const spot=(h)=>[h.x+2.4, h.u+0.4, h.d-1.15];
        let p=spot(MT.holds[W_.at]);
        if(W_.st==="hop"){ const a=spot(MT.holds[W_.at]), b=spot(MT.holds[W_.next]), k=Math.min(1,W_.t/0.7), e=k*k*(3-2*k);
          p=[a[0]+(b[0]-a[0])*e, a[1]+(b[1]-a[1])*e+Math.sin(k*Math.PI)*1.2, a[2]+(b[2]-a[2])*e];
          for(const s of [-1,1]){ const wg=W_.parts["wp_wing"+(s<0?"L":"R")]; if(wg) wg.rotation.z=s*(0.3+0.9*Math.abs(Math.sin(W_.t*22))); }
          if(k>=1){ W_.st="drill"; W_.t=0; W_.at=W_.next; } }
        else { for(const s of ["L","R"]){ const wg=W_.parts["wp_wing"+s]; if(wg) wg.rotation.z*=0.8; } }
        if(W_.st==="drill"){ const hg=W_.parts.wp_head; if(hg) hg.rotation.x=-0.55*Math.max(0,Math.sin(W_.t*34));
          if(W_.t>0.9){ const h=HD[W_.at], L_=h.L; h.st="up"; h.t=0; h.pg.visible=true; h.pg.position.y=MT.holds[W_.at].u; h.pg.rotation.set(0,0,0); for(let c=L_.x0;c<=L_.x1;c++) grids[1][L_.row][c]="="; W_.done[W_.at]=1; W_.st="cling"; W_.t=0; } }
        if(W_.st==="cling"){ const hg=W_.parts.wp_head; if(hg) hg.rotation.x = (Math.sin(t*0.7)>0.85) ? -0.5*Math.max(0,Math.sin(t*30)) : hg.rotation.x*0.85; }
        W_.G.position.set(p[0]*TL, p[1]*TL, -p[2]*TL); W_.G.rotation.set(0, -0.35, 0); }
      /* ---- the lightning limb: stand on it and the storm finds it: a flash, it cracks, it shakes, it goes ---- */
      if(T.struck){ const S=T.struck, lb=S.lb; S.t+=dt;
        const on=player.plane===0 && player.grounded && Math.abs(ff-lb.row)<0.5 && fx>lb.x0-0.2 && fx<lb.x1+1.2;
        S.on = on ? S.on+dt : 0;
        if(S.st==="ok" && S.on>0.55){ S.st="hit"; S.t=0; const F=O.flash; if(F){ F.t=0; F.s=0; F.thunder=0.05; } if(O.bolt){ O.bolt.position.set((lb.x0+lb.x1)/2*TL, (-lb.row+40)*TL, -12*TL); } }
        if(S.st==="hit"){ S.pg.rotation.z=Math.sin(S.t*55)*0.015*(1+S.t*2); if(S.t>0.85){ S.st="fall"; S.t=0; for(let c=lb.x0;c<=lb.x1;c++) grids[0][lb.row][c]="."; if(typeof sfx==="function") sfx("crunch"); } }
        if(S.st==="fall"){ const k=S.t, sg=(lb._xt>lb._xr)?-1:1; S.pg.rotation.z=sg*Math.min(1.3, k*k*1.6); S.pg.position.y=(-lb.row+0.3)-Math.max(0,k-0.5)**2*20;
          if(k>2.5){ S.st="gone"; S.t=0; S.pg.visible=false; } }
        if(S.st==="gone" && S.t>8 && Math.abs(ff-lb.row)>9){ S.st="ok"; S.pg.visible=true; S.pg.rotation.set(0,0,0); S.pg.position.y=-lb.row+0.3; for(let c=lb.x0;c<=lb.x1;c++) grids[0][lb.row][c]="="; } }
      /* ---- the owl in the dark: it watches him (head turns, eyes glow, their light falls around him); run near it and it
         comes off the perch, swoops across at him and back ---- */
      if(T.owl){ const W_=T.owl, h=W_.home, hd=W_.parts.owl_head, ey=W_.parts.owl_eyes; W_.t+=dt;
        const dx=fx-h[0], dy=ff+h[1], near=inside && Math.abs(dx)<14 && Math.abs(dy)<12;
        const yaw=Math.max(-1.2, Math.min(1.2, Math.atan2(dx, 6)));
        if(hd){ hd.rotation.y+=(yaw-hd.rotation.y)*Math.min(1,dt*3); if(ey) ey.rotation.y=hd.rotation.y; }
        const loud = near && player.grounded && Math.abs(player.vx)>200 && Math.abs(dx)<9;
        if(W_.st==="perch"){ W_.G.position.set(h[0]*TL, h[1]*TL, -h[2]*TL); W_.loudT = loud ? (W_.loudT||0)+dt : 0;
          for(const s of ["L","R"]){ const wg=W_.parts["owl_wing"+s]; if(wg) wg.rotation.z*=0.85; }
          if(W_.loudT>0.6 && W_.t>4){ W_.st="swoop"; W_.t=0; W_.tgt=[fx, -ff+0.6]; W_.hit=0; } }
        if(W_.st==="swoop"){ const k=Math.min(1, W_.t/1.7), a=[h[0],h[1]+3,h[2]], b=[W_.tgt[0], W_.tgt[1]-1.2, 0.3], c=[W_.tgt[0]-(dx>0?-9:9), W_.tgt[1]+6, 1.0];
          const q=(1-k)*(1-k), r=2*k*(1-k), s=k*k, pos=[a[0]*q+b[0]*r+c[0]*s, a[1]*q+b[1]*r+c[1]*s, a[2]*q+b[2]*r+c[2]*s];
          W_.G.position.set(pos[0]*TL, (pos[1]-3)*TL, -pos[2]*TL);
          for(const sd of [-1,1]){ const wg=W_.parts["owl_wing"+(sd<0?"L":"R")]; if(wg) wg.rotation.z=sd*(1.2+0.7*Math.sin(W_.t*9)); }
          if(!W_.hit && Math.abs(pos[0]-fx)<1.4 && Math.abs((pos[1]-1.5)+ff)<1.6 && !(player.invuln>0)){ W_.hit=1; hurt(false); }
          if(k>=1){ W_.st="back"; W_.t=0; W_.from=pos; } }
        if(W_.st==="back"){ const k=Math.min(1, W_.t/1.4), e=k*k*(3-2*k), f=W_.from;
          W_.G.position.set((f[0]+(h[0]-f[0])*e)*TL, ((f[1]-3)+(h[1]-(f[1]-3))*e)*TL, -(f[2]+(h[2]-f[2])*e)*TL);
          for(const sd of [-1,1]){ const wg=W_.parts["owl_wing"+(sd<0?"L":"R")]; if(wg) wg.rotation.z=sd*(1.0+0.6*Math.sin(W_.t*9))*(1-e); }
          if(k>=1){ W_.st="perch"; W_.t=0; W_.loudT=0; } }
        /* the eyes' glow, and the warm light they throw round him when it's watching */
        const sc=W_.G.scale.x/TL, gp=W_.G.position, yv=hd?hd.rotation.y:0;
        W_.eyeG.forEach((s,i)=>{ const ex=(i?0.66:-0.66)*sc, ez=1.3*sc; s.position.set(gp.x+(ex*Math.cos(yv)+ez*Math.sin(yv))*TL, gp.y+6.65*sc*TL, gp.z+(-ex*Math.sin(yv)+ez*Math.cos(yv))*TL);
          s.material.opacity = inside ? 0.8 : 0; s.visible=inside; });
        W_.pool.position.set(fx*TL, (-ff+1.0)*TL, -1.2*TL); W_.pool.material.opacity += ((near && W_.st==="perch" ? 0.35 : 0)-W_.pool.material.opacity)*Math.min(1,dt*2); W_.pool.visible=inside; }
      /* ---- the squirrels in their knotholes: up when he comes along, a wind-up, and an acorn straight at him ---- */
      for(const o of T.thr){ const q=o.q; o.t+=dt; o.cd-=dt; if(!o.pv) continue;
        const dx=fx-q.x, du=(-ff+0.6)-q.u, near=!inside && player.plane===0 && Math.abs(dx)<11 && Math.abs(du)<7;
        if(o.st==="hide"){ if(near && o.cd<=0){ o.st="peek"; o.t=0; } }
        else if(o.st==="peek"){ if(o.t>0.4){ o.st="wind"; o.t=0; if(typeof sfx==="function") sfx("chitter"); } }
        else if(o.st==="wind"){ if(o.t>0.72){ o.st="throw"; o.t=0;
            const sx=q.x+q.side*0.5, su=q.u+0.9, tx2=fx+player.vx/TILE*0.4, tu=-ff+0.7, L2=Math.hypot(tx2-sx,tu-su)||1, sp=9;
            T.nuts.push({x:sx, u:su, vx:(tx2-sx)/L2*sp, vu:(tu-su)/L2*sp, t:0, g:null}); if(typeof sfx==="function") sfx("woosh"); } }
        else if(o.st==="throw"){ if(o.t>0.6){ o.st=near ? "wind" : "duck"; o.t=0; o.cd=1.6; } }
        else if(o.st==="duck"){ if(o.t>0.35){ o.st="hide"; o.t=0; o.cd=2.5; } }
        const want=(o.st==="hide"||o.st==="duck")?0:1; o.rise+=(want-o.rise)*Math.min(1,dt*7);
        o.pv.visible=o.rise>0.03;
        if(o.pv.visible){ const dT=O.frontAt(q.x,q.u)-0.9; o.pv.position.set((q.x)*TL, (q.u-1.5+1.4*o.rise)*TL, -(dT)*TL); o.pv.rotation.set(0, Math.atan2(-q.side*0.0+dx, 4)*0.6, 0);
          if(o.st==="wind") o.pose("pitch", Math.min(13.5, o.t/0.72*13.5)); else if(o.st==="throw") o.pose("pitch", Math.min(23, 13.5+o.t/0.5*9.5)); else o.pose("upright", t*24); } }
      for(let i=T.nuts.length-1;i>=0;i--){ const a=T.nuts[i]; a.t+=dt; a.x+=a.vx*dt; a.u+=a.vu*dt; a.vu-=dt*1.5;
        if(!a.g && T.acornG){ const G=new T3.Group(); G.add(new T3.Mesh(T.acornG[0], T.acornM[0]), new T3.Mesh(T.acornG[1], T.acornM[1])); G.children.forEach(m=>{ m.frustumCulled=false; m.userData.noGround=true; }); G.scale.setScalar(TL*2.0); scene.add(G); a.g=G; }
        if(a.g){ a.g.position.set(a.x*TL, a.u*TL, -0.1*TL); a.g.rotation.set(0,0,a.t*12); }
        const hit=Math.abs(a.x-fx)<0.55 && Math.abs(a.u-(-ff+0.6))<0.75 && player.plane===0;
        if(hit && !(player.invuln>0)){ hurt(false); }
        if(hit || a.t>3){ if(a.g) scene.remove(a.g); T.nuts.splice(i,1); } }
    } }
