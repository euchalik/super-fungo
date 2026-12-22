    /* (v1187) THE WIND LIMBS: long and thin out at the edges, they sway in the gusts and give under him; the walk
       follows the same bend (branchTopAt -> __oakDipPx), so he rides it */
    { const OTr=TH.oak_tree; if(OTr){ const G=O.gust||0.5, fx2=(player.x+player.w/2)/TL, fr2=(player.y+player.h)/TL;
        OTr.load=OTr.load||{}; OTr.amp=OTr.amp||{};
        for(const row in OTr.windLimbs){ const lb=OTr.windLimbs[row], on=player.grounded && Math.abs(fr2-lb.row)<0.6 && fx2>Math.min(lb.x0,lb.x1+1)-0.2 && fx2<Math.max(lb.x0,lb.x1+1)+0.2;
          const tg = on ? Math.min(1, Math.abs(fx2-lb._xr)/Math.abs(lb._xt-lb._xr)) : 0;
          OTr.load[row]=(OTr.load[row]||0)+((tg*0.38)-(OTr.load[row]||0))*Math.min(1,dt*5);
          OTr.amp[row]=0.10+0.16*G*(0.6+0.4*Math.sin(t*2.3+lb.row)) + OTr.load[row]; }
        const dipAt=(lb,x)=>{ const k=Math.max(0,Math.min(1,(x-lb._xr)/(lb._xt-lb._xr))); return (OTr.amp[lb.row]||0)*k*k; };
        OTr.dipAt=dipAt;
        window.__oakDipPx=(r, wx)=>{ const lb=OTr.windLimbs[r]; return lb ? dipAt(lb, wx/TL)*TL : 0; };
        window.__oakDipU=(row, x)=>{ const lb=OTr.windLimbs[row]; return lb ? dipAt(lb, x) : 0; };
        for(const w of OTr.wind){ const lb=OTr.windLimbs[w.mi.row]; if(!lb) continue; const a=w.pos.array, b=w.base;
          const sway=Math.sin(t*1.9+w.ph)*0.05*G;
          for(let i=0;i<a.length;i+=3){ const x=b[i]; a[i+1]=b[i+1]-dipAt(lb,x); a[i+2]=b[i+2]+sway*Math.max(0,Math.min(1,(x-lb._xr)/(lb._xt-lb._xr))); }
          w.pos.needsUpdate=true; }
        if(OTr.crackM) OTr.crackM.uniforms.uGlow.value = 0.05 + (O.flashK||0)*6; } }
