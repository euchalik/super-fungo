  function monOverlay(K, S, dt){
    const X=K.monOv, cv=X.cv, c=X.c, on=S.title>0 && S.title<5.2;
    if(!on){ if(cv.style.display!=="none"){ cv.style.display="none"; X.waves=[]; window.__rexWarp=null; } return; }
    const W=innerWidth, H=innerHeight, dpr=Math.min(2, devicePixelRatio||1);
    if(cv.style.display==="none"){ cv.style.display="block"; X.waves=[]; }
    if(cv.width!==Math.round(W*dpr)){ cv.width=Math.round(W*dpr); cv.height=Math.round(H*dpr); }
    c.setTransform(dpr,0,0,dpr,0,0); c.clearRect(0,0,W,H); const t=S.title;
    let mx=W*0.5, my=H*0.4; try{ const v=new T3.Vector3(154.4*TL, (-PLANE_PARAMS.GR+4.5)*TL, 0); v.project(camera); mx=(v.x*0.5+0.5)*W; my=(0.5-v.y*0.5)*H; }catch(e){}
    if(t>0.45 && t<2.6){ X.wt-=dt; if(X.wt<=0){ X.wt=0.2; X.waves.push({r:0, a:1}); } }
    for(const w of X.waves){ w.r+=dt*Math.max(W,H)*0.85; w.a-=dt*0.85; } X.waves=X.waves.filter(w=>w.a>0);
    window.__rexWarp={ mx:mx/W, my:my/H, w:X.waves.map(w=>[w.r/Math.max(W,H), w.a]) };
    if(t>0.9){ const k=Math.min(1,(t-0.9)/0.25), out=t>4.6 ? Math.max(0,1-(t-4.6)/0.6) : 1, bh=Math.min(W<520 ? W*0.80/4.386+58 : 176, H*0.24), by=H-bh-Math.max(18,H*0.06);
      c.save(); c.globalAlpha=out; c.beginPath(); const top=[], bot=[];
      for(let i=0;i<=24;i++){ const xx=i/24*W; top.push([xx, by+bh*0.5*(1-k)+((i*37)%7-3)*1.6]); bot.push([xx, by+bh-bh*0.5*(1-k)+((i*53)%7-3)*1.6]); }
      c.moveTo(top[0][0],top[0][1]); for(const p of top) c.lineTo(p[0],p[1]); for(let i=bot.length-1;i>=0;i--) c.lineTo(bot[i][0],bot[i][1]); c.closePath();
      const gr=c.createLinearGradient(0,by,0,by+bh); gr.addColorStop(0,"#8c0f2a"); gr.addColorStop(1,"#3d0614"); c.fillStyle=gr; c.fill(); c.strokeStyle="#ff9db0"; c.lineWidth=3; c.stroke();
      const art=X.title && X.title.width ? X.title : null, aw=Math.min(W*0.80, 470), ah=aw/4.386, lines=art ? ["INCONSIDERATE"] : ["INCONSIDERATE","MONICA!"], fs=art ? Math.min(bh*0.27, W/13*1.35) : Math.min(bh*0.40, W/13*1.5);
      c.font="900 "+fs+"px Impact, 'Arial Black', 'Helvetica Neue', sans-serif"; c.textBaseline="middle"; let n=0;
      lines.forEach((txt, li)=>{ const tw=c.measureText(txt).width; let xx=W/2-tw/2; const yc=art ? by+14+fs*0.5 : by+bh/2+(lines.length>1 ? (li-0.5)*fs*1.02 : 0);
        for(let i=0;i<txt.length;i++,n++){ const ch=txt[i], cw=c.measureText(ch).width, lt=t-1.05-n*0.045; if(lt<0){ xx+=cw; continue; }
          const sc=lt<0.12 ? 1.9-0.9*(lt/0.12) : 1+0.05*Math.max(0,Math.sin(t*7+n))*Math.exp(-(lt-0.12)*3), yy=yc+Math.sin(t*5+n*0.7)*1.5;
          c.save(); c.translate(xx+cw/2, yy); c.scale(sc,sc); c.rotate(((n*29)%7-3)*0.012); c.fillStyle="#ffffff"; c.fillText(ch,-cw/2,0); c.restore(); xx+=cw; } });
      /* (v1255) her name is Eric's own lettering, the one on her ankle; it lands hard, and the skull's eyes light up */
      if(art){ const lt=t-1.62; if(lt>0){ const z=lt<0.13 ? 2.3-1.3*(lt/0.13) : 1+0.035*Math.exp(-(lt-0.13)*5)*Math.sin(lt*40), sh=lt<0.5 ? (0.5-lt)*7 : 0; c.save(); c.translate(W/2+Math.sin(t*91)*sh, by+bh-12-ah/2+Math.cos(t*77)*sh); c.scale(z,z); c.globalAlpha=out*Math.min(1,lt/0.08);
        const ey=Math.max(0,Math.min(1,(lt-0.45)/0.25))*(0.75+0.25*Math.sin(t*17)); if(ey>0) for(const ux of [0.2995,0.3655]){ const x0=(ux-0.5)*aw, y0=(0.478-0.5)*ah, r=ah*0.15, g=c.createRadialGradient(x0,y0,0,x0,y0,r); g.addColorStop(0,"rgba(255,236,120,"+ey+")"); g.addColorStop(0.45,"rgba(255,96,30,"+ey*0.95+")"); g.addColorStop(1,"rgba(255,30,30,0)"); c.fillStyle=g; c.fillRect(x0-r,y0-r,r*2,r*2); }
        c.drawImage(art,-aw/2,-ah/2,aw,ah); c.restore(); } }
      c.restore(); }
  }

  /* (v1255) two of her footprints, one for each foot: a third turns red with every hit */
  function monHpDraw(K, M){ const X=K.monHp, im=K.monOv.print; if(!X) return; const on=M.st==="fight" || (M.st==="beaten" && M.t<1.2); const o=on ? "1" : "0"; if(X.cv.style.opacity!==o) X.cv.style.opacity=o; if(!on || !im || !im.width) return;
    const k=M.f.map(g=>g.hp).join()+(M.f[0].fl>0.5||M.f[1].fl>0.5 ? "!" : ""); if(k===X.k) return; X.k=k; const c=X.c; c.clearRect(0,0,236,132); M.f.forEach((g,i)=>{ const h=118, w=im.width/im.height*h, cx=i ? 158 : 78, t=document.createElement("canvas"); t.width=Math.ceil(w); t.height=h; const x=t.getContext("2d"); x.save(); if(g.sd<0){ x.translate(w,0); x.scale(-1,1); } x.drawImage(im,0,0,w,h); x.restore(); x.globalCompositeOperation="source-atop"; x.fillStyle="rgba(255,255,255,0.92)"; x.fillRect(0,0,w,h);
      const q=(3-g.hp)/3; if(q>0){ x.fillStyle="#e2203c"; x.fillRect(0,0,w,h*q); x.fillStyle="rgba(120,0,20,0.55)"; x.fillRect(0,h*q-2,w,2); } x.fillStyle="rgba(30,10,40,0.40)"; for(const y of [1/3,2/3]) x.fillRect(0,h*y-1,w,1.5);
      c.save(); c.translate(cx,66); c.rotate(i ? 0.10 : -0.10); c.shadowColor="rgba(20,8,40,0.8)"; c.shadowBlur=9; c.globalAlpha=g.hp>0 ? 1 : 0.55; c.drawImage(t,-w/2,-h/2); c.restore(); }); }
  function monFx(K, M, TL, wing){ monHpDraw(K,M); const X=K.mfx; if(!X) return; const w=M.warn||{a:0}; X.warn.visible=!wing && w.a>0.02; if(X.warn.visible){ X.warn.material.uniforms.uA.value=w.a; X.warn.position.set(w.x*TL,0.07*TL,-1.9*TL); X.warn.scale.set((5.6-1.5*w.a)*TL,(9.6-1.8*w.a)*TL,1); }
    X.rings.forEach((m,i)=>{ const r=(M.rg||[])[i]; m.visible=!wing && !!r; if(!r) return; const R0=r.w ? 7.6 : 4.4, u=(r.r-1.4)/(R0-1.4), h=(r.w ? 1.25 : 0.95)*(0.55+0.45*Math.min(1,r.t*9)); m.position.set(r.x*TL,h*0.5*TL,0); m.scale.set(r.r*TL,h*TL,r.r*TL); const U=m.material.uniforms; U.uA.value=Math.min(1,r.t*20)*Math.pow(1-Math.min(1,u),0.6)*(r.w?1:0.75); U.uW.value=r.w?1:0; U.uR.value=r.r; });
    X.crumbs.forEach((m,i)=>{ const c=(M.cr||[])[i]; m.visible=!wing && !!c; if(c){ m.position.set(c.x*TL,(c.z+0.1)*TL,-c.y*TL); m.rotation.set(c.a,c.a*0.7,c.a*1.3); } });
    if(K.monArm){ const H=M.hd, g=K.monArm; g.visible=!wing && !!(H && H.st); if(g.visible){ g.position.set(H.x*TL,H.z*TL,-H.y*TL); g.rotation.y=H.ry||0; const u=g.userData.u; u.uE.value.set(H.a,-1.25,0,0); u.uWr.value.x=H.w; u.uKn.value.x=H.k; u.uPi.value.x=H.k*1.15; } }
    if(X.can){ const c=M.can; X.can.visible=!wing && !!(c && c.on); if(X.can.visible){ X.can.position.set(c.x*TL,(0.82+c.z)*TL,-c.y*TL); X.can.rotation.set(0.10*Math.sin(c.a*0.5),0.22*Math.sin(c.a*0.31),c.a); } } }
