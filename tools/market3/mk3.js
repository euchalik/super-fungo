  /* ---------- SUPERMARKET, REBUILT (v1270, Eric: "improve the quality and overhaul supermarket ... every aspect ... cooler, as in better"; "I want the art
     on better looking models from everything there is now and add more"). tools/market3: everything is made in Blender, the store's lamps are baked into every
     corner's color, the skins are photographs of real fruit and Eric's own packs and signs. This is the paint for it. */
  const MKF={ f:{value:null}, cf:{value:null}, col:{value:null}, eye:{value:null} };
  const MK3_VS=`attribute vec3 acol; attribute vec2 auv; varying vec2 vU; varying vec3 vW, vN, vC; void main(){ vU=auv; vec4 w=modelMatrix*vec4(position,1.0); vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); vC=acol; gl_Position=projectionMatrix*viewMatrix*w; }`;
  const MK3_FS=`uniform vec4 uFoc; uniform vec3 uCF; float mini(vec3 w){ float d=dot(w-cameraPosition,uCF)/32.0, c=abs(d-uFoc.x)-uFoc.w; return 1.0-uFoc.z*clamp(max(0.0,c)/max(d,4.0)*uFoc.y,0.0,1.0); }
    uniform sampler2D uTex; uniform float uKind, uSpec, uRough, uBump, uDyn, uTime, uGlow, uA; uniform vec4 uShP; uniform vec2 uShR; uniform float uShZ; varying vec2 vU; varying vec3 vW, vN, vC;
    float h1(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
    float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h1(i),h1(i+vec2(1.0,0.0)),f.x), mix(h1(i+vec2(0.0,1.0)),h1(i+vec2(1.0,1.0)),f.x), f.y); }
    /* what a shiny thing sees here: the long lamps over our shoulder and behind, a dim warm store, the pale floor */
    vec3 envC(vec3 r, float ro){ vec3 c=mix(vec3(0.20,0.185,0.17), vec3(0.055,0.055,0.065), smoothstep(-0.35,0.25,r.y)); float e=0.03+ro*0.42;
      float k1=smoothstep(0.075+e,0.015,abs(r.y-0.60-0.10*r.x*r.x))*smoothstep(0.10,0.35,r.z+0.2)*(0.55+0.45*smoothstep(0.34+e,0.30-e*0.5,abs(fract(r.x*1.6+0.31)-0.5)));
      float k2=smoothstep(0.10+e,0.0,abs(r.y-0.50))*smoothstep(0.05,-0.35,r.z);
      k1=k1*k1*k1; return c+(vec3(1.0,0.95,0.87)*k1*8.0+vec3(1.0,0.90,0.78)*k2*1.8)/(1.0+ro*3.4); }
    void main(){ vec3 n=normalize(vN), V=normalize(cameraPosition-vW); if(uKind<9.5 && dot(n,V)<-0.25) n=-n; vec3 q=vW/32.0; float dc=distance(cameraPosition,vW)/32.0;
      vec3 a=uKind>8.5 && uKind<9.5 ? vC : texture2D(uTex,vU).rgb; vec3 L; a=pow(a,vec3(2.2));
      if(uBump>0.0){ float h=dot(texture2D(uTex,vU).rgb,vec3(0.35,0.5,0.15)); vec3 dx=dFdx(vW)/32.0, dy=dFdy(vW)/32.0; vec3 r1=cross(dy,n), r2=cross(n,dx); float det=dot(dx,r1); vec3 g=sign(det)*(dFdx(h)*r1+dFdy(h)*r2); n=normalize(max(abs(det),1e-7)*n-g*uBump*(1.0-smoothstep(26.0,44.0,dc))); }
      if(uDyn>0.5){ float ao=uKind>8.5 ? 1.0 : vC.g*vC.g*2.0; vec3 t=uKind>8.5 ? vec3(1.0) : vC*vC*2.0/max(ao,0.02); vec3 K1=normalize(vec3(-0.18,0.80,0.56)); L=t*ao*(vec3(0.42,0.40,0.42)+vec3(1.0,0.94,0.85)*0.95*clamp((dot(n,K1)+0.25)/1.25,0.0,1.0)+vec3(0.22,0.20,0.17)*clamp(-n.y,0.0,1.0)+vec3(0.8,0.75,0.68)*0.35*pow(clamp(dot(n,normalize(vec3(0.3,0.5,-0.8))),0.0,1.0),2.0)); }
      else L=vC*vC*4.0;
      float lum=dot(L,vec3(0.3,0.5,0.2)), occ=smoothstep(0.02,0.55,lum);
      if(uKind>0.5 && uKind<1.5){ /* polished stone floor: chips of marble, the lamps lying in it */
        vec2 p=q.xz*vec2(1.0,1.0), c=floor(p*1.7), f=fract(p*1.7); float hh=h1(c); vec3 st=vec3(0.36,0.35,0.335)*(0.86+0.28*vn(p*0.35)); float ch=step(length(f-0.5-0.25*(vec2(h1(c+3.1),h1(c+7.7))-0.5)),0.12+0.30*h1(c+1.7)); vec3 cc=hh<0.3 ? vec3(0.72,0.70,0.66) : hh<0.55 ? vec3(0.13,0.13,0.14) : hh<0.75 ? vec3(0.50,0.36,0.24) : vec3(0.30,0.31,0.33); a=mix(st,cc,ch*0.7*(1.0-smoothstep(40.0,90.0,dc))); L=max(L,vec3(0.05)); }
      if(uKind>6.5 && uKind<7.5){ /* packed frost: blue in the shade, glittering where it is lit */
        float s=vn(q.xz*3.1)+0.5*vn(q.xy*7.0); L*=mix(vec3(0.80,0.92,1.10),vec3(1.0),smoothstep(0.2,1.0,lum))*(0.90+0.14*s); vec2 gc=floor(q.xz*15.0+q.y*9.0); float tw=h1(gc); L+=vec3(0.9,0.97,1.0)*step(0.985,tw)*pow(0.5+0.5*sin(uTime*(1.0+3.0*tw)+tw*40.0+q.x*0.9),6.0)*1.6*occ; }
      float ndv=clamp(dot(n,V),0.0,1.0), fr=pow(1.0-ndv,5.0); vec3 R=reflect(-V,n); vec3 E=envC(R,uRough); vec3 col;
      if(uKind>1.5 && uKind<2.5) col=a*(L*0.22+E*1.15*(0.30+0.70*occ))+E*fr*0.35;                                      /* metal */
      else if(uKind>2.5 && uKind<3.5) col=a*uGlow;                                                                       /* lamps, lit signs, screens */
      else if(uKind>7.5 && uKind<8.5){ col=mix(vec3(0.42,0.62,0.80),vec3(0.95,1.0,1.05),0.35+0.65*fr+0.3*ndv*ndv)*(0.45+0.6*lum)+E*(0.25+0.6*fr); }   /* icicles */
      else { col=a*L; float cr=uKind>3.5 && uKind<4.5 ? 0.35 : 0.0; col+=E*uSpec*(0.045+cr*0.14+0.65*fr*(1.0-uRough*0.7))*(0.25+0.75*occ)*(cr>0.0 ? mix(vec3(1.0),a*2.0+0.3,0.5) : vec3(1.0));
        if(uKind>4.5 && uKind<5.5) col+=a*a*L*0.30*pow(clamp(dot(-V,normalize(vec3(-0.1,0.6,0.7)))+0.4,0.0,1.0),2.0);     /* leaves let light through */
        if(uKind>5.5 && uKind<6.5) col+=vec3(0.30,0.16,0.05)*a*0.5*fr; }                                                    /* breading */
      if(uKind>5.5 && uKind<6.5){ float up=smoothstep(0.35,0.9,n.y); col=mix(col,vec3(0.70,0.84,1.0)*(0.35+0.6*lum),up*0.40*vn(q.xy*5.0)); }
      if(uShP.w>0.0){ float dy=uShP.y-vW.y; float band=smoothstep(-6.0,-1.0,dy)*(1.0-smoothstep(16.0,70.0,dy)); vec2 k=vec2(vW.x-uShP.x, vW.z-uShZ)/(uShR*(1.0+uShP.z/220.0)); float s2=(1.0-smoothstep(0.15,1.0,length(k)))*band*uShP.w/(1.0+uShP.z/140.0); col*=1.0-0.62*s2*smoothstep(0.0,0.5,n.y); }
      float hz=1.0-exp(-max(0.0,-q.z-13.0)*0.010); col=mix(col, mix(vec3(0.115,0.095,0.085),vec3(0.10,0.125,0.15),smoothstep(178.0,196.0,q.x)*(1.0-smoothstep(236.0,252.0,q.x))), hz*0.62*(uKind>2.5 && uKind<3.5 ? 0.35 : 1.0));
      col*=uA>0.0 ? 1.0 : 1.0; vec3 x=max(col*0.86,0.0); x=mix(x, 0.55+0.45*(1.0-exp(-(x-0.55)/0.45)), step(0.55,x)); gl_FragColor=vec4(pow(x,vec3(1.0/2.2)), mini(vW)); }`;
  function mk3Mats(K){
    const TX=window.MK_TEX3||{}, tex={}; const A=(k)=>{ if(tex[k]) return tex[k]; const cv=document.createElement("canvas"); cv.width=cv.height=4; const c=cv.getContext("2d"); c.fillStyle="#55504a"; c.fillRect(0,0,4,4); const t=new T3.CanvasTexture(cv); t.flipY=false; try{ t.anisotropy=Math.min(8, renderer.capabilities.getMaxAnisotropy()); }catch(e){}
      if(TX[k]){ const im=new Image(); im.onload=()=>{ t.dispose(); t.image=im; t.needsUpdate=true; }; im.src=TX[k]; } return tex[k]=t; };
    K.tex3=A; if(!MKF.f.value){ MKF.f.value=new T3.Vector4(24,0,0,3); MKF.cf.value=new T3.Vector3(0,0,-1); }
    /* kind 0 plain 1 floor 2 metal 3 light 4 foil 5 leaf 6 breading 7 frost 8 ice 9 corner-colored */
    const T={ wax:[0,0.8,0.16,0], wax2:[0,0.7,0.42,0.02], peel:[0,0.85,0.40,0.10], skin:[0,0.55,0.50,0.05], matte:[0,0.22,0.85,0.05], leaf:[5,0.45,0.55,0.06], wet:[0,1.2,0.10,0], metal:[2,1,0.22,0], gloss:[0,1.25,0.08,0], paint:[0,0.6,0.38,0], foil:[4,1.1,0.20,0], glow:[3,0,1,0], far:[0,0.1,0.9,0], rubber:[0,0.3,0.7,0], frost:[7,0.35,0.6,0], ice:[8,1,0.1,0], floor:[1,1.1,0.12,0], crumb:[6,0.35,0.7,0.16] }, memo={};
    const M=(nm, dyn)=>{ const key=nm+(dyn?"*":""); if(memo[key]) return memo[key]; const sh=nm==="floor" ? "F" : nm[0], ty=nm==="floor" ? "floor" : nm.slice(2), q=T[ty]||T.matte;
      return memo[key]=new T3.ShaderMaterial({ vertexShader:MK3_VS, fragmentShader:MK3_FS, extensions:{derivatives:true}, side:(ty==="leaf"||ty==="foil"||sh==="V") ? T3.DoubleSide : T3.FrontSide, uniforms:{ uTex:{value:A(sh==="V" ? "F" : sh)}, uKind:{value:sh==="V" ? 9 : q[0]}, uSpec:{value:q[1]}, uRough:{value:q[2]}, uBump:{value:q[3]}, uDyn:{value:dyn?1:0}, uTime:FOGU.time, uGlow:{value:sh==="F" ? 0.95 : 1.05}, uA:{value:1}, uShP:SHU.p, uShR:SHU.r, uShZ:SHU.z, uFoc:MKF.f, uCF:MKF.cf } }); };
    return M; }
  /* its look follows him: in focus where he is, the store soft behind; colder and brighter down in the freezer */
  function tickMarket3(K, dt){ if(!MKF.f.value || typeof camera==="undefined" || !camera) return; camera.getWorldDirection(MKF.cf.value); const px=(player.x+player.w/2)/TL, zc=(camera.position.z)/TL; MKF.f.value.set(zc, 0.50, 1, 9.0);
    const cold=Math.max(0,Math.min(1,(px-184)/8))*Math.max(0,Math.min(1,(246-px)/6)), Q=window.POSTFX && window.POSTFX.market; if(Q){ Q.shadow=[0.98-0.07*cold,0.97,1.0+0.09*cold]; Q.high=[1.03-0.06*cold,1.0,0.95+0.08*cold]; Q.bloom=0.12+0.04*cold; } }
