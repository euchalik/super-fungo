# (v1227) dirt on whoever he plays as: run by patch.py on the page text `s`
R("    uniform float uTP, uTT;\n    float tpH(vec2 p)","    uniform float uTP, uTT; uniform vec4 uDirt; uniform vec2 uDirtZ;\n    float tpH(vec2 p)")
R("      if(uHurt>0.001) col=mix(col, vec3(1.0,0.32,0.22), uHurt*0.75)",r"""      if(uDirt.x>0.001 && uShine<0.5){ /* (v1227, Eric: "Make fungos get dirty when they sink into the dirt and falling in bath cleans it off") potting soil
           caked on him up to where he sank, broken at its edge, crumbs stuck above it; uDirt: amount, line, rinsed down to; uDirtZ: his feet, 1/height */
        vec3 dq=vP*uDirtZ.y; float dh=(vP.z-uDirtZ.x)*uDirtZ.y, d1=mN3(dq*7.0), d2=mN3(dq*21.0+7.0), d3=mN3(dq*62.0);
        float de=uDirt.y+(d1-0.5)*0.40+(d2-0.5)*0.14, lo=1.0-smoothstep(de-0.05,de+0.04,dh), cake=smoothstep(0.50,0.64,d1*0.55+d2*0.45+lo*smoothstep(0.50,0.05,dh)*0.30);
        float crumb=smoothstep(0.73,0.78,d3)*(1.0-smoothstep(de+0.05,de+0.55,dh)), keep=1.0-smoothstep(uDirt.z-0.07,uDirt.z+0.05,dh+(d2-0.5)*0.25);
        float dk=uDirt.x*keep*max(lo*mix(0.27,1.0,cake), crumb*0.95)*(1.0-hEye)*(1.0-0.55*max(hFace,uDirt.w));
        float dl=0.50+0.62*max(dot(normalize(n+(vec3(d3,d2,mN3(dq*62.0+19.0))-0.5)*0.9),normalize(uLD)),0.0);
        vec3 soil=mix(vec3(0.135,0.085,0.053), vec3(0.33,0.215,0.135), d2*0.45+d3*0.55)*dl;
        col=mix(col, col*vec3(0.66,0.53,0.42)+soil*0.22, min(1.0,dk*2.2)); col=mix(col, soil, smoothstep(0.42,0.80,dk)); }
      if(uHurt>0.001) col=mix(col, vec3(1.0,0.32,0.22), uHurt*0.75)""")
R("uPour:{value:[0,0,0,0]}","uPour:{value:[0,0,0,0]}, uDirt:{value:[0,0,9,0]}, uDirtZ:{value:[0,1]}")
R("P_[0]=F.wet; P_[1]=t;","P_[0]=Math.max(F.wet, DIRT.film); P_[1]=t;")
R("BATH.skips=0; BATH.rollT=9;","BATH.skips=0; BATH.rollT=9; DIRT.k=DIRT.y=DIRT.film=0; if(window.ZFGR && ZFGR.uDirt) ZFGR.uDirt.value[0]=0; for(const f of DIRT.face||[]) f[0]=0;")
# crumbs off him use the pot's own grains, landing at the floor they are given
i=s.index("function bathPotTick("); j=s.index("window.bathPotTick=bathPotTick;",i); q=s[i:j]
a=re.search(r"const inside=Math\.hypot\(g\.x-BPOT\.x, g\.z-0\.75\)<2\.15; const floor=inside \? -28\.97 : -31\.95;",q); assert a
q=q.replace(a.group(0),"const inside=Math.hypot(g.x-BPOT.x, g.z-0.75)<2.15; const floor=g.fl!=null ? g.fl : inside ? -28.97 : -31.95;"); s=s[:i]+q+s[j:]
i=s.index("function bathPotSpray("); j=s.index("function bathPotTick(",i); q=s[i:j]; assert "g.t=0;" in q; q=q.replace("g.t=0;","g.t=0; g.fl=null;",1); s=s[:i]+q+s[j:]
R("window.bathPotTick=bathPotTick;\n",r"""window.bathPotTick=bathPotTick;
/* (v1227) DIRTY: k how dirty, y how high it goes (0 soles .. 1 top of his head), cut how far down it has been rinsed, film the water still running off him */
const DIRT={ k:0, y:0, cut:9, film:0, fresh:0, zf:null, g:true, st:0 }; window.DIRT=DIRT;
function bathDirtCloud(x, y, z, big){ const Q=BPOT; if(!Q.root) return;
  for(let i=0;i<Math.round(5+9*big);i++){ let c=DIRT.cl && DIRT.cl.find(o=>o.t>=o.life); if(!c){ if(!DIRT.cl) DIRT.cl=[]; if(DIRT.cl.length>=22) return; c={s:new T3.Sprite(new T3.SpriteMaterial({map:Q.tex, transparent:true, depthWrite:false, color:0x4a3220}))}; c.s.renderOrder=6; c.root=Q.root; Q.root.add(c.s); DIRT.cl.push(c); }
    const a=Math.random()*6.283; c.x=x+Math.cos(a)*(0.2+Math.random()*0.7); c.y=y-0.2-Math.random()*0.9; c.z=z+Math.sin(a)*0.5; c.vx=Math.cos(a)*(0.3+Math.random()*0.5); c.vy=-0.12-Math.random()*0.30; c.t=0; c.life=2.0+Math.random()*1.6; c.k=(0.6+Math.random()*0.7)*(0.6+0.5*big); } }
function bathDirt(dt){ const D=DIRT, Z=window.__ZF, pl=(typeof player!=="undefined") ? player : null; if(!pl || !window.ZFGR || !ZFGR.uDirt) return;
  /* his eyes, lids and glasses stay clean, and his face only gets smudges, so he still reads as himself */
  if(Z && Z.state==="ready" && D.zf!==Z){ D.zf=Z; D.face=[]; for(const p of Z.parts){ const n=p.name||(p.mesh && p.mesh.name)||"", u=p.mesh && p.mesh.material && p.mesh.material.uniforms; if(!u || !u.uDirt) continue;
      if(/eye_|_lid|pupil|sun_|goggles/.test(n)) u.uDirt={value:[0,0,9,0]}; else if(/_face/.test(n)){ u.uDirt={value:[0,0,9,1]}; D.face.push(u.uDirt.value); } } }
  const cx=(pl.x+pl.w/2)/TL, fy=-(pl.y+pl.h)/TL;
  if(BPOT.on && BPOT.dip>0.12){ D.y=Math.max(D.y, Math.min(1.25, BPOT.dip/1.72*1.2)); D.k=Math.min(1, D.k+dt*5); D.cut=9; D.fresh=6; }
  /* in the water: it comes off him in a brown cloud, and he comes up clean and dripping */
  if(BATH.dunk){ if(D.k>0.02){ bathDirtCloud(BATH.dunk.x/TL, -bathWaterY(BATH.dunk.x)/TL, pl.plane===1 ? 21.6 : 0, Math.min(1.2, D.y)); D.k=0; D.y=0; D.fresh=0; } D.film=1; } else D.film=Math.max(0, D.film-dt/1.5);
  /* under the faucet it is rinsed off from the top down */
  if(D.k>0.02 && (window.__pourWet||0)>0.4){ D.cut=Math.min(D.cut, 1.25)-dt*0.9; D.st-=dt; if(D.st<=0){ D.st=0.18; bathDirtCloud(cx, -bathWaterY(pl.x+pl.w/2)/TL, 21.0, 0); } if(D.cut<-0.1){ D.k=0; D.y=0; D.fresh=0; } }
  /* crumbs drop off him for a while: a burst when he lands, a few as he runs */
  const Q=BPOT, crumb=(n,up)=>{ for(let i=0;i<n;i++){ const g=Q.grains.find(o=>o.t>=o.life); if(!g) return; g.x=cx+(Math.random()-0.5)*0.7; g.y=fy+0.15+Math.random()*0.9*Math.min(1,D.y); g.z=(pl.plane===1 ? 21.4 : -0.2)+(Math.random()-0.5)*0.4; g.vx=(Math.random()-0.5)*1.6; g.vz=(Math.random()-0.5)*0.8; g.vy=up*(0.5+Math.random()); g.t=0; g.life=0.6+Math.random()*0.5; g.fl=fy+0.04; g.sz=(0.06+Math.random()*0.09)*TL; const c=0.8+Math.random()*0.5; g.s.material.color.setRGB(0.27*c,0.17*c,0.10*c); } };
  if(D.k>0.5 && !BPOT.on){ D.fresh=Math.max(0, D.fresh-dt); if(pl.grounded && !D.g) crumb(Math.round(5+7*Math.min(1,D.y)), 1.6); else if(pl.grounded && D.fresh>0 && Math.abs(pl.vx)>60){ D.st-=dt; if(D.st<=0){ D.st=0.16; crumb(1, 0.6); } } }
  D.g=!!pl.grounded;
  for(const c of D.cl||[]){ if(c.root!==Q.root){ c.t=c.life; Q.root.add(c.s); c.root=Q.root; } if(c.t>=c.life){ c.s.visible=false; continue; } c.t+=dt; const u=c.t/c.life; c.x+=c.vx*dt; c.vx*=Math.pow(0.35,dt); c.y+=c.vy*dt; const z=(0.7+u*2.0)*c.k*TL; c.s.position.set(c.x*TL, c.y*TL, -c.z*TL); c.s.scale.set(z, z*0.75, 1); c.s.material.opacity=0.62*Math.min(1,u*6)*(1-u); c.s.visible=true; }
  const V=ZFGR.uDirt.value; V[0]=D.k; V[1]=D.y; V[2]=D.cut; for(const f of D.face||[]){ f[0]=D.k; f[1]=D.y; f[2]=D.cut; } }
window.bathDirt=bathDirt;
""")
R("try{ bathPotTick(window.__bathScene, Math.min(0.05,dt)); }","try{ bathPotTick(window.__bathScene, Math.min(0.05,dt)); bathDirt(Math.min(0.05,dt)); }")
R("v1226 · models","v1227 · models")
R("    try{\n      try{ if(TH.lv && window.__lvCamFit)",r"""    /* (v1227, Eric: "Objects on front path should not be visible like this. This is really annoying when on back path on bathtub") the bath's
       back path is 21.6 tiles behind the front one, so there the camera stands almost in the front path and a toy, an orb or a soap bubble
       fills the picture. Whatever is that near the lens, and well in front of him, isn't drawn at all: no fading, no window cut in it */
    if(TH.bath && typeof BATH!=="undefined" && BATH.on){ const hz=zNow(), hg=window.__ZF && window.__ZF.grp, cz=camera.position.z; if(hz<-1.5*TL) for(const o of scene.children){ if(!o.visible || o===fGroup || o===hg || o.isLight || (o.userData && (o.userData.b2 || o.userData.zfV))) continue;
        const q=o.position; if(q.x===0 && q.y===0 && q.z===0) continue; if(q.z>hz+6*TL && cz-q.z<14.3*TL){ if(o.geometry){ if(!o.geometry.boundingBox) o.geometry.computeBoundingBox(); const bb=o.geometry.boundingBox; if(bb && (bb.max.x-bb.min.x)*o.scale.x>20*TL) continue; }   /* the water itself stays */
          o.visible=false; dbHid.push(o); } } }
    try{
      try{ if(TH.lv && window.__lvCamFit)""")

# ---- (v1227) the refresh button beside the build number
R("""    d.textContent="v1227 · models "+got+"/"+NMS.length; }catch""","""    let sp=d.firstChild; if(!sp){ sp=document.createElement("span"); d.appendChild(sp);
      /* (v1227, Eric: "add a small refresh button next to version. A tiny refresh icon ... so it force reloads") for the game opened on its own
         page or from a Home Screen or desktop link: it fetches every file of the game past the saved copies, then reloads. In play it asks for a second tap */
      let top=false; try{ top=window.top===window; }catch(e){}
      if(top){ d.style.display="flex"; d.style.alignItems="center"; d.style.right="0"; d.style.bottom="env(safe-area-inset-bottom,0px)"; d.style.zIndex="60"; const b=document.createElement("button"); b.id="buildReload"; b.type="button"; b.setAttribute("aria-label","Reload the latest version");
        b.style.cssText="pointer-events:auto;-webkit-tap-highlight-color:transparent;touch-action:manipulation;background:none;border:0;margin:0;padding:7px 8px 6px 6px;color:inherit;font:inherit;line-height:0;cursor:pointer;";
        b.innerHTML='<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20.5 12a8.5 8.5 0 1 1-2.6-6.1"/><path d="M20.8 2.6v5h-5"/></svg>';
        let arm=0, busy=false; const eat=(e)=>{ e.stopPropagation(); }; for(const k of ["pointerdown","pointerup","touchstart","touchend","mousedown","mouseup"]) b.addEventListener(k, eat, {passive:true});
        b.addEventListener("click",(e)=>{ e.stopPropagation(); e.preventDefault(); if(busy) return;
          if(typeof state!=="undefined" && state==="play" && Date.now()-arm>2500){ arm=Date.now(); d.dataset.msg="1"; sp.textContent="tap again to reload"; setTimeout(()=>{ if(!busy){ delete d.dataset.msg; tag(); } },2500); return; }
          busy=true; d.dataset.msg="1"; sp.textContent="getting the latest"; try{ b.firstChild.animate([{transform:"rotate(0deg)"},{transform:"rotate(360deg)"}],{duration:900,iterations:Infinity}); }catch(_){}
          const own=[...document.scripts].map(q=>q.src).filter(u=>u && u.indexOf(location.origin)===0), page=location.href.split("#")[0], go=()=>location.reload();
          const jobs=[fetch(page,{cache:"reload"}).then(r=>r.arrayBuffer()), ...own.map(u=>fetch(u,{cache:"no-cache"}).then(r=>r.arrayBuffer()).catch(()=>{}))];
          if(window.caches) jobs.push(caches.keys().then(ks=>Promise.all(ks.map(k=>caches.delete(k)))).catch(()=>{}));
          Promise.all(jobs).then(go, ()=>{ busy=false; sp.textContent="no connection"; try{ b.firstChild.getAnimations().forEach(a=>a.cancel()); }catch(_){} setTimeout(()=>{ delete d.dataset.msg; tag(); },2500); }); });
        d.appendChild(b); } }
    if(!d.dataset.msg) sp.textContent="v1227 · models "+got+"/"+NMS.length; }catch""")
# ================================================ (v1228, Eric: "The faucet should also clean him off") the rinse you can see, and real white water
s=s.replace("v1227 · models","v1228 · models")
R("D.cut=Math.min(D.cut, 1.25)-dt*0.9; D.st-=dt; if(D.st<=0){ D.st=0.18; bathDirtCloud(cx, -bathWaterY(pl.x+pl.w/2)/TL, 21.0, 0); }","D.cut=Math.min(D.cut, Math.min(1.25,D.y+0.25))-dt*0.55; D.mud=Math.min(1,(D.mud||0)+dt*4); D.mt=0.5; D.st-=dt; if(D.st<=0){ D.st=0.15; bathDirtCloud(cx+(Math.random()-0.5)*2.2, 1.15-bathWaterY(pl.x+pl.w/2)/TL, 19.2, 0); }")
R("  /* crumbs drop off him for a while:","""  /* the dirty water: down the stream from him and out through the foam, then clear again */
  D.mt=Math.max(0,(D.mt||0)-dt); if(D.mt<=0) D.mud=Math.max(0,(D.mud||0)-dt/1.4);
  if(window.__bMud){ const m=window.__bMud.value; if(D.mt>0){ m[0]=pl.x+pl.w/2; m[1]=-(pl.y+pl.h*0.55); } m[2]=D.mud||0; }
  /* crumbs drop off him for a while:""")
R("uCut:{value:new T3.Vector4(0,0,0,0)}, uHole:BHOLE, uLate:LATEU.uLate, uHZ:LATEU.uHZ, uEnv","uCut:{value:new T3.Vector4(0,0,0,0)}, uMud:(window.__bMud=window.__bMud||{value:[0,0,0]}), uHole:BHOLE, uLate:LATEU.uLate, uHZ:LATEU.uHZ, uEnv")
R("uniform float uT, uHead, uTail; uniform vec4 uHole, uCut;","uniform float uT, uHead, uTail; uniform vec3 uMud; uniform vec4 uHole, uCut;")
R("            float ends=smoothstep(uHead, uHead-0.03, t)","""            if(uMud.z>0.001){ float dn=(uMud.y-vW.y)/32.0, wd=0.55+max(dn,0.0)*0.16, mx=abs(vW.x-uMud.x)/32.0/wd;
              float mu=uMud.z*smoothstep(-0.25,0.35,dn)*(1.0-smoothstep(0.35,1.15,mx+0.35*(vn(vec2(a*16.0,y*0.8))-0.5)))*(0.35+0.65*smoothstep(0.30,0.62,vn(vec2(a*34.0,y*0.45))));
              col=mix(col, vec3(0.36,0.24,0.145)*(0.85+0.5*st), mu*0.92); al=max(al, mu*0.80); }
            float ends=smoothstep(uHead, uHead-0.03, t)""")
# the crown: thin torn water with bright lips, not white paper
i=s.index("            float jag=vn(vec2(a*26.0, uT*6.0))*0.55"); j=s.index("            gl_FragColor=vec4(col, al*(uLate>0.5 ? 0.55 : 1.0)); }` });",i)
s=s[:i]+"""            float jag=vn(vec2(a*26.0, uT*6.0))*0.55+vn(vec2(a*61.0, uT*11.0))*0.45, top=0.30+0.70*jag;
            float ho=vn(vec2(a*40.0, v*6.0-uT*5.0)), hc=0.22+v*0.30;
            float e1=(top-v)/0.16, e2=v>0.22 ? (ho-hc)/0.16 : 1.0, e=min(e1,e2); if(e<=0.0) discard;
            float str=vn(vec2(a*120.0, v*3.0-uT*4.0)), lip=1.0-smoothstep(0.0,0.75,e);
            vec3 col=mix(vec3(0.62,0.83,0.90), vec3(1.0), clamp(lip*0.85+smoothstep(0.5,0.85,str)*0.7+v*0.25,0.0,1.0));
            float al=smoothstep(0.0,0.22,e)*(0.20+0.55*lip+0.38*smoothstep(0.45,0.85,str))*(1.0-0.35*v)*uK;
"""+s[j:]
# the churn: billowing white water that boils outward and melts into the bath at its edge (the cell pattern read as cracked rock)
R("        vertexShader:`uniform float uT, uK; varying vec2 vUv; varying vec3 vW, vN;\n          float h1(vec3 p)","        vertexShader:`uniform float uT, uK; varying vec2 vUv; varying vec3 vW, vN, vO;\n          float h1(vec3 p)")
R("void main(){ vUv=uv; vec3 n=normalize(position);\n            float b=","void main(){ vUv=uv; vec3 n=normalize(position); vO=n;\n            float b=")
R("uK:{value:0}, uHole:BHOLE, uLate:LATEU.uLate, uHZ:LATEU.uHZ },\n        vertexShader:`uniform float uT, uK; varying vec2 vUv; varying vec3 vW, vN, vO;","uK:{value:0}, uMud:window.__bMud, uHole:BHOLE, uLate:LATEU.uLate, uHZ:LATEU.uHZ },\n        vertexShader:`uniform float uT, uK; varying vec2 vUv; varying vec3 vW, vN, vO;")
i=s.index("          void main(){ holeCut(vW); vec2 q=vW.xz/32.0*3.0+vec2(uT*0.6,-uT*0.4);"); j=s.index("      const churn=new T3.Mesh(chG, churnM);",i)
s=s[:i]+"""          varying vec3 vO; uniform vec3 uMud;
          float fb(vec2 p){ return vn(p)*0.50+vn(p*2.3+7.1)*0.30+vn(p*5.1+3.7)*0.20; }
          float boil(vec2 p){ float a=fract(uT*0.75), b=fract(uT*0.75+0.5), k=floor(uT*0.75), m=floor(uT*0.75+0.5);
            return mix(fb(p*(1.35-0.60*a)+k*3.7), fb(p*(1.35-0.60*b)+m*5.3+20.0), abs(a*2.0-1.0)); }
          void main(){ holeCut(vW); vec2 p=vec2(vO.x*5.2, vO.z*4.2-vO.y*4.6);
            float h=boil(p), hx=boil(p+vec2(0.16,0.0)), hy=boil(p+vec2(0.0,-0.16));
            vec3 n=normalize(normalize(vN)+vec3(h-hx, 0.0, 0.0)*4.2+vec3(0.0, h-hy, 0.0)*4.2), V=normalize(cameraPosition-vW);
            float df=0.5+0.5*dot(n, normalize(vec3(-0.40,0.85,0.45))), puff=smoothstep(0.32,0.60,h);
            float bub=smoothstep(0.70,0.92, vn(p*15.0+uT*vec2(1.3,-2.1)));
            vec3 col=mix(vec3(0.55,0.78,0.85), vec3(1.0), puff*0.75+0.25*df)*(0.72+0.36*df)+bub*0.16;
            float md=uMud.z*(1.0-smoothstep(0.5,2.6,abs(vW.x-uMud.x)/32.0))*smoothstep(0.28,0.62,vn(p*1.5+vec2(0.0,uT*1.6)));
            col=mix(col, vec3(0.42,0.29,0.18)*(0.70+0.55*df), md*0.80);
            float ed=smoothstep(0.02,0.46, vO.y+(h-0.5)*1.1)*smoothstep(0.02,0.42, abs(dot(normalize(vN),V))+(h-0.5)*0.9);
            gl_FragColor=vec4(min(col,vec3(1.0)), ed*(0.72+0.26*puff)*uK*(uLate>0.5 ? 0.55 : 1.0)); }` });
"""+s[j:]
