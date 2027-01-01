# (v1279) the levels' picture files (data_*.js) travel packed too, as data_*.gz.wasm; where there is no packed one, the plain script. And five more models. Room for new levels: the artifact holds 256 MB
R("""    const sc=document.createElement("script"); sc.src=f; sc.async=false;
    sc.onload=()=>{ got[f]=true; const q=busy[f]; busy[f]=null; q.forEach(r=>r(true)); };""","""    const sc=document.createElement("script"); sc.async=false; const plain=()=>{ sc.src=f; document.head.appendChild(sc); };
    sc.onload=()=>{ got[f]=true; const q=busy[f]; busy[f]=null; q.forEach(r=>r(true)); };
    sc.onerror=()=>{ const q=busy[f]; busy[f]=null; sc.remove(); q.forEach(r=>r(false)); };   /* a failed one is tried again next time it's asked for */
    if(typeof DecompressionStream!=="undefined"){ fetch(f.replace(/\\.js(\\?|$)/,".gz.wasm$1")).then(async r=>{ if(!r.ok) throw 0; const t=await new Response(r.body.pipeThrough(new DecompressionStream("gzip"))).text(); if(t.slice(0,7)!=="window." && t.length<1000) throw 0; const s2=document.createElement("script"); s2.textContent=t; document.head.appendChild(s2); s2.remove(); sc.onload(); }).catch(plain); return; }
    plain(); });""")
k=s.index('    sc.onerror=()=>{ const q=busy[f]',s.index('    plain(); });')); e=s.index('document.head.appendChild(sc); });',k)+len('document.head.appendChild(sc); });\n'); assert e-k<260,e-k; s=s[:k]+s[e:]
i=s.index("GZ=new Set([")+len("GZ=new Set(["); s=s[:i]+'"models/lv_yard","models/rt3_moth","models/rt3_dino","models/rt3_drag","models/bd_hats",'+s[i:]
