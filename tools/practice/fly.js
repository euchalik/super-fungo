    /* ---------- THE RIVER OF BUTTERFLIES (v1290, Eric: "Doesn't have a magic to it and fungo causes too much scatter"): one river with light in it. Fore and hind wings hinge apart and let the low sun through; the river's color runs along it,
       gold on the flat, rose up the cairn, violet to sea-blue in the dusk, where the wings begin to glow. They wind round each other like a braid, shed bright dust, and now and then a pulse of light travels down it toward the portal.
       He hardly troubles them: they slip behind him and keep their course. ---------- */
    { const CR=(pts, n)=>{ const m=pts.length, out=[]; for(let j=0;j<n;j++){ const u=j/(n-1)*(m-1), i=Math.min(Math.floor(u), m-2), t=u-i, p0=pts[Math.max(i-1,0)], p1=pts[i], p2=pts[i+1], p3=pts[Math.min(i+2,m-1)]; out.push([0,1,2].map(k=>0.5*((2*p1[k])+(-p0[k]+p2[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t+(-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t*t*t))); } return out; };
      const even=(pts, n)=>{ const d=CR(pts, pts.length*24), acc=[0]; for(let i=1;i<d.length;i++) acc.push(acc[i-1]+Math.hypot(d[i][0]-d[i-1][0], d[i][1]-d[i-1][1], d[i][2]-d[i-1][2])); const len=acc[acc.length-1], out=[]; let j=0; for(let i=0;i<n;i++){ const s=len*i/(n-1); while(j<d.length-2 && acc[j+1]<s) j++; const t=(s-acc[j])/Math.max(1e-6, acc[j+1]-acc[j]); out.push([0,1,2].map(k=>d[j][k]+(d[j+1][k]-d[j][k])*t)); } return {pts:out, len}; };
      /* x ahead, y up, z to the side; aK: 0 body, 1 fore wing, 2 hind wing */
      const geo=(far)=>{ const Pp=[],U=[],K=[],I=[]; const nx=far?1:5, ny=far?1:2; for(const hw of [1,0]) for(const sg of [-1,1]){ const b=Pp.length/3, v0=hw?0.42:0, v1=hw?1:0.58; for(let i=0;i<=nx;i++) for(let j=0;j<=ny;j++){ const u=i/nx, v=j/ny, V=v0+(v1-v0)*v; Pp.push((0.47-V)*0.98, 0.035*Math.sin(u*2.6)*(1-Math.abs(v-0.5))+(hw?-0.012:0.0), sg*(0.012+u*0.98)); U.push(u,v); K.push(hw?2:1); } for(let i=0;i<nx;i++) for(let j=0;j<ny;j++){ const a=b+i*(ny+1)+j; I.push(a,a+ny+1,a+ny+2,a,a+ny+2,a+1); } }
        if(!far){ const S=[[0.30,0.0],[0.275,0.030],[0.235,0.040],[0.20,0.028],[0.13,0.050],[0.04,0.046],[-0.02,0.028],[-0.14,0.034],[-0.28,0.022],[-0.38,0.0]], M=7, b=Pp.length/3; for(const [x,r] of S) for(let k=0;k<M;k++){ const a=k/M*6.283; Pp.push(x,Math.sin(a)*r,Math.cos(a)*r); U.push(0.5+x,k/M); K.push(0); } for(let i=0;i<S.length-1;i++) for(let k=0;k<M;k++){ const a=b+i*M+k, c=b+i*M+(k+1)%M; I.push(a,c,c+M,a,c+M,a+M); }
          for(const sg of [-1,1]){ const A=[[0.27,0.02,0.015],[0.40,0.09,0.07],[0.53,0.12,0.15],[0.60,0.12,0.20]], w=[0.006,0.004,0.0035,0.011], b2=Pp.length/3; A.forEach((q,i)=>{ Pp.push(q[0],q[1],sg*(q[2]-w[i]),q[0],q[1],sg*(q[2]+w[i])); U.push(0,0,0,0); K.push(0,0); }); for(let i=0;i<3;i++){ const a=b2+i*2; I.push(a,a+1,a+3,a,a+3,a+2); } } }
        const g=new T3.BufferGeometry(); g.setAttribute("position",new T3.Float32BufferAttribute(Pp,3)); g.setAttribute("uv",new T3.Float32BufferAttribute(U,2)); g.setAttribute("aK",new T3.Float32BufferAttribute(K,1)); g.setIndex(I); return g; };
      const quad=()=>{ const g=new T3.BufferGeometry(); g.setAttribute("position",new T3.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3)); g.setAttribute("uv",new T3.Float32BufferAttribute([0,0,1,0,1,1,0,1],2)); g.setAttribute("aK",new T3.Float32BufferAttribute([0,0,0,0],1)); g.setIndex([0,1,2,0,2,3]); return g; };
      const NP=64, FG=geo(0), FF=geo(1), FQ=quad();
      const PAL=`vec3 pal(float t){ t=clamp(t,0.0,1.0); vec3 a=vec3(1.0,0.74,0.17), b=vec3(1.0,0.50,0.14), c=vec3(1.0,0.33,0.58), d=vec3(0.55,0.27,0.98), e=vec3(0.13,0.44,1.0), f=vec3(0.12,0.88,0.86); float x=t*5.0; return x<1.0?mix(a,b,x):x<2.0?mix(b,c,x-1.0):x<3.0?mix(c,d,x-2.0):x<4.0?mix(d,e,x-3.0):mix(e,f,x-4.0); }`;
      const VS=`uniform vec3 uP[${NP}]; uniform float uTime, uSpd, uSize, uBurst, uTone0, uTone1, uDusk, uLen; uniform vec2 uWid; uniform vec3 uOrg, uFun; attribute vec4 aI; attribute vec3 aJ; attribute float aK; varying vec2 vU; varying vec3 vW, vN; varying float vK, vR, vT, vG, vF;
        vec3 cr(float u){ float f=clamp(u,0.0,1.0)*${(NP-1).toFixed(1)}; float i=min(floor(f), ${(NP-2).toFixed(1)}); float t=f-i; vec3 p0=uP[int(max(i-1.0,0.0))], p1=uP[int(i)], p2=uP[int(i+1.0)], p3=uP[int(min(i+2.0,${(NP-1).toFixed(1)}))]; return 0.5*((2.0*p1)+(-p0+p2)*t+(2.0*p0-5.0*p1+4.0*p2-p3)*t*t+(-p0+3.0*p1-3.0*p2+p3)*t*t*t); }
        void main(){ float ph=aI.w, u=0.5, grow=1.0, rate=5.0+3.0*aJ.z, big=mix(0.50,1.45,aJ.y*aJ.y), glide, quiet=0.0; vec3 C, Tn; rate/=0.75+0.35*big; vG=0.0;
        #ifdef PERCH
          C=aI.xyz*32.0; float a0=ph*6.283, dd=length((C-uFun)/vec3(1.0,1.3,1.8))/32.0, k=1.0-smoothstep(0.55,1.5,dd); C.y+=k*(9.0+7.0*fract(ph*7.3)+2.0*sin(uTime*1.7+ph*20.0)); big=0.85+0.35*aJ.y; quiet=1.0-k; Tn=normalize(vec3(cos(a0),0.60,0.25*sin(a0))); vT=fract(ph*5.3);
        #else
          if(uBurst>0.0){ float a=uBurst-1.0; vec3 dir=normalize(vec3(aI.y, 0.9+abs(aI.z), aJ.z-0.8)); C=uOrg+dir*(a*(46.0+34.0*aJ.x))+vec3(sin(uTime*2.0+ph*20.0)*8.0, a*a*16.0, -20.0); Tn=normalize(dir+vec3(0.0,0.4,0.0)); grow=smoothstep(0.0,0.30,a)*(1.0-smoothstep(1.2,1.9,a)); vT=mix(uTone0,uTone1,0.3); }
          else { u=fract(aI.x+uTime*uSpd*(0.90+0.16*aJ.x)); C=cr(u); Tn=normalize(cr(u+0.006)-cr(u-0.006)); grow=smoothstep(0.0,0.03,u)*(1.0-smoothstep(0.97,1.0,u)); vT=mix(uTone0,uTone1,u); }
          /* the braid: each winds slowly round the river's own line, three strands of them */
          vec3 B0=normalize(cross(Tn, vec3(0.0,1.0,0.0))+vec3(0.0,0.0,0.0001)), N0=cross(B0,Tn); float str=floor(ph*3.0)*2.094, rad=0.30+0.70*sqrt(abs(aI.z)), an=str+aI.y*1.0+u*uLen*0.16-uTime*0.20; 
          #ifdef MOTE
          rad*=1.55; an=ph*6.283+uTime*(aJ.x-0.9); C.y-=14.0*aJ.y+6.0*sin(uTime*0.7+ph*30.0); big=1.0;
          #endif
          C+=B0*(cos(an)*rad*uWid.x+5.0*sin(uTime*1.1+ph*25.0))+N0*((sin(an)*rad+0.5)*uWid.y+4.0*sin(uTime*1.7+ph*41.0));
          /* where the river crosses his way it passes behind him, with the least bow */
          { vec3 q=C-uFun; float l=length(q.xy), n1=exp(-l*l/7200.0); C.z-=n1*smoothstep(-44.0,10.0,C.z-uFun.z)*(1.0-smoothstep(70.0,110.0,C.z-uFun.z))*60.0; C.y+=n1*9.0*smoothstep(90.0,0.0,abs(q.z)); }
          { float w=fract(u*uLen/90.0-uTime*0.085); vG=smoothstep(0.10,0.0,abs(w-0.5)); }
          Tn=normalize(Tn+vec3(0.20*sin(uTime*0.9+ph*21.0),0.20*sin(uTime*1.1+ph*33.0),0.20*cos(uTime*0.8+ph*17.0)));
        #endif
          vT=vT+(fract(ph*13.7)-0.5)*0.30; vR=ph; vU=uv; vK=aK; vF=grow; float s0=uSize*big*grow*0.60;
        #ifdef HALO
          vec4 e=viewMatrix*vec4(C,1.0); e.xy+=position.xy*s0*2.6; vW=C; vN=vec3(0.0,0.0,1.0); gl_Position=projectionMatrix*e;
        #elif defined(MOTE)
          float tw=pow(0.5+0.5*sin(uTime*(1.5+3.0*aJ.z)+ph*60.0),4.0); vF*=tw; vec4 e=viewMatrix*vec4(C,1.0); e.xy+=position.xy*uSize*(0.35+0.9*aJ.z*aJ.z)*(0.6+0.4*tw); vW=C; vN=vec3(0.0,0.0,1.0); gl_Position=projectionMatrix*e;
        #else
          Tn=normalize(Tn*vec3(1.0,1.0,0.50)+vec3(0.0,0.40,0.0)); vec3 B=normalize(cross(Tn, vec3(0.0,1.0,0.0))+vec3(0.0,0.0,0.0001)), N=cross(B,Tn); { vec3 f=N*0.55+vec3(0.0,0.22,0.95); N=normalize(f-Tn*dot(f,Tn)); B=cross(Tn,N); } float roll=0.40*sin(uTime*0.9+ph*12.0); vec3 B1=B*cos(roll)+N*sin(roll); N=N*cos(roll)-B*sin(roll); B=B1;
          /* a few beats, then a glide on open wings; the hind wing follows the fore, and the tips trail the root */
          glide=smoothstep(-0.25,0.45,sin(uTime*(0.55+0.4*aJ.z)+ph*50.0)); glide*=1.0-quiet; float side=position.z, lev=abs(side), hind=step(1.5,aK), p0=uTime*rate+ph*30.0-hind*0.45, rq=uTime*(0.9+0.5*aJ.z)+ph*30.0;
          float beat=sin(p0-lev*0.85), th=mix(0.20, 0.34+0.78*beat, glide)-hind*0.07; th=mix(th, 0.62+0.42*sin(rq-lev*0.2), quiet); float wg=step(0.5,aK);
          float s2=mix(side, sign(side)*lev*cos(th), wg), u2=mix(position.y, lev*sin(th)+position.y*cos(th), wg)-0.05*beat*glide, fx=position.x-wg*hind*0.03*beat*glide; vec3 w=C+(Tn*fx+N*u2+B*s2)*s0; vW=w; vN=mix(normalize(N*position.y+B*position.z+vec3(0.0001)), normalize(N*cos(th)-B*sign(side)*sin(th)), wg); gl_Position=projectionMatrix*viewMatrix*vec4(w,1.0);
        #endif
        }`;
      const FS=`precision highp float; varying vec2 vU; varying vec3 vW, vN; varying float vK, vR, vT, vG, vF; uniform sampler2D uWing; uniform float uFk, uFa, uDusk, uTime, uHa; uniform vec3 uSunC, uSkyC, uLowC; ${FOGC} ${PAL}
        void main(){ float lum=0.35+0.65*uDusk;
        #ifdef HALO
          float d=length(vU-0.5)*2.0, a=pow(max(0.0,1.0-d),2.2); vec3 c=mix(pal(vT),vec3(1.0,0.92,0.80),0.25); gl_FragColor=vec4(c*a*vF*uHa*(0.07+0.13*uDusk+0.16*vG*(0.4+0.6*uDusk)),1.0);
        #elif defined(MOTE)
          float d=length(vU-0.5)*2.0, a=exp(-d*d*16.0)+0.28*pow(max(0.0,1.0-d),2.0); vec3 c=mix(pal(vT),vec3(1.0,0.95,0.82),0.60); gl_FragColor=vec4(c*a*vF*(0.75+0.55*uDusk+0.9*vG),1.0);
        #else
          vec3 c; float al=1.0; vec3 n=normalize(vN), V=normalize(cameraPosition-vW), S=normalize(vec3(0.80,0.30,-0.42)); if(dot(n,V)<0.0) n=-n; float fr=dot(n,V);
          if(vK>0.5){ float kd=floor(fract(vR*37.7)*3.0), hd=step(1.5,vK); vec4 t=texture2D(uWing,vec2((hd+clamp(vU.x,0.004,0.996))*0.5,(kd+clamp(vU.y,0.008,0.992))/3.0)); al=smoothstep(0.25,0.75,t.a); if(al<0.03) discard;
            float rr=vU.x; vec3 p1=pal(vT+0.07*(1.0-fr)+0.10*rr), p2=pal(vT-0.14-0.10*hd); vec3 base=mix(mix(p2,vec3(1.0,0.90,0.74),0.24),p1,smoothstep(0.02,0.55,rr+0.25*(1.0-t.r))); base*=0.42+0.86*t.r;
            vec3 dk=pal(vT+0.05)*0.10+vec3(0.030,0.014,0.030); vec3 alb=mix(base,dk,t.g); alb=mix(alb,vec3(1.0,0.93,0.84),t.b*0.85);
            float lit=0.35+0.65*max(0.0,dot(n,normalize(vec3(0.45,0.55,0.70)))), thr=pow(max(0.0,dot(-V,S)*0.5+0.5),2.0)*(0.45+0.55*abs(dot(n,S)))*(1.0-0.85*t.g); 
            c=alb*(uSunC*lit*0.78+uSkyC*0.34+uLowC*0.20)+base*base*uSunC*thr*0.70; vec3 H=normalize(V+normalize(vec3(0.45,0.55,0.70))); c+=mix(p1,vec3(1.0),0.55)*pow(max(dot(n,H),0.0),22.0)*0.34*(0.35+t.r)*(1.0-0.6*t.g); c+=base*(0.10+0.62*uDusk*(0.55+0.45*t.r)+0.70*vG*lum)*(1.0-0.8*t.g); }
          else { float l=0.4+0.6*max(0.0,dot(n,normalize(vec3(0.45,0.6,0.6)))); c=(pal(vT)*0.20+vec3(0.16,0.11,0.09))*(uSunC*l+uSkyC*0.5); c+=pal(vT)*pow(1.0-fr,2.0)*0.35; }
          c=c/(1.0+max(0.0,max(c.r,max(c.g,c.b))-0.85)*0.75); gl_FragColor=vec4(pfog(c, vW, uFk, 320.0, uFa),al);
        #endif
        }`;
      const DU=T.duskU={value:T.dusk||0};
      const mk=(course, count, o)=>{ const E=course ? even(course, NP) : {pts:Array.from({length:NP},()=>[0,0,0]), len:1}, rf=rng(o.seed||7); const aI=new Float32Array(count*4), aJ=new Float32Array(count*3);
        for(let i=0;i<count;i++){ const g1=(rf()+rf()+rf())/1.5-1, g2=(rf()+rf())-1; aI[i*4]=rf(); aI[i*4+1]=g1; aI[i*4+2]=g2; aI[i*4+3]=rf(); aJ[i*3]=rf(); aJ[i*3+1]=rf(); aJ[i*3+2]=rf(); if(o.perch){ const q=o.perch[i]; aI[i*4]=q[0]; aI[i*4+1]=q[2]+0.09; aI[i*4+2]=-q[1]; } }
        const inst=(arr, n)=>{ const a=new T3.BufferAttribute(arr, n); a.isInstancedBufferAttribute=true; a.meshPerAttribute=1; return a; };
        const un=Object.assign({ uP:{value:E.pts.map(p=>new T3.Vector3(p[0]*TL, p[2]*TL, -p[1]*TL))}, uTime:FOGU.time, uLen:{value:E.len*(o.ls||1)}, uSpd:{value:(o.speed||2.6)/E.len}, uSize:{value:(o.size||0.85)*TL}, uWid:{value:new T3.Vector2((o.w||1.4)*TL, (o.h||0.6)*TL)}, uBurst:{value:0}, uOrg:{value:new T3.Vector3()}, uTone0:{value:o.t0||0}, uTone1:{value:o.t1===undefined?1:o.t1}, uDusk:DU, uHa:{value:o.ha===undefined?1:o.ha}, uFun:PRU.uFun, uWing:{value:PX.wing}, uSunC:FOGU.sunC, uSkyC:FOGU.skyC, uLowC:FOGU.skyL, uFk:{value:(o.fogk||0.004)/TL}, uFa:{value:o.fa===undefined?0.5:o.fa} }, FOGS);
        const one=(fg,def,n,add)=>{ const G=new T3.BufferGeometry(); G.isInstancedBufferGeometry=true; G.setIndex(fg.index); for(const k of ["position","uv","aK"]) G.setAttribute(k, fg.attributes[k]); G.setAttribute("aI", inst(aI,4)); G.setAttribute("aJ", inst(aJ,3)); G.instanceCount=n; G.maxInstancedCount=n;
          const D={}; if(o.perch) D.PERCH=1; if(def) D[def]=1; const M=new T3.ShaderMaterial({ side:T3.DoubleSide, transparent:true, depthWrite:!add && !o.far, blending:add?T3.AdditiveBlending:T3.NormalBlending, defines:D, vertexShader:VS, fragmentShader:FS, uniforms:un }); const m=new T3.Mesh(G, M); m.frustumCulled=false; m.userData.noGround=true; m.renderOrder=add?5:4; T.grp.add(m); return m; };
        const halo=o.halo!==false ? one(FQ,"HALO",count,1) : null, m=one(o.far?FF:FG,null,count,0); m.halo=halo; return m; };
      const motes=(course,count,o)=>{ const m=mk(course,count,Object.assign({},o,{halo:false,far:1})); m.geometry.setIndex(FQ.index); for(const k of ["position","uv","aK"]) m.geometry.setAttribute(k,FQ.attributes[k]); m.material.defines={MOTE:1}; m.material.blending=T3.AdditiveBlending; m.material.needsUpdate=true; m.renderOrder=5; return m; };
      const RV=PRAC_RIVER, G1=RV.G.slice(0,8), G2=RV.G.slice(6);
      T.fly.push(mk(G1, 420, {seed:11, w:3.6, h:1.6, size:1.35, speed:2.3, fa:0.45, far:1, t0:0.02, t1:0.10, ha:0.5})); T.fly.push(mk(G2, 400, {seed:12, w:1.45, h:1.15, size:1.02, speed:2.1, fa:0.25, t0:0.0, t1:0.46})); T.fly.push(mk(RV.S, 380, {seed:13, w:1.45, h:1.15, size:1.04, speed:2.1, fa:0.25, t0:0.46, t1:0.98}));
      T.fly.push(mk(RV.FAR.slice(0,11), 1500, {seed:15, w:11, h:7, size:6.4, speed:20, fa:0.25, fogk:0.0007, far:1, t0:0.55, t1:1.0, ls:0.3, ha:0.10}));
      T.fly.push(motes(G2, 520, {seed:21, w:1.6, h:1.4, size:0.16, speed:1.5, t0:0.06, t1:0.46})); T.fly.push(motes(RV.S, 620, {seed:22, w:1.7, h:1.5, size:0.17, speed:1.5, t0:0.46, t1:0.98}));
      const PE=(window.PR_PERCH||[]).filter((q,i)=>i%3===0); if(PE.length) T.fly.push(mk(null, PE.length, {seed:16, size:0.72, fa:0.2, perch:PE}));
      T.burst=mk(null, 9, {seed:14, size:0.95, fa:0.2, halo:false, t0:0.1, t1:0.3}); T.burst.visible=false; T.burst.material.uniforms.uBurst.value=0; }
    PRU.uFun.value.set((player.x+player.w/2), -(player.y+player.h/2), 0);
