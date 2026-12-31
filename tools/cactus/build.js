    /* ---------- the desert: one model, chunk by chunk; the blades he walks on are hinged at their hearts ---------- */
    { const CM=/*MARKS*/, set=xmModel("ct_set", new Proxy({}, {get:(o,k)=>typeof k==="string" ? ctMat(k.split("@")[0]) : undefined}));
      if(set){ const lv={}; for(const m of set.children.slice()){ const i=(m.userData.mat||"").indexOf("@"); if(i>0){ const nm=m.userData.mat.slice(i+1); set.remove(m); (lv[nm]=lv[nm]||[]).push(m); } }
        set.scale.setScalar(TL); set.traverse(o=>{ if(o.isMesh){ o.frustumCulled=true; if(o.userData.mat==="card") o.renderOrder=1; } }); scene.add(set);
        TH.ctSand={ src:{ mound:lv.mound, crater:lv.crater, crumb:lv.crumb }, live:new Map(), cr:[], pf:[] };
        for(const L of CM.leaves){ const piv=V3(L.piv[0]*TL, (L.piv[2]-GR)*TL, -L.piv[1]*TL), grp=new T3.Group(), hold=new T3.Group(); grp.position.copy(piv); hold.scale.setScalar(TL); hold.position.copy(piv).multiplyScalar(-1); grp.add(hold); for(const m of lv[L.nm]||[]) hold.add(m); scene.add(grp); PATHLEAF.push({grp, piv, c0:L.c0, c1:L.c1, row:L.row, y:0, v:0, on:false}); } }
      for(const f of CM.flowers) FLOWERS.push({p:[f.p[0], f.p[1], f.p[2]-GR], out:f.out}); for(const q of CM.perch) PERCH.push([q[0], q[1], q[2]-GR]); }
    for(const sp of SP) backGlint((sp.x0+sp.x1)/2, -sp.top+2.4, DB);
    climbSky(cols, CANOPY); if(CS.dome) CS.dome.visible=false; if(CS.clouds){ for(const c of CS.clouds) scene.remove(c); CS.clouds.length=0; }
    /* ---------- his photograph: the range cut out along its ridge, the sky behind it drifting ---------- */
    { const X=window.CT_TEX||{}, SC=270/4096, yH=GY-0.45, xm=cols/2-135, D=170, TX={}; TH.ctSky=null; let n=0;
      const go=()=>{ if(THEME()!=="cactus") return; const tx=(im)=>{ const t=new T3.CanvasTexture(im); t.wrapS=T3.ClampToEdgeWrapping; t.wrapT=T3.ClampToEdgeWrapping; t.anisotropy=4; return t; };
        const x0=-420, x1=cols+420, y0=-80, y1=330, g=new T3.BufferGeometry(); g.setAttribute("position",new T3.Float32BufferAttribute([x0,y0,-D, x1,y0,-D, x1,y1,-D, x0,y1,-D].map(q=>q*TL),3)); g.setIndex([0,1,2,0,2,3]); const off={value:0};
        const m=new T3.Mesh(g, new T3.ShaderMaterial({ depthWrite:false, uniforms:{ uS:{value:tx(TX.sky)}, uM:{value:tx(TX.mtn)}, uO:off, uG:{value:new T3.Vector4(xm, yH, SC, 0)} },
          vertexShader:`varying vec2 vQ; void main(){ vQ=position.xy/32.0; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
          fragmentShader:`varying vec2 vQ; uniform sampler2D uS, uM; uniform float uO; uniform vec4 uG; float mi(float u){ return abs(mod(u+1.0,2.0)-1.0); } void main(){ vec2 q=(vQ-uG.xy)/uG.z; vec3 s=texture2D(uS, vec2(mi(q.x/4096.0+uO), clamp((q.y+90.0)/2048.0,0.002,0.998))).rgb; float v=(q.y+120.0)/1024.0; vec4 m=texture2D(uM, vec2(mi(q.x/4096.0), clamp(v,0.002,0.998))); float a=m.a*step(v,0.995)*step(0.004,v); gl_FragColor=vec4(mix(s, m.rgb, a), 1.0); }` }));
        m.renderOrder=-4; m.frustumCulled=false; m.userData.noGround=true; scene.add(m); TH.ctSky=off; window.__ctWall=(window.__ctWall||0)+1; };
      for(const k of ["sky","mtn"]) if(X[k]){ const im=new Image(); im.onload=()=>{ TX[k]=im; if(++n===2) go(); }; im.src=X[k]; } }
