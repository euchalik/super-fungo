      const B=MK_PARAMS.belt, by=B.row*TL; let ns=0; const SH=K.bsh||(K.bsh=[]);
      for(const it of G.items){ const id="i"+it.id; let g=K.live.get(id); if(!g){ g=K.take(it.k); K.live.set(id, g); } seen.add(id); const ph=it.M!==undefined, a=ph ? it.a : 0, H2=it.h/2;
        let x=ph ? it.px-H2*Math.sin(a) : it.x+it.w/2, y=-by+(ph ? it.py-H2*Math.cos(a) : 0), z=0, s=1, ry=it.rot, rz=-a, sq=ph ? it.sq : 0;
        if(it.drop<1){ const k=it.drop, e=k*k; y+=(1-e)*7*TL; z=(1-k)*3.0*TL; rz=(1-k)*0.35; }
        if(it.bag>0){ const k=Math.min(1, it.bag), e=k*k*(3-2*k), bx=B.bagAt[0]*TL, bz=-B.bagAt[1]*TL;
          x+= (bx-x)*e; z=bz*e; y+= Math.sin(k*Math.PI)*9*TL + e*4.5*TL; rz+=k*2.2; ry+=k*1.5; s=1-0.55*Math.max(0,(k-0.6)/0.4); }
        else { let m=SH[ns]; if(!m){ m=new T3.Mesh(new T3.PlaneGeometry(1,1), new T3.MeshBasicMaterial({ map:radTex(64,[[0,[6,6,8,235]],[0.5,[6,6,8,190]],[0.8,[6,6,8,60]],[1,[6,6,8,0]]]), transparent:true, depthWrite:false })); m.rotation.x=-Math.PI/2; m.renderOrder=3; m.userData.noGround=true; K.grp.add(m); SH.push(m); } ns++; const up=it.drop<1 ? (1-it.drop*it.drop)*7*TL : ph ? Math.max(0,it.py-(it.hh||H2)) : 0; m.visible=true; m.position.set(ph ? it.px : x, -by+2, 0); m.scale.set((it.hw||it.w/2)*2.5+up*0.4, TL*3.1, 1); m.material.opacity=0.85/(1+up/26); }
        g.position.set(x, y, z); g.rotation.set(0, 0, rz); g.rotation.order="ZYX"; g.rotation.y=ry; if(g.userData.inner) g.userData.inner.rotation.y=it.sp||0; g.scale.set(s*(1-0.45*sq), s*(1+sq), s*(1-0.45*sq)); }
      for(;ns<SH.length;ns++) SH[ns].visible=false;
