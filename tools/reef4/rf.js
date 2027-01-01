  /* ================= CORAL REEF, remade (v1283, Eric: "Improve the quality of the underwater world. The eels need to be new big creatures and remake level as you want") =================
     One reef of Blender rock and some 1,900 corals grown on it (tools/reef4). Every corner carries two traced lights: how much open water it sees, how much sun reaches it. The net of light, the haze and the relief of each coral are worked out here. */
  const RFU={ uGR:{value:0} };
  const RF_LIB=PO_NOISE+`uniform float uTime, uGR;
    float net(vec2 q, float t){ q=mod(q*2.1,6.28318)-250.0; vec2 i=q; float c=1.0; for(int n=0;n<4;n++){ float s=t*(1.0-(3.5/float(n+1))); i=q+vec2(cos(s-i.x)+sin(s+i.y), sin(s-i.y)+cos(s+i.x)); c+=1.0/length(vec2(q.x/(sin(i.x+s)/0.005), q.y/(cos(i.y+s)/0.005))); } c=1.17-pow(c/4.0,1.4); return pow(abs(c),8.0); }
    float caus(vec3 p){ vec2 q=p.xz+p.y*vec2(0.36,-0.55); return min(1.5, net(q*0.13+vec2(0.0,uTime*0.02),uTime*0.34)+0.6*net(q*0.21+4.0,uTime*0.30+2.0)); }
    vec3 blue(float u){ float k=clamp((u+14.0)/50.0,0.0,1.0); return mix(mix(vec3(0.006,0.075,0.20),vec3(0.016,0.27,0.46),smoothstep(0.0,0.5,k)),vec3(0.16,0.66,0.78),smoothstep(0.42,1.0,k)); }
    vec3 haze(vec3 col, vec3 w, float u){ float d=distance(cameraPosition,w)/32.0; float f=1.0-exp(-max(0.0,d-17.0)/34.0); col*=mix(vec3(1.0),vec3(0.50,0.92,1.0),clamp((d-14.0)/40.0,0.0,1.0)); return mix(col,blue(u),f); }
    vec3 tone(vec3 x){ x=max(x,0.0); float l=dot(x,vec3(0.3,0.5,0.2)); x=max(vec3(0.0),mix(vec3(l),x,1.18)); x=mix(x, 0.62+0.38*(1.0-exp(-(x-0.62)/0.38)), step(0.62,x)); return pow(x,vec3(1.0/2.2)); }
    vec3 sunD(){ return normalize(vec3(-0.30,0.84,0.46)); }
    vec3 bump(vec3 p, vec3 n, float h, float a){ vec3 dx=dFdx(p), dy=dFdy(p); vec3 r1=cross(dy,n), r2=cross(n,dx); float det=dot(dx,r1); vec3 g=sign(det)*(dFdx(h)*r1+dFdy(h)*r2); return normalize(abs(det)*n-a*g); }
    vec3 light(vec3 p, vec3 n, float A, float S){ float c=caus(p), nl=max(0.0,dot(n,sunD())); vec3 sky=vec3(0.30,0.60,0.74)*A*(0.62+0.38*n.y), up=vec3(0.52,0.46,0.30)*A*max(0.0,0.35-n.y)*0.42; return sky*0.95+up+vec3(1.34,1.22,0.98)*S*(nl*0.85+0.15)*(0.50+1.35*c*(0.35+0.65*max(0.0,n.y))); }`;
  const RF_VS=`attribute vec3 acol; attribute float aao; attribute vec2 auv; varying vec3 vW, vN, vC; varying float vA; varying vec2 vU; uniform float uK, uTime; uniform vec4 uPu;
    void main(){ vec3 q=position; vec4 w=modelMatrix*vec4(q,1.0); float t=uTime; vec3 N=mat3(modelMatrix)*normal;
      if(uK>3.5 && uK<4.5){ float a=sin(t*0.9+w.x*0.012+w.y*0.010)+0.5*sin(t*1.7+w.x*0.03); w.x+=a*1.3; w.z+=a*0.8; }
      if(uK>4.5 && uK<5.5){ float h=auv.y*auv.y, f=auv.x*43.0; vec2 s=vec2(sin(t*1.1+w.x*0.016+f*0.12),cos(t*0.9+w.z*0.02+f*0.10)); w.xz+=(s*6.0+vec2(sin(t*2.1+f),cos(t*1.8+f))*2.2)*h; vec2 d=w.xz-uPu.xz; float r=length(d)/32.0; w.xz+=normalize(d+vec2(0.01))*h*12.0*(1.0-smoothstep(0.4,1.6,r))*(1.0-smoothstep(1.0,2.4,abs(w.y-uPu.y)/32.0)); }
      vW=w.xyz; vN=normalize(N); vC=acol; vA=aao; vU=auv; gl_Position=projectionMatrix*viewMatrix*w; }`;
  const RF_FS=RF_LIB+`varying vec3 vW, vN, vC; varying float vA; varying vec2 vU; uniform float uK; uniform sampler2D uA; uniform vec4 uShP; uniform vec2 uShR; uniform float uShZ;
    vec3 tri(vec3 p, vec3 a, float s){ return texture2D(uA,p.zy*s).rgb*a.x+texture2D(uA,p.xz*s).rgb*a.y+texture2D(uA,p.xy*s).rgb*a.z; }
    void main(){ vec3 p=vW/32.0; float u=p.y+uGR; vec3 n=normalize(vN), V=normalize(cameraPosition-vW); if(!gl_FrontFacing) n=-n; vec3 T=pow(vC,vec3(2.2)); float A=vA*1.1, S=vU.x, gl=0.0, far=smoothstep(26.0,60.0,distance(cameraPosition,vW)/32.0); vec3 a=abs(n); a=pow(a,vec3(5.0)); a/=(a.x+a.y+a.z);
      if(uK>3.5 && uK<4.5){ vec4 t=texture2D(uA,vU); float al=(t.a-0.45)/max(fwidth(t.a),0.04)+0.5; if(al<0.5) discard; vec3 c=T*(0.35+0.95*t.r); c=mix(c,c*0.55+vec3(0.55,0.50,0.46)*(0.3+T),t.g*0.55); float L=vA; float back=0.5+0.5*dot(n,sunD()); gl_FragColor=vec4(tone(haze(c*(vec3(0.34,0.52,0.60)*(0.25+0.75*L)+vec3(1.25,1.14,0.92)*L*(0.45+0.55*back)*(0.60+0.9*caus(p))),vW,u)),1.0); return; }
      if(uK<0.5 || uK>6.5){ /* reef rock: old limestone, pitted, grown over in crusts of pink, violet, rust and green; pale sand lying where he walks */
        vec3 t=tri(p,a,0.12), t2=tri(p,a,0.34); float h=t.r*0.7+t2.r*0.3; n=bump(p,n,t.r*0.34,1.0-far); float e1=vn(p.xy*1.9+p.z*1.4)-0.5, e2=vn(p.xy*2.3-p.z*1.7+9.0)-0.5; float m1=vn(p.xy*0.34+p.z*0.31)+0.16*e1+0.10*(t.r-0.5), m2=vn(p.xy*0.27+p.z*0.37+17.0)+0.16*e2+0.10*(t.b-0.5), m3=vn(vec2(p.x*0.22-p.z*0.3,p.y*0.41)+40.0)+0.15*e1;
        T=mix(vec3(0.34,0.25,0.22),vec3(0.62,0.52,0.44),t.r); T=mix(T,mix(vec3(0.52,0.10,0.24),vec3(0.86,0.30,0.44),t2.r),smoothstep(0.52,0.58,m1)); T=mix(T,mix(vec3(0.19,0.09,0.36),vec3(0.46,0.30,0.70),t2.r),smoothstep(0.60,0.66,m2)); T=mix(T,mix(vec3(0.46,0.15,0.03),vec3(0.90,0.42,0.10),t2.r),smoothstep(0.69,0.74,m3)); T=mix(T,mix(vec3(0.10,0.19,0.07),vec3(0.36,0.50,0.16),t2.r),smoothstep(0.34,0.28,m2)*0.85); T*=(0.62+0.72*t2.r)*(1.0-0.40*t.g)*(0.86+0.28*vn(p.xy*0.8+p.z));
        float sd=smoothstep(0.72,0.93,vN.y)*smoothstep(3.4,1.6,abs(p.z)); sd*=smoothstep(0.25,0.55,vn(p.xz*1.1)+0.45*sd); T=mix(T,vec3(0.86,0.74,0.52)*(0.80+0.3*t2.r),sd*0.90); n=normalize(mix(n,normalize(vN),sd*0.75)); }
      else if(uK<1.5){ vec3 t=tri(p,a,0.33); n=bump(p,n,t.r*0.16,1.0-far); T=mix(T*0.30,T*1.18,smoothstep(0.15,0.85,t.r)); T+=T*t.g*0.25; }
      else if(uK<2.5){ vec3 t=tri(p,a,0.34); n=bump(p,n,t.r*0.10,1.0-far); T=mix(T*0.62,T*1.25,t.r); T=mix(T,T*0.28+vec3(0.10,0.20,0.10),t.g*0.75); }
      else if(uK<3.5){ vec3 t=tri(p,a,0.42); n=bump(p,n,t.r*0.07,1.0-far); T*=0.66+0.62*t.r; }
      else if(uK<5.5){ T*=1.05; }
      else { /* sand: ripples the swell has combed, pale grains, shell grit */ vec3 t=texture2D(uA,p.xz*0.23).rgb; float w=vn(p.xz*0.11)*9.0+vn(p.xz*0.43)*1.6; float q=p.x*2.3+p.z*0.9+w; float rp=0.5+0.5*sin(q+0.35*sin(q)); rp=mix(rp,0.5,smoothstep(20.0,46.0,distance(cameraPosition,vW)/32.0)); n=bump(p,n,rp*0.085+t.r*0.05,1.0-far*0.7); T=mix(vec3(0.60,0.50,0.36),vec3(0.90,0.80,0.61),0.25+0.45*rp+0.45*(t.r-0.4)); T*=1.0-0.18*t.g; float g=h1(floor(p.xz*26.0)); T+=(step(0.985,g)*0.16-step(g,0.02)*0.14)*(1.0-far); }
      vec3 L=light(p,n,A,S); if(uK>4.5&&uK<5.5) L+=vec3(0.30,0.34,0.34)*A+vec3(0.5,0.46,0.38)*S*0.4;
      if(uShP.w>0.0){ float dy=uShP.y-vW.y; float band=smoothstep(-8.0,-1.0,dy)*(1.0-smoothstep(20.0,90.0,dy)); vec2 k=vec2(vW.x-uShP.x, vW.z-uShZ)/(uShR*(1.0+uShP.z/220.0)); L*=1.0-0.58*(1.0-smoothstep(0.12,1.0,length(k)))*band*uShP.w/(1.0+uShP.z/140.0)*smoothstep(0.0,0.5,n.y); }
      vec3 col=T*L*1.12; float ndv=clamp(dot(n,V),0.0,1.0); col+=vec3(0.10,0.34,0.42)*pow(1.0-ndv,3.0)*A*(uK>5.5&&uK<6.5?0.15:0.45)*(0.4+0.6*max(0.0,n.y+0.4)); if(uK<5.5&&uK>0.5) col+=T*T*0.16*A;
      gl_FragColor=vec4(tone(haze(col,vW,u)),1.0); }`;
  const RFK={ rock:[0,"rock"], brain:[1,"brain"], star:[2,"star"], skin:[3,"skin"], cut:[4,"cut",1], tent:[5,"skin",1], sand:[6,"rock"], far:[7,"rock"] }, RFM={};
  function rfTex(n){ const S=RFM.__t&&RFM.__t.s===scene ? RFM.__t : (RFM.__t={s:scene}); if(S[n]) return S[n]; const cv=document.createElement("canvas"); cv.width=cv.height=4; const c=cv.getContext("2d"); c.fillStyle="#808080"; c.fillRect(0,0,4,4); const t=new T3.CanvasTexture(cv); t.flipY=false; const tile=/brain|star|rock|skin/.test(n); t.wrapS=t.wrapT=tile?T3.RepeatWrapping:T3.ClampToEdgeWrapping; t.anisotropy=6; const src=(window.RF_TEX||{})[n]; if(src){ const im=new Image(); im.onload=()=>{ t.dispose(); t.image=im; t.needsUpdate=true; }; im.src=src; } return (S[n]=t); }
  const rfShare=()=>({ uTime:FOGU.time, uGR:RFU.uGR });
  function rfMat(k){ if(RFM[k] && RFM[k].__s===scene) return RFM[k]; const q=RFK[k]||[3,"skin"]; const m=RFM[k]=new T3.ShaderMaterial({ vertexShader:RF_VS, fragmentShader:RF_FS, extensions:{derivatives:true}, side:q[2]?T3.DoubleSide:T3.FrontSide, uniforms:Object.assign(rfShare(),{ uK:{value:q[0]}, uA:{value:rfTex(q[1])}, uPu:PUSHU.value?PUSHU:{value:new T3.Vector4()}, uShP:SHU.p, uShR:SHU.r, uShZ:SHU.z }) }); m.__s=scene; return m; }
  /* ---- the big ones. kind: 1 bent along a spine (eels, the octopus's arms), 2 shark, 3 manta, 0 as modeled */
  const RF_N=26;
  function rfBeast(kind, skin, pat){ return new T3.ShaderMaterial({ side:T3.FrontSide, extensions:{derivatives:true}, defines:{ KIND:kind, PAT:pat||0, NP:RF_N }, uniforms:Object.assign(rfShare(),{ uA:{value:rfTex(skin||"skin")}, uP:{value:Array.from({length:RF_N},()=>new T3.Vector3())}, uU:{value:Array.from({length:RF_N},()=>new T3.Vector3(0,1,0))}, uL:{value:new T3.Vector2(0,1)}, uJ:{value:new T3.Vector3(0,0,0)}, uW:{value:new T3.Vector4(0,0,0,0)}, uE:{value:0}, uCa:{value:new T3.Vector3(0.74,0.17,0.08)}, uCb:{value:new T3.Vector3(0.95,0.52,0.24)}, uLk:{value:new T3.Vector2(0,0)} }),
    vertexShader:`attribute vec3 acol; attribute float aao; attribute vec2 auv; uniform vec3 uP[NP]; uniform vec3 uU[NP]; uniform vec2 uL; uniform vec3 uJ; uniform vec4 uW; uniform float uTime; varying vec3 vW, vN, vC, vO; varying vec2 vU; varying float vI;
      void main(){ vec3 q=position, n=normal; vO=q; vI=0.0;
        if(aao>0.01){ float a=-uJ.z*aao, c=cos(a), s=sin(a); vec2 h=uJ.xy; vec2 d=q.xy-h; q.xy=h+vec2(c*d.x-s*d.y, s*d.x+c*d.y); n.xy=vec2(c*n.x-s*n.y, s*n.x+c*n.y); }
      #if KIND==1
        float f=clamp((q.x-uL.x)/(uL.y-uL.x),0.0,1.0)*float(NP-1); int i=int(min(f,float(NP)-1.001)); float k=f-float(i); vec3 a=uP[i>0?i-1:0], b=uP[i], c2=uP[i+1], e=uP[i<NP-2?i+2:NP-1]; if(i==0) a=2.0*b-c2; if(i>=NP-2) e=2.0*c2-b;
        vec3 P=0.5*((2.0*b)+(-a+c2)*k+(2.0*a-5.0*b+4.0*c2-e)*k*k+(-a+3.0*b-3.0*c2+e)*k*k*k), Tn=normalize(0.5*((-a+c2)+2.0*(2.0*a-5.0*b+4.0*c2-e)*k+3.0*(-a+3.0*b-3.0*c2+e)*k*k)); vec3 up=normalize(mix(uU[i],uU[i+1],k)); up=normalize(up-Tn*dot(up,Tn)); vec3 sd=cross(Tn,up); q=P+up*q.y+sd*q.z; n=Tn*n.x+up*n.y+sd*n.z;
      #elif KIND==2
        float tl=clamp((6.0-q.x)/25.0,0.0,1.2); float ph=uW.x-(6.0-q.x)*0.115; float am=uW.y*tl*tl; float dz=sin(ph)*am; q.z+=dz; float s2=cos(ph)*0.115*am+sin(ph)*uW.y*2.0*tl/25.0; n=normalize(vec3(n.x+n.z*s2,n.y,n.z)); q.z+=uW.z*max(0.0,q.x-6.0)*max(0.0,q.x-6.0)*0.012;
      #elif KIND==3
        float w=abs(q.z); float ph=uW.x-w*0.17-q.x*0.05; float am=uW.y*pow(w/13.0,1.5); q.y+=sin(ph)*am+uW.z*q.z*0.0; float s2=(-0.17*cos(ph)*am+sin(ph)*uW.y*1.5*pow(w/13.0,0.5)/13.0)*sign(q.z); n=normalize(vec3(n.x,n.y,n.z-n.y*s2)); q.z*=1.0-0.10*abs(sin(ph))*uW.y/4.0*(w/13.0); if(q.x<-5.2) q.z+=sin(uTime*1.3+q.x*0.4)*(-5.2-q.x)*0.10;
      #endif
      #if PAT==1
        vec3 pw=q; float br=sin(uTime*1.25)*0.5+0.5; { vec3 c0=vec3(0.0,8.3,-2.6); q=c0+(q-c0)*(1.0+0.045*br*smoothstep(6.4,9.5,q.y)); }
      #endif
        vec4 w4=modelMatrix*vec4(q,1.0); vW=w4.xyz; vN=normalize(mat3(modelMatrix)*n); vC=acol; vU=auv; vI=aao; gl_Position=projectionMatrix*viewMatrix*w4; }`,
    fragmentShader:RF_LIB+`varying vec3 vW, vN, vC, vO; varying vec2 vU; varying float vI; uniform sampler2D uA; uniform float uE; uniform vec3 uCa, uCb; uniform vec2 uLk;
      void main(){ vec3 p=vW/32.0; float u=p.y+uGR; vec3 n=normalize(vN), V=normalize(cameraPosition-vW); vec3 T; float gl=0.35, dc=distance(cameraPosition,vW)/32.0;
      #if PAT==9
        /* an eye: a dark pupil in a bright iris, wet */ vec3 l=normalize(vC*2.0-1.0); vec3 f=normalize(vec3(uLk.x,uLk.y,0.0)); gl=2.2;
        #ifdef OCT
          vec3 ax=normalize(vec3(sign(l.x+0.0001)*0.0+uLk.x*0.5,uLk.y*0.4,0.92)); float sx=vO.x>0.0?1.0:-1.0; ax=normalize(vec3(sx*0.42+uLk.x*0.45,uLk.y*0.35,0.88)); vec3 rt=normalize(cross(vec3(0.0,1.0,0.0),ax)), up=cross(ax,rt); vec2 e=vec2(dot(l,rt),dot(l,up)); float fr=step(0.0,dot(l,ax)); float ir=smoothstep(0.66,0.60,length(e))*fr, pu=smoothstep(0.04,-0.04,max(abs(e.x)-0.40,abs(e.y+0.06*cos(e.x*6.0))-0.13))*fr; T=mix(uCa*0.5,mix(vec3(0.98,0.78,0.26),vec3(0.80,0.42,0.08),length(e)*1.5),ir); T=mix(T,vec3(0.004),pu);
        #else
          float sz=vO.z>0.0?1.0:-1.0; vec3 ax=normalize(vec3(0.28+uLk.x*0.35,0.10+uLk.y*0.3,sz*0.95)); float d=dot(l,ax); T=mix(vec3(0.02),uCb,smoothstep(0.52,0.58,d)); T=mix(T,T*1.5,smoothstep(0.6,0.8,d)); T=mix(T,vec3(0.003),smoothstep(0.80,0.83,d));
        #endif
      #elif PAT==1
        /* octopus skin: soft mottling that flushes from color to color, raised warts */ vec3 q=vO; float m=vn(q.xy*1.3+q.z)*0.6+vn(q.zy*2.6-q.x)*0.4; float w=vn(q.xy*5.2+2.0)*0.5+vn(q.zy*5.2+7.0)*0.5; float wv=0.5+0.5*sin(uTime*0.55-length(q)*0.5); m*=1.0-smoothstep(1.9,3.0,length(q.xz))*smoothstep(3.4,2.0,q.y); T=mix(uCa,uCb,smoothstep(0.35,0.75,m+0.30*uE*wv*step(0.05,m))); T=mix(T,T*0.42,smoothstep(0.55,0.36,w)*0.60); T=mix(T,vec3(0.94,0.76,0.62),smoothstep(0.1,-0.6,n.y)*0.25); n=bump(p,n,w*0.045+m*0.05,1.0); T*=vC;
      #elif PAT==2
        vec3 q=vO; float m=vn(vec2(q.x*1.3,q.z*1.5+q.y))*smoothstep(0.16,0.32,vU.x); float w=vn(q.xz*5.0)*0.6+vn(q.xy*5.0+3.0)*0.4; float top=smoothstep(-0.55,0.15,q.y/(1.02*(1.0-vU.x)+0.07)); T=mix(vec3(0.93,0.70,0.58),mix(uCa,uCb,smoothstep(0.35,0.75,m+0.3*uE)),top); T=mix(T,T*0.42,smoothstep(0.62,0.42,w)*0.55*top); if(vU.y>0.5) T=pow(vC,vec3(2.2)); else n=bump(p,n,w*0.035,1.0);
      #elif PAT==3
        T=pow(texture2D(uA,vU).rgb,vec3(2.2)); if(vC.r<0.5) T=vec3(0.30,0.05,0.07); gl=0.5;
      #elif PAT==4
        T=pow(vC,vec3(2.2)); gl=0.8;
      #elif PAT==5
        /* a fluted shell */ vec3 t=texture2D(uA,vO.xy*0.42).rgb; T=pow(vC,vec3(2.2))*(0.6+0.7*t.r); n=bump(p,n,t.r*0.05,1.0); gl=0.1;
      #elif PAT==6
        /* the clam's mantle: blue velvet with a gold edge and green eyes of light */ float s=vU.x*34.0, v=vU.y; float d=vn(vec2(vU.x*60.0,v*5.0)); T=mix(vec3(0.01,0.07,0.34),vec3(0.03,0.52,0.66),smoothstep(0.35,0.7,d)); T=mix(T,vec3(0.16,0.90,0.62),smoothstep(0.78,0.9,vn(vec2(vU.x*130.0,v*12.0)))); T=mix(T,vec3(0.95,0.62,0.10),smoothstep(0.86,0.95,v)); gl=0.6;
      #else
        T=pow(vC,vec3(2.2));
      #endif
      float A=0.74+0.26*n.y; float nl=max(0.0,dot(n,sunD())); vec3 L=vec3(0.30,0.56,0.68)*A+vec3(0.46,0.42,0.28)*max(0.0,-n.y)*0.55+vec3(1.28,1.18,0.96)*(nl*0.85+0.10)*(0.55+1.15*caus(p)*max(0.0,n.y*0.7+0.3)); vec3 col=T*L; float ndv=clamp(dot(n,V),0.0,1.0); vec3 H=normalize(sunD()+V); col+=vec3(0.16,0.44,0.52)*pow(1.0-ndv,3.0)*0.60+gl*vec3(0.9,1.0,1.0)*(pow(max(0.0,dot(n,H)),46.0)*0.34);
      #if PAT==9
        col+=vec3(1.0)*smoothstep(0.93,0.96,dot(reflect(-V,n),normalize(vec3(-0.45,0.75,0.55))));
      #endif
      gl_FragColor=vec4(tone(haze(col*1.08,vW,u)),1.0); }` }); }
  /* glass bells */
  function rfJelly(arms){ return new T3.ShaderMaterial({ transparent:true, depthWrite:false, side:T3.DoubleSide, uniforms:Object.assign(rfShare(),{ uS:{value:new T3.Vector4(0,0,0,0)}, uC:{value:new T3.Vector3(0.9,0.4,0.9)}, uC2:{value:new T3.Vector3(0.3,0.7,1.0)} }), vertexShader:`attribute vec2 auv; uniform vec4 uS; uniform float uTime; varying vec2 vU; varying vec3 vN, vW; void main(){ vec3 q=position; vU=auv; float k=uS.x, sq=uS.y; `+(arms?`float h=auv.y; q.xz*=1.0-0.10*k*(1.0-h); q.x+=sin(uTime*1.7-h*5.0+auv.x*9.0+uS.z)*0.16*h*(1.0+h); q.z+=cos(uTime*1.4-h*4.0+auv.x*7.0+uS.z)*0.14*h*(1.0+h); q.y*=1.0+0.06*k-sq*0.3; `:`float e=smoothstep(0.25,1.0,auv.y); q.xz*=1.0-0.15*k*e+sq*0.22*e; q.y=q.y*(1.0+0.16*k-sq*0.55)-e*k*0.06; `)+`vec4 w=modelMatrix*vec4(q,1.0); vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader:RF_LIB+`varying vec2 vU; varying vec3 vN, vW; uniform vec3 uC, uC2; uniform vec4 uS; void main(){ vec3 n=normalize(vN), V=normalize(cameraPosition-vW); if(dot(n,V)<0.0) n=-n; float ndv=dot(n,V); vec3 col; float al; `+(arms?`float h=vU.y; col=mix(uC*1.25+0.12,uC2,h); al=0.62*(1.0-h*0.75);`:`float a=vU.x*6.28318, v=vU.y; float r=pow(1.0-ndv,1.7); float ray=smoothstep(0.90,1.0,cos(a*16.0))*smoothstep(0.35,0.65,v); float gon=smoothstep(0.30,0.18,abs(length(vec2(cos(a*2.0)*0.12,0.0))+v-0.34))*smoothstep(0.15,0.75,abs(cos(a*2.0))); col=mix(uC2*0.75,uC*1.3,smoothstep(0.1,0.9,v)*0.6+gon*0.5)+r*vec3(0.5,0.65,0.7); al=0.26+0.58*r+0.35*gon+0.22*ray+0.45*smoothstep(0.90,1.0,v);`)+` float u=vW.y/32.0+uGR; col*=0.75+0.35*caus(vW/32.0)+uS.w*0.8; gl_FragColor=vec4(tone(haze(col*0.9,vW,u)),clamp(al,0.0,0.96)); }` }); }
