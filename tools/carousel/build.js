  /* ================= CAROUSEL, remade (v1286, Eric: "Super improve carousel. Remove any Christmas element from it. I want improved quality animals that are hand crafted wood. It's old and classic") =================
     The animals are carved from his own photos of the old machine (tools/carousel): each outline traced and blown up round in Blender, wearing the real antique paint. Boards, shields, drum paintings, deck planks and the daisy tub are flattened from the same photos.
     One sixteenth of the machine, drawn sixteen times about its middle; he stands on the rim and it is always turned so his bit faces us. The hall round it turns on its own: he is the one riding. */
  const CRT={}, CRU2={ uT:{value:0}, uGR:{value:47}, uCh:{value:0} };
  function crTex(n, rep){ if(CRT[n]) return CRT[n]; const cv=document.createElement("canvas"); cv.width=cv.height=4; const x=cv.getContext("2d"); x.fillStyle="#8a6a48"; x.fillRect(0,0,4,4); const t=new T3.CanvasTexture(cv); t.flipY=false; if(rep) t.wrapS=t.wrapT=T3.RepeatWrapping; try{ t.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy()); }catch(e){}
    const im=new Image(); im.onload=()=>{ const c2=document.createElement("canvas"), p2=rep ? 1024 : 0; c2.width=rep ? 1024 : im.naturalWidth; c2.height=rep ? 1024 : im.naturalHeight; c2.getContext("2d").drawImage(im,0,0,c2.width,c2.height); t.dispose(); t.image=c2; t.needsUpdate=true; }; im.src=(window.CR_TEX||{})[n]||""; CRT[n]=t; return t; }
  const CR_VS=`attribute vec3 acol; attribute vec2 auv; varying vec3 vW, vN, vC; varying vec2 vU; uniform float uT, uCh; uniform vec4 uUV;
    void main(){ vC=acol; vU=auv*uUV.zw+uUV.xy;
    #ifdef HALO
      vec4 w=modelMatrix*vec4(position,1.0); vec4 v=viewMatrix*w; float s=(0.95+0.35*uCh)*32.0*acol.g; v.xy+=(auv-0.5)*2.0*s; v.z+=12.0; vW=w.xyz; vN=vec3(0.0,0.0,1.0); gl_Position=projectionMatrix*v;
    #else
      vec4 w=modelMatrix*vec4(position,1.0); vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*w;
    #endif
    }`;
  const CR_FS=`
    #ifndef GLOSS
    #define GLOSS 0.3
    #endif
    varying vec3 vW, vN, vC; varying vec2 vU; uniform float uT, uCh, uGR; uniform sampler2D uA; uniform float uDm;
    float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float n2(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h2(i),h2(i+vec2(1.0,0.0)),f.x),mix(h2(i+vec2(0.0,1.0)),h2(i+vec2(1.0,1.0)),f.x),f.y); }
    vec3 hall(vec3 r){ float up=r.y; vec3 c=mix(vec3(0.20,0.085,0.030),vec3(0.13,0.15,0.13),smoothstep(-0.25,0.10,up)); float w=smoothstep(0.0,0.10,up)*(1.0-smoothstep(0.34,0.46,up)); float a=atan(r.x,r.z)*3.0+uT*0.10; c+=vec3(0.95,0.78,0.42)*w*smoothstep(0.10,0.25,abs(fract(a)-0.5))*0.75; c+=vec3(1.8,1.15,0.52)*smoothstep(0.84,0.98,sin(r.x*19.0)*0.5+0.5)*smoothstep(0.44,0.56,up)*(1.0-smoothstep(0.60,0.76,up)); return c; }
    vec3 soft(vec3 r){ float u=r.y; vec3 c=mix(vec3(0.16,0.065,0.022),vec3(0.17,0.16,0.13),smoothstep(-0.35,0.25,u)); c+=vec3(0.80,0.62,0.34)*exp(-pow((u-0.16)/0.20,2.0))*(0.55+0.45*sin(atan(r.x,r.z)*3.0+uT*0.25)); c+=vec3(1.5,1.02,0.52)*exp(-pow((u-0.58)/0.17,2.0))*(0.70+0.30*sin(r.x*5.0)); return c; }
    vec3 tone(vec3 x){ x=max(x,0.0); x=mix(x,0.66+0.34*(1.0-exp(-(x-0.66)/0.34)),step(0.66,x)); return pow(x,vec3(1.0/2.2)); }
    void main(){ vec3 p=vW/32.0; float u=p.y+uGR, back=max(0.0,-p.z);
    #ifdef NEARCUT
      if(p.z>7.0) discard;
    #endif
      vec3 n=normalize(vN), V=normalize(cameraPosition-vW); if(!gl_FrontFacing) n=-n;
    #ifdef HALO
      float r=length(vU-0.5)*2.0; if(r>1.0) discard; float f=0.82+0.18*sin(uT*1.3+vC.r*40.0); float ch=pow(0.5+0.5*sin(uT*9.0-vC.r*6.28318),3.0); f=mix(f,0.25+2.1*ch,uCh); float a=pow(1.0-r,2.4)*0.55+0.9*exp(-r*r*40.0); gl_FragColor=vec4(vec3(1.0,0.63,0.26)*a*f*uDm/(1.0+back*0.030),1.0); return;
    #else
      vec3 T=vec3(1.0); float al=1.0;
      #ifdef TEX
        vec4 q=texture2D(uA,vU); T=pow(q.rgb,vec3(2.2)); al=q.a;
      #endif
      #ifdef CUT
        if(al<0.35) discard;
      #endif
      T*=pow(vC,vec3(2.2)); vec3 L=normalize(vec3(-0.34,0.78,0.60)), L2=normalize(vec3(0.75,0.35,0.5)); float nl=max(0.0,dot(n,L)), fr=pow(1.0-max(0.0,dot(n,V)),4.0); vec3 R=reflect(-V,n), c;
      float dim=mix(1.0,0.30,smoothstep(3.5,24.0,back));
      vec3 amb=mix(vec3(0.36,0.20,0.11),vec3(0.50,0.52,0.50),n.y*0.5+0.5), key=vec3(1.45,1.16,0.80)*nl+vec3(0.22,0.20,0.16)*max(0.0,dot(n,L2));
      #ifdef BULB
        float f=0.9; float ch=pow(0.5+0.5*sin(uT*9.0-vC.r*6.28318),3.0); f=mix(f,0.2+1.3*ch,uCh); c=mix(vec3(1.0,0.50,0.16),vec3(1.0,0.90,0.66),pow(max(0.0,dot(n,V)),1.5))*(0.35+f)*1.2; gl_FragColor=vec4(tone(c*mix(1.0,0.6,smoothstep(10.0,40.0,back))),1.0); return;
      #endif
      #ifdef METAL
        float rub=0.88+0.20*n2(vec2(p.x*3.0,p.y*5.0)); c=T*(soft(R)*1.75*rub+0.13)+mix(T,vec3(1.0),0.3)*pow(max(0.0,dot(R,L)),18.0)*1.3+T*fr*0.25; c*=dim; 
      #elif defined(MIRR)
        vec3 m=normalize(reflect(-V,n)+vec3(0.0,0.10,0.0)); c=soft(m)*1.15+vec3(0.10,0.11,0.11); float bv=smoothstep(0.50,0.56,vU.y)-smoothstep(0.90,0.98,vU.y); c*=0.92+0.16*bv; c+=vec3(1.3,1.1,0.8)*pow(max(0.0,sin(uT*0.7+p.x*1.3+m.x*4.0)),40.0)*0.35; c*=mix(1.0,0.5,smoothstep(3.0,24.0,back));
      #elif defined(HALL)
        c=T*HALL; 
      #elif defined(ANIMAL)
        /* the photograph brings its own shine: light it gently, round it, and lay fresh varnish over */
        float w=0.62+0.50*max(0.0,dot(n,normalize(vec3(-0.22,0.62,0.76))))+0.16*n.y; c=T*w*vec3(1.13,1.03,0.90); c*=mix(vec3(0.55,0.42,0.36),vec3(1.0),smoothstep(-0.95,-0.05,n.y)); float lum=dot(T,vec3(0.3,0.6,0.1)); c+=vec3(1.0,0.86,0.62)*(pow(max(0.0,dot(R,L)),46.0)*0.34+pow(max(0.0,dot(R,normalize(vec3(0.25,0.72,0.64)))),120.0)*0.5)*(0.6+0.4*lum); c+=soft(R)*fr*0.34; c*=dim;
      #else
        #ifdef WOODY
          float g=n2(vec2(p.x*1.1+p.z*1.1,p.y*13.0+p.z*9.0)); T*=0.80+0.34*g; T=mix(T,vec3(0.30,0.17,0.085),smoothstep(0.80,0.86,n2(vec2(p.x*5.0+p.z*4.0+9.0,p.y*11.0+p.z*7.0))*0.7+0.3*n2(vec2(p.x*1.1,p.y*1.3)))*0.45*WOODY);
        #endif
        c=T*(amb+key); c+=vec3(1.0,0.84,0.60)*pow(max(0.0,dot(R,L)),40.0)*GLOSS+soft(R)*(0.035+fr*0.4)*GLOSS;
        #ifdef DECK
          vec2 b=vec2(vU.x*9.0,vU.y*6.5)*vec2(1.0,1.6); float row=floor(b.y), sl=h2(vec2(row,3.0)), pl=floor(b.x/5.5+sl*3.0), bt=abs(fract(b.y)-0.5), e=abs(fract(b.x/5.5+sl*3.0)-0.5); float aw=min(0.45,fwidth(b.y)*0.9); T*=0.74+0.52*h2(vec2(row,pl)); T*=vec3(1.0,0.97+0.06*h2(vec2(pl,row+7.0)),0.95); T*=0.90+0.22*n2(vec2(b.x*0.7,b.y*9.0)); T*=mix(1.0,0.30,smoothstep(0.47-aw,0.497,bt)*clamp(1.1-aw*3.0,0.0,1.0)); T*=mix(1.0,0.45,smoothstep(0.494,0.498,e)); vec3 rf=soft(R); T*=1.35; c=T*vec3(1.25,1.0,0.78)*(0.62+0.30*n2(p.xz*0.35))+rf*(0.04+0.16*fr)*vec3(1.0,0.72,0.5); c*=mix(1.0,0.34,smoothstep(1.0,20.0,back)); c*=0.86+0.14*smoothstep(-3.5,0.5,p.z);
        #else
          c*=dim;
          #ifdef LAMP
            c*=LAMP;
          #endif
          if(u<0.0) c*=0.55+0.45*smoothstep(-4.8,-0.3,u); 
        #endif
      #endif
      c=mix(c,vec3(0.20,0.135,0.080),0.42*smoothstep(22.0,80.0,back));
      #ifdef HALL
        c*=vec3(1.0,0.96,0.88);
      #endif
      gl_FragColor=vec4(tone(c),1.0);
    #endif
    }`;
  const CR_MK={ wood:["deck",{DECK:1,GLOSS:"1.0"}], board:["board",{CUT:1,GLOSS:"0.25"},2], shield:["shield",{CUT:1,GLOSS:"0.35"},2], drumA:["drum",{GLOSS:"0.4",LAMP:"2.6"}], drumB:["drum",{GLOSS:"0.5"}], drumlow:["drumlow",{GLOSS:"0.4",LAMP:"2.0"}], tub:["tub",{GLOSS:"0.8"},0,1], paint:[0,{WOODY:"1.0",GLOSS:"0.30"}], oak:["deck",{GLOSS:"0.45"},0,1], leather:[0,{GLOSS:"0.55"}], brass:[0,{METAL:1}], gold:[0,{METAL:1}], ring:[0,{METAL:1}], iron:[0,{GLOSS:"0.6"}], mirror:[0,{MIRR:1}], jewel:[0,{METAL:1}], bulb:[0,{BULB:1}], halo:[0,{HALO:1},0,0,1], wall:["wall",{HALL:"1.0",NEARCUT:1},2,1], roof:["roof",{HALL:"1.15",NEARCUT:1},2,1], hpaint:[0,{WOODY:"1.0",GLOSS:"0.15",NEARCUT:1}], floor:["floor",{HALL:"0.55"},2,1] };
  function crMat(C, k){ if(C[k]) return C[k]; const an=CR_MK[k] ? 0 : 1, q=CR_MK[k]||[k,{ANIMAL:1}], d=Object.assign({},q[1]); if(q[0]) d.TEX=1; const o={ extensions:{derivatives:true}, vertexShader:CR_VS, fragmentShader:CR_FS, defines:d, side:q[2]===2 ? T3.DoubleSide : T3.FrontSide, uniforms:{ uT:CRU2.uT, uGR:CRU2.uGR, uCh:CRU2.uCh, uDm:{value:1}, uUV:{value:new T3.Vector4(...((window.CR_UV||{})[k]||[0,0,1,1]))}, uA:{value:q[0] ? crTex(q[0],q[3]||k==="wood") : null} } }; if(q[4]){ o.transparent=true; o.depthWrite=false; o.blending=T3.AdditiveBlending; } return C[k]=new T3.ShaderMaterial(o); }
  function buildCarousel(){
    const P=CR_PARAMS, GY=-P.GR, R=P.N*P.DP/(2*Math.PI); CRU2.uGR.value=P.GR;
    FOGU.ground.value=GY*TL; FOGU.canopy.value=60*TL; FOGU.y0.value=GY*TL; FOGU.yh.value=80*TL; FOGU.deepX.value=1e7; FOGU.deepS.value=0; FOGU.sun.value=1; FOGU.waterY.value=-1e7; BEACH.water=null; if(typeof SPL!=="undefined") SPL.inW=false; BEACH.T={ GY, H:(x,d)=>GY, hp:()=>GY, streams:[] }; if(renderer) renderer.setClearColor(0x2a2018,1);
    const K=TH.cr={ grp:new T3.Group(), spin:new T3.Group(), hall:new T3.Group(), sec:[], an:[], inn:[], arm:[], t:0, R }, C={}; scene.add(K.grp); window.__crK=K; K.grp.scale.setScalar(TL); K.grp.position.y=GY*TL; K.grp.add(K.spin,K.hall);
    const take=(n)=>{ const g=xmModel(n,{default:new T3.MeshBasicMaterial()}), o={}; if(g) for(const m of g.children.slice()) (o[m.userData.mat]=o[m.userData.mat]||[]).push([m.geometry,m.scale.clone(),m.position.clone()]); return o; };
    const kit=take("cr_kit"), ani=take("cr_an"), put=(grp,src,mat,order)=>{ for(const q of src||[]){ const m=new T3.Mesh(q[0],mat); m.scale.copy(q[1]); m.position.copy(q[2]); m.userData.noGround=true; if(order) m.renderOrder=order; grp.add(m); m.userData.ck=mat; } }, piece=(grp,pre,skip)=>{ for(const k in kit) if(k.startsWith(pre+".")){ let mk=k.slice(pre.length+1); if(pre==="pav" && mk==="paint") mk="hpaint"; if(skip && skip(mk)) continue; const g0=grp.children.length; put(grp,kit[k],crMat(C,mk),mk==="halo" ? 6 : 0); for(let i=g0;i<grp.children.length;i++) grp.children[i].userData.mk=mk; } };
    for(let i=0;i<P.N;i++){ const g=new T3.Group(); piece(g,"sec"); g.rotation.y=i/P.N*Math.PI*2; K.spin.add(g); K.sec.push(g); }
    piece(K.hall,"pav"); piece(K.hall,"drum"); for(let j=0;j<4;j++){ const g=new T3.Group(), a=j*Math.PI/2+20/R; const h=new T3.Group(); piece(h,"arm"); const rg=new T3.Group(); piece(rg,"ring"); rg.position.set(0,P.ringH+0.72,-1.15); for(const m of rg.children) m.position.y-=0.72/1; h.add(rg); h.position.set(0,0,R); g.rotation.y=a; g.add(h); K.hall.add(g); K.arm.push({ g, rg }); }
    /* shadow under a figure */
    const sg=new T3.PlaneGeometry(1,1), sm=new T3.ShaderMaterial({ transparent:true, depthWrite:false, uniforms:{}, vertexShader:`varying vec2 vU; void main(){ vU=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`, fragmentShader:`varying vec2 vU; void main(){ float r=length((vU-0.5)*2.0); gl_FragColor=vec4(0.05,0.02,0.01,0.62*smoothstep(1.0,0.15,r)); }` }), shade=(g,w,d,x)=>{ const m=new T3.Mesh(sg,sm); m.rotation.x=-Math.PI/2; m.scale.set(w,d,1); m.position.set(x||0,0.03,0); m.renderOrder=1; m.userData.noGround=true; g.add(m); };
    const crank=(g)=>{ const c=new T3.Group(); piece(c,"crank"); c.position.set(0,P.HR-1.35,0); c.scale.set(0.93,0.93,1); g.add(c); return c; };
    /* the outer row: his. Each on its own pole at its own column */
    P.row.forEach((k,i)=>{ const g=new T3.Group(), b=new T3.Group(), pl=new T3.Group(), a={ i, g, b, pl, k }; if(k==="tub"){ piece(g,"tub"); const cu=new T3.Group(); piece(cu,"cushion"); cu.position.y=3.1; g.add(cu); a.cu=cu; shade(g,8,7); piece(pl,"pole"); pl.position.set(0,0,-0.35); } else { put(b,ani[k.split("_")[0]],crMat(C,k)); piece(pl,"pole"); pl.position.set(0,0,-0.35); a.ck=crank(g); a.ck.position.z=-0.35; shade(g,k==="giraffe" ? 7 : 9,4.2,-0.4); } if(k!=="tub") piece(g,"sock"); g.add(b,pl); K.spin.add(g); K.an.push(a); });
    /* the mounting steps, on his side */
    K.st=P.step.map(x=>{ const g=new T3.Group(), q=new T3.Group(); piece(q,"steps"); q.position.x=-3.5; g.add(q); shade(g,8.4,3,0); K.spin.add(g); return { g, x:x+3.5 }; });
    /* the two rows behind */
    const RO=[["horse_black","horse","dragon","horse_palomino","horse_bay","rooster","horse","horse_black","horse_palomino","giraffe","horse_bay","horse","horse_black","rooster","horse_palomino","horse_bay"],["horse_bay","horse_palomino","horse","horse_black","horse","horse_palomino","horse_black","horse_bay","horse_palomino","horse","horse_black","horse_bay","horse","horse_palomino","horse_bay","horse_black"]];
    [[23.8,0.80,"rope"],[17.0,0.58,"brass"]].forEach((q,r)=>{ for(let i=0;i<P.N;i++){ const k=RO[r][i], g=new T3.Group(), v=new T3.Group(), b=new T3.Group(), pl=new T3.Group(); put(b,ani[k.split("_")[0]+"_s"],crMat(C,k)); b.scale.setScalar(q[1]); piece(pl,q[2]==="rope" ? "rope" : "pole"); v.position.z=q[0]; v.add(b,pl); shade(v,7.5*q[1],3.4*q[1],-0.4); const ck=crank(v); g.add(v); g.rotation.y=i/P.N*Math.PI*2; K.spin.add(g); K.inn.push({ g, b, pl, ck, i, r, a:i/P.N*Math.PI*2, ph:i*2.3+r*1.7 }); } });
    /* dust and splinters where he lands, gold where the ring is caught */
    { const N=90, g=new T3.BufferGeometry(); g.setAttribute("position",new T3.BufferAttribute(new Float32Array(N*3),3)); g.setAttribute("sz",new T3.BufferAttribute(new Float32Array(N),1)); g.setAttribute("cl",new T3.BufferAttribute(new Float32Array(N*3),3)); K.px=new T3.Points(g,new T3.ShaderMaterial({ transparent:true, depthWrite:false, uniforms:{ uPx:{value:700} }, vertexShader:`attribute float sz; attribute vec3 cl; uniform float uPx; varying vec3 vC; varying float vS; void main(){ vC=cl; vS=sz; vec4 v=modelViewMatrix*vec4(position,1.0); gl_Position=projectionMatrix*v; gl_PointSize=sz<=0.0 ? 0.0 : clamp(sz*32.0*uPx*projectionMatrix[1][1]*0.5/max(1.0,-v.z),1.5,60.0); }`, fragmentShader:`varying vec3 vC; varying float vS; void main(){ if(vS<=0.0) discard; float r=length(gl_PointCoord-0.5)*2.0; if(r>1.0) discard; gl_FragColor=vec4(vC,(1.0-r*r)*0.9); }` })); K.px.frustumCulled=false; K.px.userData.noGround=true; K.px.renderOrder=8; scene.add(K.px); K.pp=Array.from({length:N},()=>({ l:0 })); K.pi=0; }
    climbSky(W,-(LEVELS[levelIdx].canopy||12)); if(CS.dome) CS.dome.visible=false; if(CS.clouds){ for(const c of CS.clouds) scene.remove(c); CS.clouds.length=0; }
  }
  function tickCarousel(t, dt){ try{ const K=TH.cr, P=CR_PARAMS; if(!K) return; const on=typeof CR!=="undefined" && CR.on, R=K.R, TAU=Math.PI*2; K.t+=dt; CRU2.uT.value=K.t; CRU2.uCh.value=on ? Math.min(1,Math.max(0,(CR.sp-1)/0.9)) : 0;
      const xc=camera.position.x/TL, al=(xc-P.X0)/R; K.spin.position.set(xc,0,-R); K.spin.rotation.y=-al; K.hall.position.set(xc,0,-R); K.hall.rotation.y=-al-(on ? CR.hall : K.t*4)/R;
      const wrap=(a)=>{ a%=TAU; if(a>Math.PI) a-=TAU; if(a<-Math.PI) a+=TAU; return a; };
      K.sec.forEach((g,i)=>{ const a=Math.abs(wrap(i/P.N*TAU-al)), far=a>1.25; if(g.userData.far!==far){ g.userData.far=far; for(const m of g.children){ const k=m.userData.mk; m.visible=!far || k==="paint" || k==="halo" || k==="wood"; } } });
      for(const q of K.an){ const A=on ? CR.an[q.i] : null, x=P.X0+P.DP*q.i, d=x-xc; q.g.visible=Math.abs(d)<30; if(!q.g.visible) continue; const a=d/R+al; q.g.position.set(Math.sin(a)*(R-P.ad),0,Math.cos(a)*(R-P.ad)); q.g.rotation.y=a; if(!A) continue; const off=A.off-A.dip; q.b.position.y=off; if(A.bob){ const s=Math.sin(CR.ph+A.ph); q.pl.position.y=P.amp*s-0.75; if(q.ck) q.ck.rotation.z=-(CR.ph+A.ph-Math.PI/2); q.b.rotation.z=0.030*Math.cos(CR.ph+A.ph); } else if(q.ck) q.ck.visible=false; if(q.cu){ const k=Math.max(0.35,1-A.dip*1.6); q.cu.scale.set(1+(1-k)*0.05,k,1+(1-k)*0.05); } }
      for(const q of K.st){ const d=q.x-xc; q.g.visible=Math.abs(d)<24; const a=d/R+al; q.g.position.set(Math.sin(a)*R,0,Math.cos(a)*R); q.g.rotation.y=a; }
      for(const q of K.inn){ const a=wrap(q.a-al); q.g.visible=Math.abs(a)<1.1 || Math.abs(a)>2.3; if(!q.g.visible) continue; const ph=(on ? CR.ph : K.t*1.3)+q.ph, s=Math.sin(ph); q.b.position.y=0.45+1.25*(1+s); q.pl.position.y=1.25*s-0.75; q.ck.rotation.z=-(ph-Math.PI/2); }
      if(on) CR.arm.forEach((a,j)=>{ const q=K.arm[j]; q.g.visible=Math.abs(a.x-xc)<40; q.rg.visible=!!a.has; q.rg.rotation.x=a.sw*0.5; q.rg.rotation.y=0.35*Math.sin(K.t*1.3+j); });
      if(on){ for(const f of CR.fx.splice(0)) for(let i=0;i<f.n;i++){ const p=K.pp[K.pi=(K.pi+1)%K.pp.length], g=f.n>12, an=Math.random()*TAU, v=(g ? 5 : 2)*(0.4+Math.random()); Object.assign(p,{ x:f.x, y:f.h-P.GR, z:-f.d+0.5, vx:Math.cos(an)*v, vy:(g ? Math.sin(an)*v+2 : 1+Math.random()*1.5), vz:g ? Math.random()*2 : 1, l:g ? 1.1 : 0.55, m:g ? 1.1 : 0.55, s:g ? 0.20 : 0.15, c:g ? [1,0.80,0.32] : [0.86,0.70,0.48], g:g ? 7 : 5 }); }
        const g=K.px.geometry, po=g.attributes.position.array, sz=g.attributes.sz.array, cl=g.attributes.cl.array; K.pp.forEach((p,i)=>{ if(p.l>0){ p.l-=dt; p.vy-=p.g*dt; p.x+=p.vx*dt; p.y+=p.vy*dt; p.z+=p.vz*dt; po[i*3]=p.x*TL; po[i*3+1]=p.y*TL; po[i*3+2]=p.z*TL; cl[i*3]=p.c[0]; cl[i*3+1]=p.c[1]; cl[i*3+2]=p.c[2]; sz[i]=p.l>0 ? p.s*Math.min(1,p.l/p.m*2) : 0; } else sz[i]=0; }); g.attributes.position.needsUpdate=g.attributes.sz.needsUpdate=g.attributes.cl.needsUpdate=true; try{ const q=new T3.Vector2(); renderer.getDrawingBufferSize(q); K.px.material.uniforms.uPx.value=q.y; }catch(e){} }
    }catch(e){ if(!window.__crErr) console.error("carousel "+(e && e.stack || e)); window.__crErr=String(e && e.stack || e); } }
