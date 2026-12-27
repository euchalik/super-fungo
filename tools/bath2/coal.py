# (v1229) the coal and fire dudes: run by patch.py on the page text `s`
s=s.replace("v1228 · models","v1230 · models")
R("""      if(e.emb && (stomp || player.rolling>0 || player.launched)){ if(stomp){""","""      /* (v1229, Eric: "When fire one touches fungo, fungo should bounce back. Only rolling puts out the flame.") a lit one: from any side, or landed on,
         it throws him back in a spray of sparks and burns on; no heart lost. Only a roll knocks it out */
      if(e.emb && e.lit && !(player.rolling>0)){ if(!(player.burnC>0)) emBurn(e, stomp); continue; }
      if(e.emb && (stomp || player.rolling>0 || player.launched)){ if(stomp){""")
R("function emHit(e, dir, stomp){","""function emBurn(e, stomp){ const p=player, side=(p.x+p.w/2<e.x+e.w/2) ? -1 : 1, d=(stomp && Math.abs(p.vx)>40) ? -Math.sign(p.vx) : side;
  p.burnC=0.38; p.burnT=0.26; p.burnV=d*300; p.vx=p.burnV; p.vy=stomp ? -470 : -330; p.grounded=false; p.coyote=0; p.cuttable=false; p.launched=false; p.y-=3; squashKick(stomp ? -9 : 7);
  e.flare=1; e.spk=(e.spk||0)+1; e.spkD=d; e.sd=-d; if(e.fz==="sleep"){ e.fz="wake"; e.fzT=0; e.vx=0; } else if(e.fz!=="wake") emRest(e,"hop");
  bdS(e,"emLight",0,0.05); try{ sfx("bounce",0,0.1); }catch(_){} }
function emHit(e, dir, stomp){""")
R("function emHit(e, dir, stomp){ if(e.lit){","""function emHit(e, dir, stomp){
  if(!e.lit && !((e.bdT||0)-(e.dsT===undefined ? -9 : e.dsT)<0.3)){ e.dsT=e.bdT||0; e.dust=(e.dust||0)+1; e.dustB=stomp ? 1 : 0.5; }   /* (v1229, Eric: "When jumping on the coal guys, charcoal particles should poof up") */
  if(e.lit){""")
R("function emTick(e, dt){ e.out=(e.out||0)+dt;","""function emPush(dt){ const p=player; if(p.burnC>0) p.burnC-=dt; if(p.burnT>0){ p.burnT-=dt; if(p.rolling>0 || p.onVine) p.burnT=0; else p.vx=p.burnV*(0.55+0.45*Math.max(0,p.burnT/0.26)); } }
function emTick(e, dt){ e.out=(e.out||0)+dt;""")
R("  /* --- enemies --- */\n  player.invuln-=dt;","  /* --- enemies --- */\n  player.invuln-=dt; emPush(dt);")
R("  function emDress(a, o, g, t, fk){",r"""  /* (v1229) CHARCOAL: broken chunks (drawn once: a jagged lump, its broken faces catching the light) and black dust; and sparks off a lit one */
  function emChunk(k){ TEX.emCh=TEX.emCh||[]; if(TEX.emCh[k]) return TEX.emCh[k]; const c=document.createElement("canvas"); c.width=c.height=64; const x=c.getContext("2d"), n=7+k, P=[]; let sd=k*7.3+2; const r=()=>{ sd=(sd*16807+11)%2147483647; return (sd%1000)/1000; };
    for(let i=0;i<n;i++){ const an=i/n*6.283+(r()-0.5)*0.5, q=20+r()*10; P.push([32+Math.cos(an)*q*(k%2?1:0.8), 32+Math.sin(an)*q*(k%2?0.75:1)]); }
    const cx=28+r()*8, cy=26+r()*8; for(let i=0;i<n;i++){ const A=P[i], B=P[(i+1)%n], up=1-((A[1]+B[1])/2)/64, v=Math.round(14+up*up*66+r()*14); x.fillStyle="rgb("+v+","+Math.round(v*0.90)+","+Math.round(v*0.83)+")"; x.beginPath(); x.moveTo(cx,cy); x.lineTo(A[0],A[1]); x.lineTo(B[0],B[1]); x.closePath(); x.fill(); x.strokeStyle=x.fillStyle; x.lineWidth=1; x.stroke(); }
    x.strokeStyle="rgba(150,140,132,.42)"; x.lineWidth=1.3; x.beginPath(); x.moveTo(P[Math.floor(n*0.6)][0],P[Math.floor(n*0.6)][1]); x.lineTo(cx,cy); x.lineTo(P[Math.floor(n*0.85)][0],P[Math.floor(n*0.85)][1]); x.stroke();
    return (TEX.emCh[k]=cvTex(c)); }
  function emBurst(a, kind, n, P, S){ if(!a.fx) a.fx=[]; for(let i=0;i<n;i++){ let q=a.fx.find(o=>o.kind===kind && o.t>=o.life);
      if(!q){ if(a.fx.length>90) return; const sp=kind==="spark", m=new T3.SpriteMaterial({ map:kind==="chunk" ? emChunk(i%4) : sp ? emberTex() : puffTex(), transparent:true, depthWrite:false, opacity:0, color:0xffffff, blending:sp ? T3.AdditiveBlending : T3.NormalBlending }); q={ kind, s:new T3.Sprite(m) }; q.s.renderOrder=kind==="dust" ? 11 : 12; q.s.userData.noGround=true; a.addF(q.s); a.fx.push(q); }
      const an=Math.random()*6.283, R=Math.random(); q.t=-(kind==="dust" ? i*0.012 : 0); q.fy=P[1]; q.x=P[0]+Math.cos(an)*0.22*TL; q.z=P[2]+0.35*TL+Math.sin(an)*0.2*TL; q.r=Math.random()*6.283; q.vr=(Math.random()-0.5)*16;
      if(kind==="chunk"){ q.y=P[1]+(0.15+0.3*Math.random())*TL; q.vx=Math.cos(an)*(1.0+2.6*R)*TL*(0.6+0.4*S); q.vz=Math.sin(an)*0.9*TL; q.vy=(3.6+4.8*Math.random())*TL*(0.55+0.45*S); q.w=(0.15+0.27*Math.pow(Math.random(),1.5))*TL; q.life=0.9+Math.random()*0.7; q.b=0; }
      else if(kind==="dust"){ q.y=P[1]+(0.12+0.35*Math.random())*TL; q.vx=Math.cos(an)*(0.8+1.5*R)*TL; q.vz=Math.sin(an)*0.4*TL; q.vy=(1.1+3.2*Math.random())*TL*(0.5+0.5*S); q.w=(0.60+0.65*Math.random())*TL*(0.7+0.3*S); q.life=0.9+Math.random()*0.7; q.c=0.10+0.12*Math.random(); }
      else { const d=S; q.y=P[1]+(0.25+0.4*Math.random())*TL; q.vx=(d*(1.2+3.4*R)+(Math.random()-0.5)*1.6)*TL; q.vz=(Math.random()-0.5)*TL; q.vy=(1.8+4.2*Math.random())*TL; q.w=(0.12+0.16*Math.random())*TL; q.life=0.45+Math.random()*0.5; } } }
  function emFx(a, dt){ if(!a.fx) return; for(const q of a.fx){ if(q.t>=q.life){ if(q.s.visible) q.s.visible=false; continue; } q.t+=dt; if(q.t<0){ q.s.visible=false; continue; } const u=Math.min(1,q.t/q.life), M=q.s.material;
      q.x+=q.vx*dt; q.y+=q.vy*dt; q.z+=q.vz*dt; let w=q.w;
      if(q.kind==="chunk"){ q.vy-=17*TL*dt; const f=q.fy+q.w*0.35; if(q.y<f && q.vy<0){ q.y=f; q.b++; q.vy=q.b<3 ? -q.vy*0.38 : 0; q.vx*=0.55; q.vz*=0.5; q.vr*=0.4; } q.r+=q.vr*dt; M.rotation=q.r; M.opacity=Math.min(1,(1-u)*4); }
      else if(q.kind==="dust"){ const k=Math.pow(0.08,dt); q.vx*=k; q.vz*=k; q.vy=q.vy*Math.pow(0.18,dt)+0.10*TL*dt; w=q.w*(0.45+1.25*Math.sqrt(u)); M.rotation=q.r+u*0.7; M.color.setRGB(q.c*1.12,q.c*0.93,q.c*0.80); M.opacity=0.95*Math.min(1,u*14)*(1-u)*(1-u*0.3); }
      else { q.vy-=9*TL*dt; M.opacity=(1-u)*(0.75+0.25*Math.sin(q.t*50+q.r)); w=q.w*(1-0.5*u); }
      q.s.position.set(q.x,q.y,q.z); q.s.scale.set(w,w,1); q.s.visible=true; } }
  function emDress(a, o, g, t, fk){""")
R("    if((o.puff||0)!==a.pf){ a.pf=o.puff||0;","""    if(a.dk===undefined){ a.dk=o.dust||0; a.sk=o.spk||0; }
    if((o.dust||0)!==a.dk){ a.dk=o.dust; const b=o.dustB||1, P0=[P.x,P.y-(o.hy||0),P.z]; emBurst(a,"chunk",Math.round(24*b),P0,b); emBurst(a,"dust",Math.round(16*b),P0,b); }
    if((o.spk||0)!==a.sk){ a.sk=o.spk; emBurst(a,"spark",22,[P.x,P.y,P.z],o.spkD||1); }
    emFx(a, dt);
    if((o.puff||0)!==a.pf){ a.pf=o.puff||0;""")

# ---- (v1229, Eric: "The refresh button makes more sense by the build number") on the start screen, beside "Testing build"
R("""if(bn && v && /^v\\d/.test(v)){ bn.textContent="Testing build "+v; return true; } return false; };""","""if(bn && v && /^v\\d/.test(v)){ bn.textContent="Testing build "+v; refreshBtn(bn); return true; } return false; };
  /* it fetches the page and the game's scripts past the saved copies, then reloads. Only where the game is its own page (its site, a Home
     Screen or desktop link): inside Claude a reload would bring back the same version */
  function refreshBtn(bn){ let top=false; try{ top=window.top===window; }catch(e){} if(!top) return;
    const say=bn.firstChild, was=say.textContent, b=document.createElement("button"); b.id="buildReload"; b.type="button"; b.setAttribute("aria-label","Get the latest version");
    b.style.cssText="-webkit-tap-highlight-color:transparent;touch-action:manipulation;background:none;border:0;margin:-14px 0 -14px -4px;padding:13px 14px 13px 12px;color:inherit;line-height:0;cursor:pointer;vertical-align:middle;";
    b.innerHTML='<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M20.5 12a8.5 8.5 0 1 1-2.6-6.1"/><path d="M20.8 2.6v5h-5"/></svg>';
    let busy=false; for(const k of ["pointerdown","pointerup","touchstart","touchend","mousedown","mouseup"]) b.addEventListener(k, e=>e.stopPropagation(), {passive:true});
    b.addEventListener("click", e=>{ e.stopPropagation(); e.preventDefault(); if(busy) return; busy=true; say.textContent="Getting the latest"; let an=null; try{ an=b.firstChild.animate([{transform:"rotate(0deg)"},{transform:"rotate(360deg)"}],{duration:900,iterations:Infinity}); }catch(_){}
      const own=[...document.scripts].map(q=>q.src).filter(u=>u && u.indexOf(location.origin)===0), page=location.href.split("#")[0], plain=location.origin+location.pathname;
      const jobs=[fetch(page,{cache:"reload"}).then(r=>{ if(!r.ok) throw 0; return r.arrayBuffer(); }), (plain!==page ? fetch(plain,{cache:"reload"}).then(r=>r.arrayBuffer()).catch(()=>{}) : 0), ...own.map(u=>fetch(u,{cache:"no-cache"}).then(r=>r.arrayBuffer()).catch(()=>{}))];
      if(window.caches) jobs.push(caches.keys().then(ks=>Promise.all(ks.map(k=>caches.delete(k)))).catch(()=>{}));
      Promise.all(jobs).then(()=>location.reload(), ()=>{ busy=false; if(an) an.cancel(); say.textContent="No connection"; setTimeout(()=>{ say.textContent=was; },2500); }); });
    bn.appendChild(b); }""")
# ================================================ (v1231, Eric: "On the default red that's on the tutorial and gamer level. The light sparkle on top with the red looks bad. Can it just be a slight darker red instead?")
s=s.replace("v1230 · models","v1231 · models")
R("ZFGR.uHMag.value=(window.__hMag==null ? 1 : window.__hMag);","ZFGR.uHMag.value=window.__hornPlain ? -1 : (window.__hMag==null ? 1 : window.__hMag);")
R("    G.uGOn.value=st.on?1:0; G.uGN.value=S.length;","    window.__hornPlain = CHK()===\"_scout\" && !st.on; G.uHMag.value=window.__hornPlain ? -1 : (window.__hMag==null ? 1 : window.__hMag);   /* (v1231) his plain red has no horn light, only a deeper red toward the tips */\n    G.uGOn.value=st.on?1:0; G.uGN.value=S.length;")
R("      if(uHoodE>0.5 && uHMag>0.0){ float lt=dot(texture2D(uMap,vUv).rgb,vec3(0.299,0.587,0.114));","      if(uHoodE>0.5 && uHMag<0.0){ float hz=clamp((vP.z-0.34)/0.66,0.0,1.0), hd=(0.62*hz*hz*(3.0-2.0*hz)+0.38*vHorn.x*vHorn.y*vHorn.y)*(1.0-hFace); col*=mix(vec3(1.0), vec3(0.70,0.58,0.62), hd); }   /* one long fade, shoulders to tips */   /* (v1231) */\n      if(uHoodE>0.5 && uHMag>0.0){ float lt=dot(texture2D(uMap,vUv).rgb,vec3(0.299,0.587,0.114));")
R("gl_FragColor=vec4(col*min(1.0,uHMag), 1.0); }` });","gl_FragColor=vec4(col*clamp(uHMag,0.0,1.0), 1.0); }` });")
s=s.replace("v1231 · models","v1232 · models")
i=s.index("window.__hMag==null ? 1 : window",s.index("function zfHornFX(")); s=s[:i]+"window.__hornPlain ? 0 : "+s[i:]   # (v1232) no loose sparkles off the plain red horns either
