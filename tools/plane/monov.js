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
    if(t>0.9){ const k=Math.min(1,(t-0.9)/0.25), out=t>4.6 ? Math.max(0,1-(t-4.6)/0.6) : 1, bh=Math.min(120, H*0.15), by=H-bh-Math.max(18,H*0.06);
      c.save(); c.globalAlpha=out; c.beginPath(); const top=[], bot=[];
      for(let i=0;i<=24;i++){ const xx=i/24*W; top.push([xx, by+bh*0.5*(1-k)+((i*37)%7-3)*1.6]); bot.push([xx, by+bh-bh*0.5*(1-k)+((i*53)%7-3)*1.6]); }
      c.moveTo(top[0][0],top[0][1]); for(const p of top) c.lineTo(p[0],p[1]); for(let i=bot.length-1;i>=0;i--) c.lineTo(bot[i][0],bot[i][1]); c.closePath();
      const gr=c.createLinearGradient(0,by,0,by+bh); gr.addColorStop(0,"#8c0f2a"); gr.addColorStop(1,"#3d0614"); c.fillStyle=gr; c.fill(); c.strokeStyle="#ff9db0"; c.lineWidth=3; c.stroke();
      const lines=W<520 ? ["INCONSIDERATE","MONICA!"] : ["INCONSIDERATE MONICA!"], fs=Math.min(bh*(lines.length>1?0.40:0.62), W/Math.max(...lines.map(l=>l.length))*1.5);
      c.font="900 "+fs+"px Impact, 'Arial Black', 'Helvetica Neue', sans-serif"; c.textBaseline="middle"; let n=0;
      lines.forEach((txt, li)=>{ const tw=c.measureText(txt).width; let xx=W/2-tw/2; const yc=by+bh/2+(lines.length>1 ? (li-0.5)*fs*1.02 : 0);
        for(let i=0;i<txt.length;i++,n++){ const ch=txt[i], cw=c.measureText(ch).width, lt=t-1.05-n*0.045; if(lt<0){ xx+=cw; continue; }
          const sc=lt<0.12 ? 1.9-0.9*(lt/0.12) : 1+0.05*Math.max(0,Math.sin(t*7+n))*Math.exp(-(lt-0.12)*3), yy=yc+Math.sin(t*5+n*0.7)*1.5;
          c.save(); c.translate(xx+cw/2, yy); c.scale(sc,sc); c.rotate(((n*29)%7-3)*0.012); c.fillStyle="#ffffff"; c.fillText(ch,-cw/2,0); c.restore(); xx+=cw; } });
      c.restore(); }
  }
