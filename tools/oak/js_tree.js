    /* ---------------- (v1187) THE TREE, MODELED IN BLENDER ----------------
       The trunk (one surface: the hollow, the shelves, the knotholes, the scar, the branch collars), each limb with its
       forks and twigs as one filleted surface, the bracket fungi, the root ramp, the crown and its leaves, the ladder. */
    if(OT){ const OM={
        trunk: lit({tex:"bark", rep:[1,1/224], tint:[0.96,0.88,0.80], moss:0.42, mossLow:1, bump:6, fogk:0.02, vcol:true}),
        heart: lit({tex:"bark", rep:[2,1/120], tint:[0.62,0.44,0.30], bump:3, fogk:0.02, vcol:true}),
        scarwood: lit({tex:"bark", rep:[0.4,1/40], tint:[1.55,1.34,1.02], bump:1.5, vcol:true}),
        crack: lit({tint:[0.55,0.65,0.95], glow:0.05}),
        limb: lit({tex:"bark", rep:[0.5,1/150], tint:[1.02,0.94,0.86], moss:0.6, bump:3, vcol:true}),
        trunkc: lit({tex:"bark", rep:[1.5,1/220], tint:[0.96,0.88,0.80], moss:0.5, bump:5, fogk:0.02, vcol:true}),
        root: lit({tex:"bark", rep:[0.7,1/160], tint:[0.92,0.86,0.78], moss:0.9, mossLow:1, bump:4, vcol:true}),
        fungus: lit({clay:1, vcol:true, gloss:0.35, bump:1.2}),
        wood: lit({tex:"bark", rep:[0.6,1/60], tint:[1.25,1.05,0.85], bump:1.0}),
        leafC: M.leaf, foxfire: lit({vcol:true, glow:1.1, tint:[1,1,1]}) };
      const mats=new Proxy({}, { get:(o,k)=> typeof k!=="string" ? undefined : k.startsWith("limb_") ? OM.limb : k.startsWith("leaf_") ? M.leaf : OM[k] || (k==="default" ? M.trunk : undefined) });
      const g=xmModel("rf3_oaktree", mats); g.scale.setScalar(TL); scene.add(g);
      TH.oak_tree={ wind:[], crackM:OM.crack };
      for(const m of g.children){ m.frustumCulled=false; const k=m.userData.mat;
        if(k.startsWith("limb_W") || k.startsWith("leaf_W")){ const n=k.slice(5), mi=OAKTREE_META.limbs[n]; if(!mi) continue;
          const pos=m.geometry.attributes.position; TH.oak_tree.wind.push({m, n, mi, base:Float32Array.from(pos.array), pos, ph:rb()*6.28}); } }
      TH.oak_tree.windLimbs={}; for(const lb of limbs) if(lb._wind) TH.oak_tree.windLimbs[lb.row]=lb;
    }
