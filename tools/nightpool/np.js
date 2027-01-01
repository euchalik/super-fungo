  /* ================= NIGHT POOL (v1280, Eric: "New level. Nighttime pool and hottub in Palm Springs background. Let's do something fun and high quality. Fungo doesn't swim here." "This needs cool looking water") =================
     His own yard from his photos and videos, modeled (tools/nightpool). Three lights are kept apart on every corner: the sky's, the warm lamps', the pool's. The pool's moves and changes color: a ring of new color runs
     out from wherever he lands on a float, through the water, over the tile, the hedge and him. */
  const NP_U={ uTime:null, uC0:{value:null}, uC1:{value:null}, uWv:{value:null}, uGR:{value:0}, uLm:{value:null}, uHot:{value:null} };
  const NP_LIB=PO_NOISE+`uniform float uTime, uGR; uniform vec3 uC0, uC1; uniform vec4 uWv; uniform vec3 uLm[3];
    float net(vec2 q, float t){ q=mod(q*2.1,6.28318)-250.0; vec2 i=q; float c=1.0; for(int n=0;n<4;n++){ float s=t*(1.0-(3.5/float(n+1))); i=q+vec2(cos(s-i.x)+sin(s+i.y), sin(s-i.y)+cos(s+i.x)); c+=1.0/length(vec2(q.x/(sin(i.x+s)/0.005), q.y/(cos(i.y+s)/0.005))); } c=1.17-pow(c/4.0,1.4); return pow(abs(c),8.0); }
    uniform vec3 uHot; float inTub(vec2 q){ return smoothstep(91.2,92.2,q.x)*smoothstep(129.6,128.8,q.x)*smoothstep(3.7,3.2,q.y)*smoothstep(-13.5,-10.5,q.y); }
    vec3 poolC(vec2 q){ float tub=inTub(q); if(tub>0.995) return uHot; float r=distance(q,uWv.xy), a=uTime-uWv.z, f=a*24.0; vec3 c=mix(uC0,uC1,1.0-smoothstep(f-6.0,f,r)); float e=exp(-pow((r-f+2.0)/2.4,2.0))*clamp(1.6-a*0.42,0.0,1.6); return mix(c*(1.0+e*1.1)+uC1*e*0.25,uHot,tub); }
    vec3 tone(vec3 x){ x=max(x,0.0); x=mix(x, 0.60+0.40*(1.0-exp(-(x-0.60)/0.40)), step(0.60,x)); return pow(x,vec3(1.0/2.2)); }
    /* under water: three lamps, the light's net over everything, greener the farther it has come */
    vec3 under(vec3 p, vec3 n, vec3 alb){ float t=uTime; vec3 pc=poolC(p.xz); vec3 L=vec3(0.0); float u=p.y+uGR; bool spa=p.x<126.5 && p.z>-9.0 && p.z<4.2 && u>-1.6; float near=0.0;
      if(spa){ L=vec3(1.5); } else for(int i=0;i<3;i++){ vec3 v=uLm[i]-vec3(p.x,u,p.z); float r=length(v); float k=1.0/(1.0+r*r/75.0); L+=k*2.15*exp(-r*vec3(0.016,0.003,0.006))*(0.55+0.45*max(0.0,dot(n,v/r))); near+=1.0/(1.0+r*r/16.0); }
      L+=vec3(0.36); vec2 q=abs(n.y)>0.5 ? p.xz : abs(n.z)>0.5 ? vec2(p.x,p.y*1.1+p.z) : vec2(p.z,p.y*1.1);
      float big=vn(q*0.16+vec2(t*0.10,-t*0.07))*0.6+vn(q*0.37+vec2(-t*0.13,t*0.09))*0.4; float c=net(q*0.30+vec2(0.0,t*0.03)+big*0.35,t*0.42)+0.55*net(q*0.47+vec2(5.0,1.0)-big*0.3,t*0.36+2.0);
      vec3 w=mix(pc,vec3(1.0,1.0,0.94)*max(max(pc.r,pc.g),pc.b),clamp(near*0.80+min(c,1.0)*0.12,0.0,0.60)); return alb*w*L*(0.40+0.66*big+2.1*min(c,1.6)*(spa?0.55:1.0)); }
    float dance(vec3 p){ float t=uTime; vec2 q=vec2(p.x*0.20+p.z*0.11, p.y*0.25+p.z*0.05); float b=vn(q*1.3+t*0.12); return 0.30+0.55*b+2.1*min(1.5,net(q+b*0.25,t*0.40)+0.5*net(q*1.55+3.0,t*0.33)); }`;
  const NP_VS=`attribute vec3 acol; attribute float aao; attribute vec2 auv; varying vec3 vW, vN, vC; varying float vA; varying vec2 vU; uniform float uK, uTime; uniform vec4 uPu;
    void main(){ vec4 w=modelMatrix*vec4(position,1.0);
      if(uK>6.5 && uK<7.5){ float h=clamp((w.y+__GR__.0*32.0)/32.0,0.0,40.0); w.x+=sin(uTime*0.9+w.x*0.011+w.z*0.02)*0.05*h+sin(uTime*2.3+w.x*0.05)*0.25; if(uPu.w>0.5 && h<1.2){ vec2 d=w.xz-uPu.xz; float r=length(d)/32.0; w.xz+=normalize(d+vec2(0.01,0.0))*(1.0-smoothstep(0.2,1.0,r))*h*13.0*(1.0-smoothstep(0.6,1.6,abs(w.y-uPu.y)/32.0)); } }
      vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); vC=acol; vA=aao; vU=auv; gl_Position=projectionMatrix*viewMatrix*w; }`;
  const NP_FS=NP_LIB+`varying vec3 vW, vN, vC; varying float vA; varying vec2 vU; uniform float uK, uTx, uAmt, uSpec; uniform sampler2D uA; uniform vec4 uShP; uniform vec2 uShR; uniform float uShZ;
    void main(){ vec3 p=vW/32.0; float u=p.y+uGR, dc=distance(cameraPosition,vW)/32.0; vec3 n=normalize(vN), V=normalize(cameraPosition-vW); if(!gl_FrontFacing) n=-n; vec3 T=pow(vC,vec3(2.2)); float A=vA*1.2, Wm=vU.x*vU.x*6.0, Q=vU.y*vU.y*6.0, gl=uSpec; vec3 col;
      if(uK>8.5){ vec4 t=texture2D(uA,vU); float al=(t.a-0.5)/max(fwidth(t.a),0.03)+0.5; if(al<0.5) discard; Wm=vC.x*vC.x*6.0; Q=vC.y*vC.y*6.0; T=pow(t.rgb,vec3(2.2))*(0.35+1.25*vC.z); if(n.z<0.0) n=-n; gl=0.10; }
      if(uK>4.5 && uK<5.5){ if(p.z<-12.3 && p.z>-12.6 && abs(p.y+uGR-10.0)<4.0){ /* a lit room behind the glass: a lamp, a curtain, a picture on the wall */ vec2 c=p.x>0.0 ? vec2(18.2,8.6) : vec2(-15.5,8.6); float x=p.x-c.x, y=p.y+uGR-c.y; float lamp=exp(-(x*x*0.9+y*y*1.6)); float fold=0.72+0.28*sin(p.x*9.0+sin(p.x*3.0)); float cur=smoothstep(1.7,1.2,abs(p.x-(p.x>0.0?12.9:-21.0))); float pic=step(abs(x+2.6),0.62)*step(abs(y-0.9),0.55); vec3 k=vec3(1.0,0.50,0.19)*(0.20+0.42*exp(-x*x*0.10-y*y*0.10)+1.5*lamp); k=mix(k,vec3(0.34,0.15,0.07)*(0.6+0.4*fold),0.55*pic); k=mix(k,vec3(0.80,0.44,0.20)*fold*0.42,cur*0.9); gl_FragColor=vec4(tone(k),1.0); return; } gl_FragColor=vec4(tone(T*3.4),1.0); return; }
      if(uK>5.5 && uK<6.5){ T=pow(texture2D(uA,vU).rgb,vec3(2.2)); A=0.6; Wm=0.35; Q=0.10; }
      if(uK>3.5 && uK<4.5){ gl_FragColor=vec4(tone(under(p,n,vec3(0.80,0.84,0.80)*(0.93+0.07*vn(p.xz*3.0)))),1.0); return; }
      if(uK>7.5 && uK<8.5){ vec3 pc=poolC(p.xz); vec2 d=p.xy; gl_FragColor=vec4(tone(mix(pc,vec3(1.0),0.75)*3.0),1.0); return; }
      vec3 a=abs(n); vec2 q=a.z>a.x&&a.z>a.y ? p.xy : a.y>a.x ? vec2(p.x,-p.z) : vec2(p.z,p.y);
      if(uK>0.5 && uK<1.5){ /* little glass tiles, three to a hand, each its own shade */ vec2 b=vec2(q.x/1.55,q.y/0.42); float r=floor(b.y); vec2 fw=max(fwidth(b),vec2(0.001)); b.x+=mod(r,2.0)*0.5; vec2 f=fract(b), id=floor(b); float fx=smoothstep(0.022-fw.x,0.022+fw.x,min(f.x,1.0-f.x)), fy=smoothstep(0.085-fw.y,0.085+fw.y,min(f.y,1.0-f.y)); float s=h1(id); float g=fx*fy; float far=smoothstep(0.10,0.34,fw.y); g=mix(g,0.80,far); T=mix(vec3(0.60,0.60,0.54),T*(0.80+0.36*mix(s,0.5,far)),g); gl=0.55*g; n=normalize(n+vec3(h1(id+3.0)-0.5,h1(id+7.0)-0.5,0.0)*0.05*(1.0-far)); }
      else if(uK>1.5 && uK<2.5){ /* slabs: joints every few feet, damp here and there */ vec2 g=vec2(q.x/17.0+0.12,q.y/13.0+0.38); vec2 f=abs(fract(g)-0.5); vec2 fw=fwidth(g); float j=max(smoothstep(0.5-0.0060-fw.x,0.5-0.0022,f.x),smoothstep(0.5-0.0075-fw.y,0.5-0.003,f.y)); vec3 t=texture2D(uA,q*0.115).rgb; float wet=smoothstep(0.52,0.60,vn(q*0.17+3.0)*0.62+vn(q*0.55)*0.28+vn(q*1.9)*0.10); T*=mix(1.0,t.r*2.0,0.9)*(0.90+0.20*vn(q*0.09+floor(g)*7.0)); T*=(1.0-0.42*wet)*(1.0-0.62*j); gl=0.06+0.55*wet; n=normalize(n+vec3(vn(q*2.1)-0.5,0.0,vn(q*2.1+9.0)-0.5)*0.05); }
      else if(uK>2.5 && uK<3.5){ vec3 t=texture2D(uA,q*uTx).rgb; T=pow(t,vec3(1.7))*uAmt*(0.7+0.6*vn(q*0.3)); }
      else if(uAmt>0.0 && uK<8.5){ vec3 t=texture2D(uA,q*uTx).rgb; T*=mix(vec3(1.0),pow(t*2.0,vec3(1.3)),uAmt); }
      if(u<-1.03 && p.x>100.0 && p.x<197.0 && uK<1.5 && (p.x>129.0||p.z>6.2)){ gl_FragColor=vec4(tone(under(p,n,T*1.25)),1.0); return; }
      vec3 pc=poolC(p.xz); float dn=dance(p); vec3 sky=vec3(0.40,0.34,0.60)*A*(0.72+0.28*n.y), warm=vec3(1.0,0.62,0.26)*Wm; vec3 pool=pc*Q*dn*3.3;
      if(uK>0.5&&uK<1.5) pool*=1.25; col=T*(sky*1.15+warm*1.05+pool);
      if(uShP.w>0.0){ float dy=uShP.y-vW.y; float band=smoothstep(-6.0,-1.0,dy)*(1.0-smoothstep(16.0,70.0,dy)); vec2 k=vec2(vW.x-uShP.x, vW.z-uShZ)/(uShR*(1.0+uShP.z/220.0)); float s2=(1.0-smoothstep(0.12,1.0,length(k)))*band*uShP.w/(1.0+uShP.z/140.0); col*=1.0-0.62*s2*smoothstep(0.0,0.5,n.y); }
      float ndv=clamp(dot(n,V),0.0,1.0), F=0.04+0.96*pow(1.0-ndv,5.0); vec3 R=reflect(-V,n); vec3 env=mix(vec3(0.17,0.13,0.20),vec3(0.07,0.06,0.13),clamp(R.y*1.4,0.0,1.0))*A*1.6; env+=pc*Q*dn*1.4*smoothstep(0.35,-0.2,R.y)+warm*0.30; if(p.x>96.0&&p.x<200.0) env+=pc*0.10*smoothstep(0.5,0.0,abs(R.y))*smoothstep(8.0,0.0,u);
      col+=env*gl*(F*1.6+0.05); col=mix(col, vec3(0.060,0.048,0.092), (1.0-exp(-max(0.0,dc-44.0)/130.0))); gl_FragColor=vec4(tone(col*1.28),1.0); }`;
  const NP_K={ /* kind, picture, scale, how much, gloss, both sides */
    deck:[2,"deck",0,0,0], soil:[0,"stucco",.4,.8,0], lawn:[0,"stucco",.5,.8,0], conc:[0,"deck",.16,1.0,.10], wallc:[0,"conc",.085,1.25,.06], shell:[4], tile:[1,"",0,0,.5], tilec:[1,"",0,0,.5], stucco:[0,"stucco",.16,1.3,0], white:[0,"",0,0,.06], glow:[5], lens:[8], hedge:[3,"hedge",.115,1.9,0], fence:[3,"fence",.085,2.6,0], sign:[6,"sign",0,0,0], wicker:[0,"wick",.42,1.0,.18], green:[0,"stucco",.55,.5,.02], towel:[0,"stucco",1.3,2.2,0], dark:[0,"",0,0,.35], wood:[0,"fence",.16,.0,.04], canvas:[0,"",0,0,0,1], clearc:[0,"",0,0,.9], sprig:[9,"sprig",0,0,.1,1], leafk:[7,"",0,0,.06,1], grass:[7,"",0,0,0,1], petal:[7,"",0,0,0,1], spine:[0,"",0,0,0,1], stem:[7,"",0,0,.05], frond:[7,"",0,0,.05,1], shag:[0,"",0,0,0,1], thatch:[0,"",0,0,0], trunk:[0,"",0,0,0], bark:[0,"stucco",.6,1.4,0], cact:[0,"stucco",.9,.8,.06], agave:[0,"",0,0,.10], rock:[0,"stucco",.5,1,0] };
  const NPM={}; function npTex(n){ const S=NPM.__t&&NPM.__t.s===scene ? NPM.__t : (NPM.__t={s:scene}); if(S[n]) return S[n]; const cv=document.createElement("canvas"); cv.width=cv.height=4; const c=cv.getContext("2d"); c.fillStyle="#808080"; c.fillRect(0,0,4,4); const t=new T3.CanvasTexture(cv); t.flipY=false; t.wrapS=t.wrapT=n==="atlas"||n==="sign"||n==="sprig"?T3.ClampToEdgeWrapping:T3.RepeatWrapping; t.anisotropy=8; const src=(window.NP_TEX||{})[n]; if(src){ const im=new Image(); im.onload=()=>{ t.dispose(); t.image=im; t.needsUpdate=true; }; im.src=src; } return S[n]=t; }
  const npShare=()=>({ uTime:FOGU.time, uC0:NP_U.uC0, uC1:NP_U.uC1, uWv:NP_U.uWv, uGR:NP_U.uGR, uLm:NP_U.uLm, uHot:NP_U.uHot });
  function npMat(k){ if(NPM[k] && NPM[k].__s===scene) return NPM[k]; const q=NP_K[k]||[0,"",0,0,0]; const m=NPM[k]=new T3.ShaderMaterial({ vertexShader:NP_VS.replace("__GR__",String(LEVELS[levelIdx].gr)), fragmentShader:NP_FS, extensions:{derivatives:true}, side:q[5]?T3.DoubleSide:T3.FrontSide, uniforms:Object.assign(npShare(),{ uK:{value:q[0]}, uTx:{value:q[2]||0}, uAmt:{value:q[3]||0}, uSpec:{value:q[4]||0}, uA:{value:npTex(q[1]||"stucco")}, uPu:PUSHU.value?PUSHU:{value:new T3.Vector4()}, uShP:SHU.p, uShR:SHU.r, uShZ:SHU.z }) }); m.__s=scene; return m; }
  /* blown vinyl and umbrella cloth: they move, so their light is worked out where they are. The pool shines up through both */
  function npSoft(cloth){ return new T3.ShaderMaterial({ side:cloth?T3.DoubleSide:T3.FrontSide, uniforms:Object.assign(npShare(),{ uA:{value:npTex("atlas")}, uM:{value:0}, uBl:{value:0}, uWL:{value:0} }), vertexShader:(cloth?"#define CLOTH\n":"")+`attribute vec3 acol; attribute float aao; attribute vec2 auv;
      #ifdef CLOTH
      attribute vec3 pos2, nrm2; uniform float uM, uBl;
      #endif
      uniform float uTime; varying vec3 vW, vN, vC; varying float vA; varying vec2 vU; void main(){ vec3 q=position, n=normal;
      #ifdef CLOTH
      float e=uM; q=mix(position,pos2,e); float a0=sin(e*3.1416); q.xz*=1.0+0.18*a0; q.y+=a0*0.9; float r=length(pos2.xz); q.y+=uBl*smoothstep(9.5,0.0,r)+sin(uTime*1.3+pos2.x*0.5)*0.05*e*r*0.25; n=normalize(mix(normal,nrm2,smoothstep(0.3,0.7,e)));
      #endif
      vec4 w=modelMatrix*vec4(q,1.0); vW=w.xyz; vN=normalize(mat3(modelMatrix)*n); vC=acol; vA=aao; vU=auv; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader:(cloth?"#define CLOTH\n":"")+NP_LIB+`varying vec3 vW, vN, vC; varying float vA; varying vec2 vU; uniform sampler2D uA; uniform float uWL; void main(){ vec3 p=vW/32.0; float u=p.y+uGR; vec3 n=normalize(vN), V=normalize(cameraPosition-vW); if(!gl_FrontFacing) n=-n; vec3 T=pow(vA>0.5 ? texture2D(uA,vU).rgb : vC, vec3(2.2)); vec3 pc=poolC(p.xz); float dn=dance(p), up=n.y*0.5+0.5, ndv=clamp(dot(n,V),0.0,1.0);
      #ifdef CLOTH
      float h=exp(-max(0.0,u-4.0)*0.045), nearp=smoothstep(40.0,100.0,p.x); vec3 L=vec3(0.50,0.42,0.72)*(0.34+0.52*up)+pc*(1.0-up)*(0.25+0.75*nearp)*dn*0.55*h+vec3(1.0,0.62,0.28)*(0.12+0.18*(1.0-up)); if(!gl_FrontFacing) L+=vec3(0.16,0.13,0.20); vec2 cu=vU*vec2(8.0,1.0); float sg=abs(fract(cu.x)-0.5)*2.0, sw=fwidth(cu.x)*2.0; float seam=vA>0.5?0.0:smoothstep(0.965-sw,0.985,sg); float hem=smoothstep(0.945,0.955,cu.y)*(1.0-smoothstep(0.958,0.966,cu.y)); T*=(0.93+0.07*sin(cu.y*240.0))*(0.90+0.10*vn(vec2(cu.x*3.0,cu.y*26.0)))*(1.0-0.30*seam)*(1.0-0.35*hem)*(0.80+0.20*smoothstep(0.0,0.55,1.0-abs(sg-0.45)*1.2))*(0.88+0.12*smoothstep(0.0,0.4,cu.y)); vec3 col=T*L*1.02;
      #else
      vec3 L=vec3(0.46,0.39,0.68)*(0.30+0.62*up)+pc*((1.0-up)*1.25+0.16)*(0.45+0.55*dn)+vec3(1.0,0.66,0.34)*0.34*pow(max(0.0,dot(n,normalize(vec3(-0.35,0.45,-0.82)))),1.5); vec3 col=T*L*1.25+T*pc*0.16*exp(-max(0.0,u-uWL)*0.55);
      vec3 R=reflect(-V,n); float F=0.045+0.9*pow(1.0-ndv,4.5); vec3 env=mix(vec3(0.60,0.46,0.62),vec3(0.16,0.13,0.26),smoothstep(0.0,0.7,R.y)); env=mix(env,pc*(0.6+0.7*dn),smoothstep(0.05,-0.25,R.y)); col+=env*F*1.1; col+=vec3(1.0,0.86,0.66)*pow(max(0.0,dot(R,normalize(vec3(-0.45,0.62,0.50)))),60.0)*0.9+vec3(0.75,0.72,1.0)*pow(max(0.0,dot(R,normalize(vec3(0.5,0.75,0.35)))),26.0)*0.22;
      if(u<uWL+0.02) col=mix(col,T*pc*(0.5+0.5*dn),0.6); else col*=1.0-0.35*smoothstep(0.22,0.0,u-uWL);
      #endif
      gl_FragColor=vec4(tone(col),1.0); }` }); }
  /* THE WATER. It bends the lit pool under it (a copy of the picture), glows in the lamps' beams, mirrors the evening, the lit hedge and the porch; wind wavelets, rings off everything he does, foam webs where the hot tub spills in */
  function npWater(spa){ return new T3.ShaderMaterial({ transparent:true, depthWrite:false, uniforms:Object.assign(npShare(),{ uFB:{value:null}, uRes:{value:new T3.Vector2(1,1)}, uOK:{value:0}, uWT:{value:0}, uJ:{value:Array.from({length:6},()=>new T3.Vector4(0,0,0,0))}, uRing:{value:Array.from({length:12},()=>new T3.Vector4(0,0,-9,0))} }),
    vertexShader:(spa?"#define SPA\n":"")+`uniform float uWT, uTime; uniform vec4 uJ[6]; varying vec3 vW; varying float vJ; void main(){ vec4 w=modelMatrix*vec4(position,1.0); float k=w.x/32.0; w.y-=0.55*32.0*(0.14*sin(k*0.18-uWT*0.9)+0.10*sin(k*0.55-uWT*1.6)+0.05*sin(k*1.3+uWT*2.3)); vJ=0.0;
      #ifdef SPA
      vec2 b=w.xz/32.0; float hh=0.0; for(int i=0;i<6;i++){ float r=distance(b,uJ[i].xy), g=exp(-r*r/(2.4+uJ[i].w*1.6)); vJ=max(vJ,g*(0.75+0.25*sin(uTime*5.0+float(i)*2.0))); hh+=g*uJ[i].w*(0.42+0.13*sin(uTime*(7.0+float(i))+float(i)*1.7)+0.10*sin(uTime*13.0+r*3.5+float(i)))+g*uJ[i].z*1.5; } hh+=0.06*sin(b.x*2.9+uTime*6.1)*sin(b.y*3.3-uTime*5.3)+0.05*sin(b.x*5.7-uTime*8.0+b.y*2.0)+0.04*sin(b.y*7.1+uTime*9.0); w.y+=32.0*hh;
      #endif
      vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader:(spa?"#define SPA\n":"")+NP_LIB+`varying vec3 vW; varying float vJ; uniform float uOK; uniform sampler2D uFB; uniform vec2 uRes; uniform vec4 uRing[12]; uniform vec4 uJ[6];
      /* a raft of bubbles: each cell a dome with a bright rim and a glint, popping and coming again */
      vec3 bubs(vec2 p, float t){ vec2 i=floor(p), f=fract(p); float d1=9.0, d2=9.0; vec2 bo=vec2(0.0); float id=0.0; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 c=vec2(float(x),float(y)); float h=h1(i+c), k=h1(i+c+17.0); vec2 o=c+vec2(h,k)*0.8+0.1*sin(t*(1.0+h*2.0)+vec2(k,h)*6.28)-f; float d=dot(o,o); if(d<d1){ d2=d1; d1=d; bo=o; id=h; } else if(d<d2) d2=d; } float e=sqrt(d2)-sqrt(d1), life=fract(t*(0.25+0.5*id)+id*7.0); float rim=smoothstep(0.16,0.02,e), gl=smoothstep(0.16,0.04,length(bo-vec2(-0.13,0.16))); return vec3(rim,gl,step(life,0.86)*(1.0-smoothstep(0.30,0.62,sqrt(d1)))); }
      void main(){ vec2 q=vW.xz/32.0; float t=uTime; vec3 V=normalize(cameraPosition-vW); float dc=distance(cameraPosition,vW)/32.0;
        vec2 sp=vec2(116.6,7.6); float ds=distance(q*vec2(1.0,1.15),sp*vec2(1.0,1.15)); float chop=exp(-ds*ds/60.0);
        #ifdef SPA
        chop=0.9+1.2*vJ; vec2 f=q*1.25+vec2(0.0,t*0.10);
        #else
        vec2 f=q-vec2(t*0.16,t*0.10);
        #endif
        float w1=vn(f*0.34+t*0.05)*3.4, w2=vn(f*0.85+9.0-t*0.06)*2.8; vec2 g=vec2(0.0);
        g+=vec2(0.9,0.45)*cos(dot(f,vec2(1.05,0.60))+w1+t*0.75)*0.62; g+=vec2(-0.4,0.92)*cos(dot(f,vec2(-0.9,1.9))+w2-t*0.85)*0.55; g+=vec2(0.96,-0.28)*cos(dot(f,vec2(3.1,-1.1))+w2*1.5+t*1.35)*0.36; g+=vec2(0.3,0.95)*cos(dot(f,vec2(1.5,4.9))+w1*1.8-t*1.7)*0.30; g+=vec2(-0.8,0.55)*cos(dot(f,vec2(-5.9,3.9))+w2*2.1+t*2.2)*0.20; g+=vec2(0.6,0.8)*cos(dot(f,vec2(6.5,8.8))+w1*2.5+t*3.1)*0.13*(1.0-smoothstep(14.0,40.0,dc));
        float calm=0.55+0.9*vn(q*0.11+vec2(t*0.03,1.0)); g*=0.115*(calm+1.5*chop); float rg=0.0;
        for(int i=0;i<12;i++){ vec4 R=uRing[i]; float a=t-R.z; if(a<0.0||a>3.4||R.w<=0.0) continue; vec2 d=q-R.xy; float r=length(d)+0.001, fr=0.3+a*2.6, k=exp(-pow((r-fr)/(0.34+a*0.34),2.0))*(1.0-a/3.4)*R.w; g+=d/r*sin((r-fr)*7.5)*k*0.42; rg+=k; }
        #ifdef SPA
        for(int i=0;i<6;i++){ vec2 dj=q-uJ[i].xy; float r=length(dj); g+=dj*exp(-r*r/(2.4+uJ[i].w*1.6))*0.45*uJ[i].w*(1.0+uJ[i].z); g+=dj/(r+0.2)*sin(r*4.6-t*9.0+float(i))*0.17*exp(-r*0.55)*uJ[i].w; } g+=vec2(vn(q*2.6+t*2.6)-0.5,vn(q*2.6-t*2.8+5.0)-0.5)*(0.30+0.8*vJ); g+=vec2(vn(q*6.5-t*4.6)-0.5,vn(q*6.5+t*4.3+2.0)-0.5)*(0.22+0.4*vJ);
        #else
        g+=(q-sp)/(ds+0.3)*sin(ds*3.6-t*6.0)*0.16*exp(-ds*0.20);
        #endif
        vec3 N=normalize(vec3(-g.x,1.0,-g.y)); float ndv=clamp(dot(N,V),0.02,1.0); vec3 pc=poolC(q);
        vec2 px=gl_FragCoord.xy/uRes, off=vec2(g.x,-g.y*0.8)*0.115*min(1.0,30.0/dc); vec2 a0=clamp(px+off,0.002,0.998); vec3 b=texture2D(uFB,a0).rgb; b=vec3(texture2D(uFB,clamp(px+off*1.05,0.002,0.998)).r,b.g,texture2D(uFB,clamp(px+off*0.95,0.002,0.998)).b); b=pow(max(b,0.0),vec3(2.2)); if(uOK<0.5) b=pc*0.4;
        /* the beams: light hanging in the water itself */
        float be=0.0; for(int i=0;i<3;i++){ vec2 d=q-uLm[i].xz; float r=length(d); be+=exp(-r*0.055)*(0.55+0.45*vn(vec2(atan(d.y,d.x)*5.0,t*0.25+float(i)*9.0))); }
        #ifdef SPA
        be=1.1+1.6*vJ+0.5*vn(q*1.2-t*0.9);
        #endif
        vec3 clr=b*mix(vec3(1.0),pc/max(max(pc.r,pc.g),pc.b),0.30)+pc*(0.045+0.11*be);
        /* the wave fronts gather the light from under them */
        float fc=net(q*0.24+g*1.4,t*0.38); clr+=pc*fc*0.16*(0.5+be);
        vec3 R=reflect(-V,N); R.y=abs(R.y); float hz=max(0.05,-R.z); float hx=q.x+R.x/hz*(22.0+q.y), hy=R.y/hz*(22.0+q.y); vec3 sky=mix(vec3(0.46,0.32,0.44),vec3(0.115,0.090,0.20),smoothstep(0.12,0.85,R.y)); sky+=vec3(0.15,0.09,0.13)*smoothstep(0.45,0.75,vn(vec2(hx*0.05,R.y*6.0)))*(1.0-R.y); vec3 hedge=vec3(0.012,0.016,0.007)+vec3(0.34,0.36,0.09)*exp(-pow((mod(hx+6.0,15.0)-7.5)/3.4,2.0))*exp(-hy*0.16)*1.1; vec3 env=mix(hedge,sky,smoothstep(12.0,15.0,hy));
        #ifdef SPA
        env=sky;
        #endif
        if(R.z>0.0) env=sky*0.8;
        vec2 pl=vec2(hx-134.0,hy-26.0); env+=vec3(1.0,0.62,0.24)*0.0*pl.x; float F=0.022+0.978*pow(1.0-ndv,4.6); F=clamp(F*1.25,0.0,0.85); vec3 col=mix(clr,env*1.15,F);
        col+=vec3(1.0,0.80,0.62)*pow(max(0.0,dot(R,normalize(vec3(-0.55,0.42,-0.72)))),260.0)*1.6+vec3(0.80,0.74,1.0)*pow(max(0.0,dot(R,normalize(vec3(0.25,0.80,-0.55)))),120.0)*0.30; col+=(pc*0.55+0.10)*rg*0.16;
        /* foam: thin webs and islands, as in his photo of the spill */
        float fl=0.0; vec2 fo=q-vec2(0.0,0.0);
        #ifdef SPA
        float fr=vn(q*0.55+vec2(t*0.20,-t*0.16))*0.6+vn(q*1.6-vec2(t*0.5,t*0.3))*0.4; float cov=clamp(smoothstep(0.42,0.62,fr)*0.75+vJ*1.25,0.0,1.0); vec2 dr=q+vec2(vn(q*0.8+t*0.35),vn(q*0.8-t*0.3+4.0))*1.1+vec2(t*0.12,-t*0.18); vec3 b1=bubs(dr*2.3,t), b2=bubs(dr*5.2+3.0,t*1.4), b3=bubs(dr*10.5,t*1.9); float raft=smoothstep(0.30,0.62,cov+0.25*(vn(q*3.4+t)-0.5));
        fl=raft*(0.30+0.34*b1.x+0.30*b2.x+0.22*b3.x)+raft*0.25*vJ; col+=(pc*0.55+vec3(0.55,0.55,0.56))*raft*(b1.y*b1.z*0.75+b2.y*0.35); fl=max(fl,0.55*smoothstep(0.55,0.95,vJ)*(0.6+0.4*vn(q*7.0+t*6.0)));
        /* single bubbles rising in the clear water between */ col+=(pc*0.5+0.18)*(1.0-raft)*(b2.x*b2.z*0.35+b1.x*b1.z*0.20)*smoothstep(0.35,0.6,vn(q*1.1+7.0+t*0.2)); float ed=min(min(q.x-95.6,125.4-q.x),min(3.4-q.y,q.y+8.2)); fl=max(fl,0.6*smoothstep(0.55,0.05,ed+0.3*vn(q*4.0+t*1.3))*(0.55+0.45*b2.x));
        #else
        float ang=atan(q.y-sp.y,q.x-sp.x); vec2 o=q-normalize(q-sp+0.001)*t*0.55; float fw=net(o*0.62+vn(o*0.7)*0.7,1.3+t*0.08); fl=smoothstep(0.26,0.72,fw)*smoothstep(0.50,0.66,vn(o*0.45+3.0))*exp(-ds*0.085)*0.85+smoothstep(0.50,0.72,vn(q*3.6+vec2(t*1.3,-t*1.9))*0.55+vn(q*8.0+t*2.0)*0.45+0.55*exp(-ds*ds/5.0)-0.12)*exp(-ds*ds/16.0);
        float ed=min(min(abs(q.x-129.0)+step(6.2,q.y)*9.0,abs(q.y+9.5)),abs(q.x-197.0)); fl=max(fl,0.30*smoothstep(0.20,0.02,ed+0.10*vn(q*3.0+t*0.5)));
        #endif
        vec3 fcB=(pc*0.55+vec3(0.30,0.28,0.34));
        #ifdef SPA
        fcB=pc*0.42+vec3(0.56,0.56,0.58);
        #endif
        col=mix(col,fcB,clamp(fl,0.0,0.88)); gl_FragColor=vec4(tone(col),1.0); }` }); }
  function npSpill(){ return new T3.ShaderMaterial({ transparent:true, depthWrite:false, side:T3.DoubleSide, uniforms:Object.assign(npShare(),{ uFB:{value:null}, uRes:{value:new T3.Vector2(1,1)}, uOK:{value:0} }), vertexShader:`attribute vec3 acol; varying vec3 vC, vW; void main(){ vec4 w=modelMatrix*vec4(position,1.0); vW=w.xyz; vC=acol; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader:NP_LIB+`varying vec3 vC, vW; uniform sampler2D uFB; uniform vec2 uRes; uniform float uOK; void main(){ float u=vC.r, v=vC.g, t=uTime; vec3 p=vW/32.0; vec3 pc=poolC(p.xz); float w=0.10*vn(vec2(v*3.0-t*1.3,1.0)); float s=vn(vec2(u*9.0+vn(vec2(u*4.0,v*1.5-t*0.8))*1.5,v*1.1-t*1.6))*0.45+vn(vec2(u*26.0,v*2.0-t*3.2))*0.35+vn(vec2(u*60.0,v*3.0-t*4.4))*0.20; vec2 px=gl_FragCoord.xy/uRes+vec2((s-0.5)*0.035,0.01*(s-0.5)); vec3 b=pow(texture2D(uFB,clamp(px,0.002,0.998)).rgb,vec3(2.2));
      float st=smoothstep(0.52,0.78,s), low=smoothstep(0.35,1.0,v); vec3 col=b*0.86+pc*(0.05+0.10*low)+ (pc*0.55+vec3(0.22,0.21,0.27))*st*(0.35+0.55*low); col+=pc*0.35*pow(s,5.0); float e=smoothstep(0.0,0.05+w*0.5,u)*smoothstep(1.0,0.95-w*0.5,u); float gap=mix(1.0,smoothstep(0.24,0.40,s+0.16*(1.0-v)),low*0.85); gl_FragColor=vec4(tone(col),e*gap*smoothstep(0.0,0.06,v)*smoothstep(1.0,0.96,v)*0.96); }` }); }
