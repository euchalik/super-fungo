  /* (v1258) the ant and the turtle: own picture, own face, moves that fade into one another */
  const DUOM={};
  function duoMake(kn){ const M0=window.__models["bd_"+kn].rig, r=bdMake(kn, null, T3, 0); if(!r) return null; const Q=DUOM[kn]||(DUOM[kn]={}); if(!Q.m){ const cv=document.createElement("canvas"); cv.width=1024; cv.height=1088; const x=cv.getContext("2d"); x.fillStyle=kn==="ant" ? "#5a3226" : "#4d8a3c"; x.fillRect(0,0,1024,1088); const t=cvTex(cv); const im=new Image(); im.onload=()=>{ x.drawImage(im,0,0); try{ t.anisotropy=Math.min(8, renderer.capabilities.getMaxAnisotropy()); }catch(e){} t.needsUpdate=true; }; im.src=M0.tex;
      Q.m=lit({clay:1, vcol:true, uvtex:true, tex:t, sheen:kn==="ant" ? 0.05 : -0.1, bump:0.08, gloss:kn==="ant" ? 0.5 : 0.2, tint:kn==="ant" ? [1.95,1.8,1.75] : [1.5,1.42,1.35]});
      const s=atob(M0.mesh.uv), b=new Uint8Array(s.length); for(let i=0;i<s.length;i++) b[i]=s.charCodeAt(i); const q=new Uint16Array(b.buffer), u=Q.uv=new Float32Array(q.length); for(let i=0;i<q.length;i++) u[i]=q[i]/65535; for(let i=1;i<u.length;i+=2) u[i]=DUO_FLIP ? 1-u[i] : u[i]; }
    const ua=new T3.BufferAttribute(Q.uv,2); r.m.geometry.setAttribute("uv",ua); r.m.geometry.setAttribute("auv",ua); r.m.material=Q.m; r.face=M0.face; return r; }
  function duoReady(a, g){ if(a.rig) return true; if(!bdData(a.bd)){ g.visible=false; return false; } const r=duoMake(a.bd); if(!r){ g.visible=false; return false; } a.rig=r; g.add(r.m); g.visible=true; return true; }
  function duoYaw(a, o){ return a.bd==="turtle" ? -0.5*Math.PI+(o.yw||0) : (o.ds==="laugh" || o.ds==="dazed" || o.ds==="idle") ? (a.face<0 ? 1.5*Math.PI-0.55 : -0.5*Math.PI+0.55) : a.face<0 ? Math.PI+0.22 : -0.22; }      /* a touch toward us, so both eyes read */
  function duoAnim(a, o, t){ const dt=a.lt===undefined ? 1/60 : Math.min(0.05, Math.max(0, t-a.lt)); a.lt=t; let cl="idle", tm=t, once=false; const s=o.stT||0;
    if(a.bd==="turtle"){ const d=o.ds||"idle"; cl=({ idle:"idle", wave:"wave", sit:"sit", sleep:"sleep", dance:"dance", cheer:"cheer" })[d]||"idle"; if(d==="wave"){ tm=s; once=true; } }
    else if(o.ko){ cl=o.ko.st==="fly" ? "fall" : "flee"; o.ex="Scared"; o.lx=0; o.ly=0.3; }
    else if(o.ds==="walk"){ cl="walk"; a.ct=(a.ct||0)+dt*Math.abs(o.vx||0)/(0.31*1.86*TL)*0.923*0.5; tm=a.ct; }
    else if(o.ds==="run"){ cl="run"; a.ct=(a.ct||0)+dt*Math.abs(o.vx||0)/185; tm=a.ct; }
    else if(o.ds==="spot" || o.ds==="swipe"){ cl=o.ds; tm=s; once=true; } else if(o.ds) cl=o.ds;
    if(a.cl!==cl){ a.pc=a.cl; a.ptm=a.ctm||0; a.bw=a.cl ? 1 : 0; a.cl=cl; } a.ctm=tm; a.bw=Math.max(0,(a.bw||0)-dt/0.16); a.ptm=(a.ptm||0)+dt*0.6; const bw=a.bw*a.bw*(3-2*a.bw);
    duoFaceTick(a.rig, o.ex||"Neutral", (o.lx||0), (o.ly||0), dt); bdPose(a.rig, cl, tm, once, a.pc, a.ptm, bw);
    if(o.sq>0){ o.sq=Math.max(0,o.sq-dt/0.28); const q=1-0.30*Math.sin(o.sq*Math.PI); a.rig.m.scale.set(TL/Math.sqrt(q),TL*q,TL/Math.sqrt(q)); } else a.rig.m.scale.set(TL,TL,TL); }
