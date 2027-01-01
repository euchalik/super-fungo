    /* ======== (v1288, Eric: "Let's improve the quality of the tutorial level") THE COUNTRY, remade (tools/practice): bedded red sandstone carved whole, from the stones on the flat to tall spires standing out of a sea of cloud,
       so nothing he stands on floats; a bleached juniper over the drop; flowers in the joints, with butterflies on them; clouds made as volumes and lit by the low sun. ======== */
    const prTx=(n,rep,lin)=>{ const cv=document.createElement("canvas"); cv.width=cv.height=4; const t=new T3.CanvasTexture(cv); t.wrapS=t.wrapT=rep?T3.RepeatWrapping:T3.ClampToEdgeWrapping; t.flipY=false; t.anisotropy=8; const im=new Image(); im.onload=()=>{ t.dispose(); t.image=im; t.needsUpdate=true; }; im.src=(window.PR_TEX||{})[n]||""; return t; };
    const PX={ band:prTx("band",0), stone:prTx("stone",1), clouds:prTx("clouds",0), wing:prTx("wing",0), glyph:prTx("glyph",0) }; PX.band.generateMipmaps=false; PX.band.minFilter=T3.LinearFilter;
    const PRU=Object.assign({ uSunC:FOGU.sunC, uSkyC:FOGU.skyC, uLowC:FOGU.skyL, uTime:FOGU.time, uBand:{value:PX.band}, uStone:{value:PX.stone}, uGlyph:{value:PX.glyph}, uFun:{value:new T3.Vector3(0,-9e5,0)} }, FOGS);
    const PR_VS=`varying vec3 vW, vN, vC; varying vec2 vU; uniform float uTime, uSway; uniform vec3 uFun; attribute vec3 acol;
      void main(){ vec3 p=position; vU=uv; vC=acol; vec4 w=modelMatrix*vec4(p,1.0);
        #ifdef SWAY
        { float k=uSway*32.0, h=
        #ifdef GRASS
          uv.y*uv.y*uv.y;
        #else
          0.5+0.5*uv.x*uv.x;
        #endif
          float g=sin(uTime*1.3+w.x*0.021+w.z*0.013)+0.5*sin(uTime*2.9+w.x*0.07+w.y*0.05); w.x+=g*h*k; w.y-=abs(g)*h*k*0.25; vec2 q=(w.xy-uFun.xy)/vec2(40.0,60.0); float n=exp(-dot(q,q)-abs(w.z-uFun.z)/70.0); w.x+=sign(q.x)*n*h*k*4.0; }
        #endif
        vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*w; }`;
    const PR_FS=`precision highp float; varying vec3 vW, vN, vC; varying vec2 vU; uniform vec3 uSunC, uSkyC, uLowC; uniform sampler2D uBand, uStone, uGlyph; uniform float uFk, uF0, uGl, uGi, uTime; ${FOGC}
      vec3 tri(vec3 p, vec3 n, float s){ vec3 b=pow(abs(n),vec3(4.0)); b/=b.x+b.y+b.z; return texture2D(uStone,p.zy*s).rgb*b.x+texture2D(uStone,p.xz*s).rgb*b.y+texture2D(uStone,p.xy*s).rgb*b.z; }
      float h1(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h1(i),h1(i+vec2(1.0,0.0)),f.x), mix(h1(i+vec2(0.0,1.0)),h1(i+vec2(1.0,1.0)),f.x), f.y); }
      void main(){ vec3 n=normalize(vN), V=normalize(cameraPosition-vW), p=vW/32.0, a; float sun=vC.r*vC.r, sky=vC.g, spec=0.0, th=0.0, dist=length(cameraPosition-vW)/32.0; vec3 L=normalize(vec3(0.58,0.42,0.66));
      #ifdef ROCK
        float nr_=1.0-smoothstep(40.0,150.0,dist); 
        #ifdef FAR
        vec3 t=vec3(0.5), t2=t, f=t;
        #else
        vec3 an=abs(n); vec2 q2=an.y>an.x&&an.y>an.z?p.xz:an.x>an.z?p.zy:p.xy, sw=an.y>an.x&&an.y>an.z?p.zy:an.x>an.z?p.xy:(an.x>an.y?p.zy:p.xz); float m1=max(an.x,max(an.y,an.z)), m2=an.x+an.y+an.z-m1-min(an.x,min(an.y,an.z)), bw=smoothstep(0.72,1.0,m2/m1)*0.5; vec3 t=mix(texture2D(uStone,q2*0.155).rgb,texture2D(uStone,sw*0.155).rgb,bw), t2=mix(texture2D(uStone,(q2+vec2(0.022,0.026))*0.155).rgb,texture2D(uStone,(sw+vec2(0.022,0.026))*0.155).rgb,bw), f=texture2D(uStone,q2*0.61).rgb;
        #endif
        float em=(t.r*1.1+t.g*0.30)-(t2.r*1.1+t2.g*0.30);
        
      #ifdef GLYPH
        float bu=(p.y*0.8+75.0+t.g*0.3)/105.0+uGi*0.13;
      #else
        float bu=vU.x+(t.g-0.5)*0.0012;
      #endif
        a=pow(texture2D(uBand,vec2(bu,0.5)).rgb,vec3(1.55))*1.02; float top=smoothstep(0.62,0.93,n.y); a=mix(a, vec3(0.80,0.54,0.37), top*0.70);
        a*=1.0+((t.r-0.5)*0.55*(1.0-top)+(t.g-0.5)*0.35+(f.g-0.5)*0.30)*nr_; float vst=vn(vec2(p.x*1.7+p.z*1.7,p.y*0.16)); a*=mix(1.0,0.66,smoothstep(0.58,0.86,vst)*(1.0-top)*0.45); sun*=clamp(1.0+em*1.5*nr_,0.45,1.5); sky=sky*0.74+0.26; sun=sun*0.80+0.13*sky; a=mix(a*vec3(0.80,0.66,0.68),a,smoothstep(0.1,0.6,sky));
      #ifdef GLYPH
        float fc=smoothstep(0.55,0.85,n.z), gm=texture2D(uGlyph,vec2((uGi+clamp(vU.x*1.10-0.05,0.01,0.99))/3.0, 1.0-vU.y)).r*fc; a=mix(a,vec3(0.34,0.14,0.085)*(0.8+0.5*t.g),0.80*fc); a=mix(a,vec3(0.97,0.76,0.56),gm*0.92); th=gm*uGl;
      #endif
      #elif defined(LAND)
        sky=sky*0.72+0.28; sun=sun*0.86+0.14; float nr_=1.0-smoothstep(26.0,90.0,dist), cl=smoothstep(0.25,0.8,vC.b); vec2 q=p.xz; float wv=vn(q*0.16)*5.0+vn(q*0.5)*1.3, r0=(q.x*0.86+q.y*0.55)*5.2+wv, r1=r0+0.35; float s0=pow(0.5+0.5*sin(r0),1.4), s1=pow(0.5+0.5*sin(r1),1.4), pt=smoothstep(0.30,0.62,vn(q*0.11+3.0));
        vec3 g=texture2D(uStone,q*0.9).rgb; a=mix(vec3(0.86,0.50,0.28),vec3(0.93,0.62,0.38),vn(q*0.07)); a*=1.0+(g.g-0.5)*0.30*nr_; sun*=1.0+(s0-s1)*1.5*nr_*pt*(1.0-cl); a*=mix(1.0,0.86+0.2*s0,nr_*pt); a=mix(a, pow(texture2D(uBand,vec2((p.y+75.0)/105.0,0.5)).rgb,vec3(1.7)), cl); float sp=step(0.9965,h1(floor(q*26.0))); spec=sp*nr_*0.25*sun;
      #elif defined(WOOD)
        vec3 t=tri(p.yxz,n.yxz,0.35); float g=t.b; a=mix(uA0,uA1,clamp(0.2+0.9*sky+(g-0.5)*0.9+0.5*(vn(p.xy*2.3)-0.5),0.0,1.0)); a*=0.82+0.4*g;
        #ifdef RINGS
        { vec2 q=vU-0.5; float rr=length(q)/0.38, an=atan(q.y,q.x), k=rr*(1.0+0.03*sin(an*3.0+1.0)); float ring=0.5+0.5*sin(k*58.0+1.5*vn(vec2(an*2.0,k*4.0))); vec3 cut=mix(vec3(0.72,0.44,0.23),vec3(0.50,0.27,0.13),pow(ring,2.5)*0.75); cut=mix(cut,vec3(0.30,0.16,0.09),smoothstep(1.02,1.10,rr)); cut*=1.0-0.45*smoothstep(0.985,1.0,cos(an*5.0+k*0.6))*smoothstep(0.1,0.9,k); a=mix(a,cut,smoothstep(0.5,0.9,vC.b)); }
        #endif
      #elif defined(LEAF)
        float mid=abs(vU.y*2.0-1.0), ve=smoothstep(0.10,0.0,mid)*0.9+smoothstep(0.90,1.0,abs(sin((vU.x*5.0-mid*1.5)*3.1416)))*0.45*(1.0-mid); a=mix(uA0,uA1,clamp(0.35+0.5*vn(p.xy*1.3)+0.3*mid,0.0,1.0)); a=mix(a,uA1*1.25+0.03,ve*0.5); th=-1.0; spec=pow(max(dot(n*sign(dot(n,V)),normalize(L+V)),0.0),26.0)*0.22*sun;
      #elif defined(GRASS)
        a=mix(uA0,uA1,smoothstep(0.0,0.9,vU.y)+0.25*(vn(p.xz*4.0)-0.5)); th=-1.0;
      #elif defined(PETAL)
        float k=vU.x<0.5?0.0:1.0, u=fract(min(vU.x,0.9999)*2.0), ve=smoothstep(0.75,1.0,abs(sin(vU.y*3.1416*7.0)))*0.10; vec3 o=mix(vec3(0.62,0.10,0.03),vec3(1.0,0.40,0.13),smoothstep(0.0,0.45,u)), w=mix(vec3(0.98,0.84,0.30),vec3(1.0,0.90,0.88),smoothstep(0.02,0.35,u)); a=mix(o,w,k)*(1.0-ve); th=-1.0;
      #elif defined(GLORY)
        float st=smoothstep(0.93,1.0,abs(cos(vU.y*3.1416*5.0))); a=mix(vec3(0.97,0.93,0.72),vec3(0.20,0.20,0.86),smoothstep(0.34,0.72,vU.x)); a=mix(a,vec3(0.50,0.34,0.92),st*0.75*smoothstep(0.4,0.8,vU.x)); th=-1.0;
      #elif defined(HULL)
        float pl=abs(fract(vU.y*11.0)-0.5); a=mix(vec3(0.60,0.055,0.035),vec3(0.93,0.86,0.74),smoothstep(0.006,0.0,abs(abs(vU.y*2.0-1.0)-0.865)-0.045)); float wr=vn(vec2(vU.x*26.0,vU.y*60.0)); a=mix(a,vec3(0.50,0.30,0.16),smoothstep(0.74,0.92,wr+0.10*(1.0-sky))*0.75); a*=0.80+0.20*smoothstep(0.47,0.42,pl); spec=pow(max(dot(n,normalize(L+V)),0.0),40.0)*0.30*sun;
      #elif defined(DECK)
        float pl=abs(fract(vU.y*7.0)-0.5); a=mix(vec3(0.50,0.27,0.12),vec3(0.74,0.47,0.24),vn(vec2(vU.x*5.0+floor(vU.y*7.0)*7.0,vU.y*60.0))); a*=0.45+0.55*smoothstep(0.5,0.44,pl);
      #elif defined(SAIL)
        float sm_=smoothstep(0.46,0.49,abs(fract(vU.y*4.0)-0.5)), wv=sin(vU.x*190.0)*sin(vU.y*190.0); a=vec3(1.45,1.30,1.05)*(1.0+0.05*wv*(1.0-smoothstep(12.0,26.0,dist)))*(1.0-0.20*sm_)*(0.92+0.1*vn(vU*9.0)); th=-1.0;
      #else
        a=mix(uA0,uA1,0.5+0.5*sin(vU.y*90.0+vU.x*12.566)); spec=pow(max(dot(n,normalize(L+V)),0.0),30.0)*0.12*sun;
      #endif
        vec3 c; if(th<-0.5){ float bk=max(0.0,dot(-V,normalize(vec3(0.80,0.25,-0.30)))); c=a*(uSunC*sun*0.85+uSkyC*sky*0.34+uLowC*(0.16+0.12*sky)); c+=a*a*uSunC*(0.25+bk)*0.30*sky; }
        else { c=a*(uSunC*sun*1.16+uSkyC*sky*(0.36+0.20*n.y)+uLowC*(0.16+0.30*sky*(0.6-0.4*n.y))); float rim=pow(1.0-max(dot(n,V),0.0),3.0)*smoothstep(-0.1,0.7,n.x)*sky; c+=vec3(1.0,0.62,0.40)*rim*0.38; }
        c+=uSunC*spec; if(th>0.0) c+=vec3(1.0,0.62,0.22)*th*(0.85+0.15*sin(uTime*3.0));
        gl_FragColor=vec4(pfog(c, vW, uFk, uF0, 0.90),1.0); }`;
    const prM=(d,o)=>{ o=o||{}; const D={}; for(const k of d.split(" ")) D[k]=1; return new T3.ShaderMaterial({ defines:D, side:o.two?T3.DoubleSide:T3.FrontSide, uniforms:Object.assign({ uFk:{value:(o.fk||0.0034)/TL}, uF0:{value:(o.f0||16)*TL}, uGl:{value:0}, uGi:{value:o.gi||0}, uSway:{value:o.sw||0}, uA0:{value:new T3.Vector3(...(o.a||[0.3,0.2,0.1]))}, uA1:{value:new T3.Vector3(...(o.b||[0.6,0.45,0.3]))} }, PRU), vertexShader:PR_VS, fragmentShader:PR_FS.replace("uniform float uFk","uniform vec3 uA0, uA1; uniform float uFk") }); };
    const PRK={ rock:prM("ROCK"), land:prM("LAND",{fk:0.0040,f0:30}), far:prM("ROCK FAR",{fk:0.0036,f0:30}), juniper:prM("WOOD",{a:[0.20,0.12,0.09],b:[0.72,0.63,0.55]}), vine:prM("WOOD",{a:[0.14,0.10,0.05],b:[0.42,0.36,0.19]}), raft:prM("WOOD",{a:[0.24,0.13,0.07],b:[0.66,0.42,0.24]}), log:prM("WOOD RINGS",{a:[0.16,0.09,0.06],b:[0.46,0.30,0.19]}),
      leaves:prM("LEAF SWAY",{two:1,sw:0.02,a:[0.10,0.26,0.07],b:[0.40,0.60,0.20]}), herb:prM("LEAF",{two:1,a:[0.17,0.25,0.14],b:[0.40,0.48,0.28]}), grass:prM("GRASS SWAY",{two:1,sw:0.055,a:[0.24,0.19,0.08],b:[0.94,0.72,0.34]}), petal:prM("PETAL",{two:1}), glory:prM("GLORY",{two:1}), stalk:prM("TUBE",{a:[0.22,0.30,0.12],b:[0.25,0.33,0.13]}), rope:prM("TUBE",{a:[0.50,0.36,0.20],b:[0.80,0.64,0.42]}), stay:prM("TUBE",{a:[0.4,0.3,0.2],b:[0.7,0.6,0.45]}), rail:prM("TUBE",{a:[0.46,0.24,0.10],b:[0.54,0.29,0.13]}), hull:prM("HULL",{two:1}), deck:prM("DECK"), sail:prM("SAIL",{two:1}) };
    const PSET={}; { const G0=xmModel("pr_set",{default:PRK.rock}); T.grp.userData.ok=!!G0; if(G0) for(const m of G0.children.slice()){ const k=m.userData.mat; (PSET[k]=PSET[k]||[]).push(m.geometry); } }
    const prAdd=(k,mat,to)=>{ for(const g of PSET[k]||[]){ const o=new T3.Mesh(g,mat); o.userData.noGround=true; (to||T.grp).add(o); } };
    const world=new T3.Group(); world.scale.setScalar(TL); T.grp.add(world); T.PRU=PRU;
    for(const k of ["r1","r2","r3","r4","r5","r6","boulders"]) prAdd(k,PRK.rock,world); prAdd("ground",PRK.land,world); for(const k of ["juniper","vine","leaves","herb","grass","petal","glory","stalk"]) prAdd(k,PRK[k],world);
    for(const [k,x,d,u,s,ry] of [["b1",-70,250,-6,1.9,0.3],["b3",20,470,8,2.9,0.1],["b2",-22,170,-14,1.15,0.9],["b4",58,300,2,1.9,0.5],["b2",-130,330,6,2.1,2.],["b4",128,118,-20,1.15,0.2],["b2",171,92,-24,1.0,1.4],["b1",212,250,-6,1.7,1.2],["b3",118,420,2,2.4,2.7],["b4",262,180,-10,1.6,2.2],["b2",236,120,-21,1.15,0.4],["b1",330,420,8,2.6,0.2]]){ const o=new T3.Group(); prAdd(k,PRK.far,o); o.position.set(x,u,-d); o.scale.setScalar(s); o.rotation.y=ry; world.add(o); }
    /* ---------- THE GATES: standing stones, each pecked with the move it asks for; it warms as he comes near, and sinks into the path when the move is done ---------- */
    P.gates.forEach(([c,r0,r1],i)=>{ const h=r1-r0+1, g=new T3.Group(), b=new T3.Group(), m=prM("ROCK GLYPH",{gi:i}); b.scale.setScalar(TL); prAdd("gate"+i,m,b); g.add(b); g.position.set((c+0.5)*TL, -(r1+1)*TL, 0); T.grp.add(g); T.gates.push({g, c, u0:-(r1+1), h, gl:m.uniforms.uGl}); });
