    /* ---------------- (v1189) THE REMAKE: the inside, the woodpecker, the owl, the squirrels that throw, the lightning limb ---------------- */
    if(OT){ const T=TH.oak_tree, IN=P.inside, MT=OAKTREE_META;
      T.parts={}; for(const m of g.children) T.parts[m.userData.mat]=m;
      /* a piece of the tree on its own pivot (in the tree's space, tiles), so it can fall or crumble */
      const pivot=(names, px, pu, pz)=>{ const pg=new T3.Group(); pg.position.set(px, pu, pz||0); g.add(pg);
        for(const k of names){ const m=T.parts[k]; if(!m) continue; g.remove(m); m.position.set(-px, -pu, -(pz||0)); pg.add(m); } return pg; };
      /* the woodpecker's holds: each its own piece; the next one appears when the bird has drilled it */
      T.holds={}; for(const n in (MT.holds||{})){ const h=MT.holds[n], L_=ledges.find(l=>l.n===n); const pg=pivot(["hold_"+n], h.x, h.u, -h.d);
        T.holds[n]={pg, L:L_, st: n==="K1" ? "up" : "gone", t:0}; pg.visible = n==="K1";
        if(n!=="K1") for(let c=L_.x0;c<=L_.x1;c++) grids[1][L_.row][c]="."; }
      /* the lightning limb, on a pivot at its root end */
      { const lb=limbs.find(l=>l.n===P.struck); if(lb){ const pg=pivot(["limb_"+lb.n,"leaf_"+lb.n], lb._xr, -lb.row+0.3, 0); T.struck={pg, lb, st:"ok", t:0, on:0}; } }
      /* the birds and the thrown acorns, from Blender (rf3_oakbirds: oakbirds.py) */
      const BM={ owl_eyes:lit({vcol:true, glow:2.2}), default:lit({clay:1, vcol:true, gloss:0.3}) };
      const bird=(pre)=>{ const bg=xmModel("rf3_oakbirds", BM); if(!bg) return null; const G=new T3.Group(), parts={};
        for(const m of [...bg.children]){ const k=m.userData.mat; if(!k.startsWith(pre)){ continue; } m.frustumCulled=false; m.userData.noGround=true;
          const pv=OAKBIRDS_META[k]; if(pv){ const pg=new T3.Group(); pg.position.set(pv[0],pv[1],pv[2]); pg.add(m); G.add(pg); parts[k]=pg; } else { G.add(m); parts[k]=m; } }
        G.scale.setScalar(TL); scene.add(G); return {G, parts}; };
      T.owl=bird("owl_"); if(T.owl){ const o=MT.owl; T.owl.home=[o.x, o.u, o.d]; T.owl.G.position.set(o.x*TL, o.u*TL, -o.d*TL); T.owl.G.scale.setScalar(TL*0.82); T.owl.st="perch"; T.owl.t=0;
        T.owl.eyeG=[0,1].map(i=>{ const s=new T3.Sprite(new T3.SpriteMaterial({map:glowTex(), blending:T3.AdditiveBlending, depthWrite:false, transparent:true, color:0xffb040, opacity:0.75}));
          s.scale.set(2.2*TL, 2.2*TL, 1); scene.add(s); return s; });
        T.owl.pool=new T3.Sprite(new T3.SpriteMaterial({map:glowTex(), blending:T3.AdditiveBlending, depthWrite:false, transparent:true, color:0xffa850, opacity:0}));
        T.owl.pool.scale.set(7*TL, 6*TL, 1); scene.add(T.owl.pool); }
      T.wp=bird("wp_"); if(T.wp){ T.wp.G.scale.setScalar(TL*0.8); T.wp.at="K1"; T.wp.st="cling"; T.wp.t=0; }
      /* light through the ways in and out of the hollow, and the hollow's own dim glow */
      for(const [x,u,d,c,sc] of [[IN.doorOut.x, -IN.doorOut.row+1.3, 7.6, 0xbfd6ff, 5],[IN.x0+1.2, -IN.r1+2.5, 1.5, 0xffb070, 5]]){
        const s=new T3.Sprite(new T3.SpriteMaterial({map:glowTex(), blending:T3.AdditiveBlending, depthWrite:false, transparent:true, color:c, opacity:0.5})); s.scale.set(sc*TL, sc*TL, 1); s.position.set(x*TL, u*TL, -d*TL); scene.add(s); TH.oak.glow.push(s); }
      for(const l of ledges) if(l.kind==="gallery"){ const gs=new T3.Sprite(new T3.SpriteMaterial({map:glowTex(), blending:T3.AdditiveBlending, depthWrite:false, transparent:true, color:0x60ffd0, opacity:0.18}));
        gs.scale.set(5*TL, 3.5*TL, 1); gs.position.set((l.x0+l.x1+1)/2*TL, (-l.row-0.8)*TL, -(DB+0.5)*TL); scene.add(gs); TH.oak.glow.push(gs); }
      /* the squirrels that throw: his rigged Leaf Pile squirrel (lv_sq), one in each knothole, and its acorns (lv_acorn) */
      T.thr=(P.throwers||[]).map(q=>({q, st:"hide", t:Math.random()*2, cd:1+Math.random()*2, rise:0, pv:null}));
      T.nuts=[];
      fetch("models/lv_sq.json?v=7862", {cache:"no-cache"}).then(r=>r.ok?r.json():null).then(R=>{ if(!R || TH.oak_tree!==T) return;
        const b64=(s,Ty)=>{ const bs=atob(s), u=new Uint8Array(bs.length); for(let i=0;i<bs.length;i++) u[i]=bs.charCodeAt(i); return new Ty(u.buffer); };
        const P0=b64(R.P,Float32Array), N0=b64(R.N,Float32Array), UV=b64(R.UV,Float32Array), I=b64(R.I,Uint16Array), J=b64(R.J,Uint8Array), W_=b64(R.W,Float32Array), n=R.nv, nb=R.nb;
        const clips={}; for(const k in R.clips){ const c=R.clips[k]; clips[k]={nf:c.nf, m:b64(c.m,Float32Array)}; }
        const cv=document.createElement("canvas"); cv.width=cv.height=1024; const tx=new T3.CanvasTexture(cv); tx.flipY=false;
        const im=new Image(); im.onload=()=>{ try{ cv.getContext("2d").drawImage(im,0,0,1024,1024); tx.needsUpdate=true; }catch(e){} }; im.src="models/lv_sq.jpg?v=744";
        const mat=lit({clay:1, tex:tx, uvtex:true, bump:0.5, sheen:0.04, double:true, tint:[0.56,0.54,0.53]}), uvA=new T3.BufferAttribute(UV,2);
        const aao=new T3.BufferAttribute(new Float32Array(n).fill(1),1), acol=new T3.BufferAttribute(new Float32Array(n*3).fill(1),3), idx=new T3.BufferAttribute(I,1);
        for(const o of T.thr){ const g2=new T3.BufferGeometry(), p2=new Float32Array(P0), n2=new Float32Array(N0);
          g2.setAttribute("position", new T3.BufferAttribute(p2,3)); g2.setAttribute("normal", new T3.BufferAttribute(n2,3)); g2.setAttribute("auv", uvA); g2.setAttribute("uv", uvA);
          g2.setAttribute("aao", aao); g2.setAttribute("acol", acol); g2.setIndex(idx);
          const m2=new T3.Mesh(g2, mat); m2.frustumCulled=false; m2.userData.noGround=true; m2.scale.setScalar(TL*1.55*0.85); m2.position.y=0.97*TL*1.55*0.85;
          const pv=new T3.Group(); pv.add(m2); pv.visible=false; scene.add(pv); o.pv=pv; const M2=new Float32Array(nb*12); let last="";
          o.pose=(clip, ft)=>{ const c=clips[clip]; if(!c) return; const f=((ft%c.nf)+c.nf)%c.nf, f0=Math.floor(f), f1=(f0+1)%c.nf, a=f-f0, A=c.m, o0=f0*nb*12, o1=f1*nb*12;
            const key=clip+"|"+f.toFixed(2); if(key===last) return; last=key;
            for(let i=0;i<nb*12;i++) M2[i]=A[o0+i]*(1-a)+A[o1+i]*a;
            for(let v=0;v<n;v++){ let px=0, py=0, pz=0, nx=0, ny=0, nz=0; const x=P0[v*3], y=P0[v*3+1], z=P0[v*3+2], ax=N0[v*3], ay=N0[v*3+1], az=N0[v*3+2];
              for(let k=0;k<4;k++){ const w=W_[v*4+k]; if(w<=0) continue; const mm=J[v*4+k]*12;
                px+=w*(M2[mm]*x+M2[mm+1]*y+M2[mm+2]*z+M2[mm+3]); py+=w*(M2[mm+4]*x+M2[mm+5]*y+M2[mm+6]*z+M2[mm+7]); pz+=w*(M2[mm+8]*x+M2[mm+9]*y+M2[mm+10]*z+M2[mm+11]);
                nx+=w*(M2[mm]*ax+M2[mm+1]*ay+M2[mm+2]*az); ny+=w*(M2[mm+4]*ax+M2[mm+5]*ay+M2[mm+6]*az); nz+=w*(M2[mm+8]*ax+M2[mm+9]*ay+M2[mm+10]*az); }
              p2[v*3]=px; p2[v*3+1]=py; p2[v*3+2]=pz; const l=Math.hypot(nx,ny,nz)||1; n2[v*3]=nx/l; n2[v*3+1]=ny/l; n2[v*3+2]=nz/l; }
            g2.attributes.position.needsUpdate=true; g2.attributes.normal.needsUpdate=true; };
          o.pose("upright", 0); } }).catch(()=>{});
      fetch("models/lv_acorn.json?v=729", {cache:"no-cache"}).then(r=>r.ok?r.json():null).then(R=>{ if(!R || TH.oak_tree!==T) return;
        const b64=(s,Ty)=>{ const bs=atob(s), u=new Uint8Array(bs.length); for(let i=0;i<bs.length;i++) u[i]=bs.charCodeAt(i); return new Ty(u.buffer); };
        const geo=(D)=>{ const g3=new T3.BufferGeometry(), n=D.n; g3.setAttribute("position", new T3.BufferAttribute(b64(D.P,Float32Array),3)); g3.setAttribute("normal", new T3.BufferAttribute(b64(D.N,Float32Array),3));
          g3.setAttribute("acol", new T3.BufferAttribute(b64(D.C,Float32Array),3)); g3.setAttribute("aao", new T3.BufferAttribute(new Float32Array(n).fill(1),1)); g3.setAttribute("auv", new T3.BufferAttribute(new Float32Array(n*2),2));
          g3.setIndex(new T3.BufferAttribute(b64(D.I,Uint16Array),1)); return g3; };
        T.acornG=[geo(R.nuts), geo(R.caps)]; T.acornM=[lit({clay:1, vcol:true, bump:0.4, sheen:0.08}), lit({clay:1, vcol:true, bump:2.0, sheen:0.02})]; }).catch(()=>{});
      /* the fade the knotholes take him through */
      { let el=document.getElementById("oakFade"); if(!el){ el=document.createElement("div"); el.id="oakFade"; el.style.cssText="position:fixed;inset:0;background:#000;opacity:0;pointer-events:none;z-index:40;transition:none"; document.body.appendChild(el); } T.fadeEl=el; T.fade=0; T.door=null; }
    }
