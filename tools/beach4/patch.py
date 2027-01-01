# (v1285) THE BEACH, better: sea animals, whale, night party, sand, clouds (in the page's build, on the text s)
R('function b2Tick(S, t, dt){ const R=S.r,','function b2Tick(S, t, dt){ window.__b2S=S; const R=S.r,')
s=s.replace('v1284 · turtle mask','v1285 · beach')
import json as _j
BF='/home/claude/super-fungo/tools/beach4/'
i=s.index('  function b2Secret(S, t, dt, FL, fx){'); s=s[:i]+open(BF+'b4.js').read()+s[i:]
# the sea's animals: theirs now come from b4.js; the chest's part stays
i=s.index('    const F=S.surf, root=window.__b2Root, ox=B2OX*TL;',s.index('  function b2Secret(')); j=s.index('    if(C && C.fly){ const Fy=C.fly;',i)
s=s[:i]+'''    const F=S.surf, root=window.__b2Root, ox=B2OX*TL; if(!root || typeof camera==="undefined" || !camera) return;
    const S4=b4Sea(S, dt); if(!S4) return; const X=S.bx||(S.bx={ gift:0, wt:0, rest:0 }), W=S4.wh, C=window.__b2Gift;
    /* THE SECRET: float long enough, and out in the bay she rolls, lifts her tail out of the sea, and smacks it down; a treasure chest comes flying to the beach */
    X.rest=Math.max(0,X.rest-dt); X.wt = FL.k>0.95 ? X.wt+dt : Math.max(0, X.wt-dt*2);
    if(W && !W.on && X.wt>4.0 && X.rest<=0){ const gift = C && C.lock && X.gift===0; if(gift) X.gift=1; X.rest=38; W.on=true; W.k="dive"; W.t=0; W.sc=0.64; W.x=(b4Camx()+2.5)*TL; W.z=-64*TL;
      W.hit = gift ? (wx,wz)=>{ const lx=F.SHORE+4.5, ly=S.H(lx,0); C.fly={ t:0, T:2.6, x0:wx+ox, y0:S4.WY+2*TL, z0:wz+2*TL, x1:(lx+B2OX)*TL, y1:ly*TL, z1:0 }; C.lock=false; } : null; }
    b4Whale(S4, dt, W && W.hit); if(W && W.on && W.k==="dive" && W.t<7.5) W.x+=0;
    { const nk=NIGHTU.value; if(nk>0.25) for(const A of [W,...S4.dol]){ if(!A || !A.on) continue; S4.gl=(S4.gl||0)+dt*(A===W?75:34)*nk; while(S4.gl>1){ S4.gl--; const p=A.mt.uniforms.uP.value[(Math.random()*B4NP)|0], r=(A===W?2.4:0.8)*TL; if(p.y>S4.WY) S4.spray.put([p.x+(Math.random()-0.5)*2*r,p.y+(Math.random()-0.3)*r,p.z+r*0.8],[(Math.random()-0.5)*TL,Math.random()*2*TL,0],0.8+Math.random()*0.8,(A===W?0.24:0.15)*TL,2,Math.random()<0.6?[0.15,0.95,0.85]:[0.7,0.85,1.0]); } } }
'''+s[j:]
i=s.index('    /* the drops */\n    const Q=S.bxq, g=Q.pts.geometry.attributes;'); j=s.index('g.aA.needsUpdate=true; }',i)+len('g.aA.needsUpdate=true; }'); s=s[:i]+'    b4Flush(S4); }'+s[j:]
# the party's light
i=s.index('    if(G.party && !G.fx){ const grp=new T3.Group(); root.add(grp); const beams=[];'); j=s.index('      /* the mirror ball\'s sparkles thrown round the beach */',i); s=s[:i]+'''    b4Party(S, G, B, env, dt, tt, fx);
    if(G.party && !G.fx){ const grp=new T3.Group(); root.add(grp); const beams=[];
      const cols=[0xff3fa4, 0x3fd8ff, 0xffe23f, 0x7cff5a, 0xb36bff, 0xff7a2f];
      const v3=(c)=>new T3.Vector3(((c>>16)&255)/255, ((c>>8)&255)/255, (c&255)/255);
'''+s[j:]
R('      const TK=[[120.34,2.06,-32.6]','      SL0: ; const TK=[[120.34,2.06,-32.6]') if False else None
R('const L_=N_.SL, BT=window.__beat; for(let i=0;i<L_.n;i++){ const chase','const L_=N_.SL, BT=window.__beat; L_.p.visible=false; for(let i=0;i<L_.n;i++){ const chase')
R("{ const T_=N_.TR, X=S.bx, acts=X ? [...(X.dol||[]), X.wh].filter(A=>A && A.m && A.m.visible) : [];","{ const T_=N_.TR, X=null, acts=[];")
R("      cand.sort((a,b)=>a[0]-b[0]); cand.length=Math.min(cand.length, 10);","      if(window.B4_P) for(const p of window.B4_P.torch){ const d=Math.abs(p[0]-fx); if(d<34) cand.push([d*0.5+0.1, p[0]*TL+ox, (p[2]+0.9)*TL, -(p[1]-0.6)*TL, [1.0,0.56,0.22], 2.3*(0.92+0.08*Math.sin(tt*9+p[0])), 1]); }\n      cand.sort((a,b)=>a[0]-b[0]); cand.length=Math.min(cand.length, 10);")
R("const big=c[0]===0; v.set(c[1], c[2], c[3], (big ? 20000 : 7000) + c[5]*NK);","const big=c[0]===0; v.set(c[1], c[2], c[3], (big ? 26000 : c[6] ? 34000 : 7000) + c[5]*NK);")
R("col *= mix(vec3(1.0), vec3(0.24,0.30,0.55), uNightL);","col *= mix(vec3(1.0), vec3(0.30,0.39,0.66), uNightL);")
# sand: wind ripples in patches, pale and damp drifts, shell grit; less mustard (the beach only)
R("  const XLU = { mood:{value:0}, pl:{value:null}, plc:{value:null} };","  const XLU = { mood:{value:0}, pl:{value:null}, plc:{value:null} }, B4SAND={value:0};")
R("    uniform float uACut, uSheen, uGlit, uTopLit, uMood, uNightL;","    uniform float uB4; float b4n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); vec2 k=vec2(127.1,311.7); return mix(mix(fract(sin(dot(i,k))*43758.5453),fract(sin(dot(i+vec2(1.0,0.0),k))*43758.5453),f.x),mix(fract(sin(dot(i+vec2(0.0,1.0),k))*43758.5453),fract(sin(dot(i+vec2(1.0,1.0),k))*43758.5453),f.x),f.y); }\n    uniform float uACut, uSheen, uGlit, uTopLit, uMood, uNightL;")
R("uNightL:NIGHTU, uMood:XLU.mood,","uNightL:NIGHTU, uB4:B4SAND, uMood:XLU.mood,")
R("        base *= mix(vec3(1.05,0.99,0.92), vec3(0.97,0.98,1.03), cv*0.5+0.5);","""        base *= mix(vec3(1.05,0.99,0.92), vec3(0.97,0.98,1.03), cv*0.5+0.5);
        if(uB4>0.5){ vec2 q=vW.xz/32.0; float dst=1.0-smoothstep(26.0,60.0,length(cameraPosition-vW)/32.0), w=b4n(q*0.21)*9.0+b4n(q*0.95)*3.4+b4n(q*2.3)*1.1; float ph=q.y*7.6+q.x*1.1+w, pt=smoothstep(0.42,0.72,b4n(q*0.15+5.0))*smoothstep(0.22,0.55,b4n(q*vec2(0.55,0.9)+21.0)); float rr=sin(ph+0.45*sin(ph)), d1=cos(ph+0.45*sin(ph)); n=normalize(n+vec3(0.04,0.0,0.20)*d1*pt*flt*dst+vec3(b4n(q*2.1)-0.5,0.0,b4n(q*2.1+9.0)-0.5)*0.34*flt*dst);
          float big=b4n(q*0.085+2.0)*0.6+b4n(q*0.31+7.0)*0.4; base=mix(base,vec3(dot(base,vec3(0.33)))*vec3(1.08,1.0,0.90),0.46); base*=mix(vec3(0.86,0.83,0.80),vec3(1.05,1.04,1.02),smoothstep(0.25,0.72,big)); base*=1.0+(rr*0.030*pt+(b4n(q*23.0)-0.5)*0.11)*flt*dst;
          vec2 c5=floor(q*3.1), f5=fract(q*3.1)-0.5; float h5=fract(sin(dot(c5,vec2(41.3,289.1)))*45758.5); vec2 o5=(vec2(fract(h5*57.0),fract(h5*131.0))-0.5)*0.6; float an=h5*40.0; vec2 e5=mat2(cos(an),sin(an),-sin(an),cos(an))*(f5-o5); float sh=(1.0-smoothstep(0.75,1.0,length(e5*vec2(11.0,17.0))))*step(0.93,h5)*flt*dst; base=mix(base,mix(vec3(0.97,0.90,0.84),vec3(0.93,0.66,0.58),fract(h5*977.0))*(0.85+0.15*sin(e5.x*150.0)),sh); }""")
R("  function buildBeach2_(){\n","  function buildBeach2_(){ B4SAND.value=1;\n"); R("    TH.cr=null; TH.retro=null; TH.vents=[];","    B4SAND.value=0; TH.cr=null; TH.retro=null; TH.vents=[];")
# the sea's foam lines wander
R("        float band=sin(e*2.0 + t*1.4);","        float ew=e+(vn(q*0.23+vec2(t*0.03,0.0))-0.5)*4.2+(vn(q*0.9-t*0.05)-0.5)*0.9; float band=sin(ew*2.0 + t*1.4)-(1.0-smoothstep(0.30,0.62,vn(q*0.16+vec2(t*0.05,7.0))))*1.2;")
# files
R('const NMS=["rf_set"','const NMS=["b4_kit","rf_set"'); R('GZ=new Set([','GZ=new Set(["models/b4_kit",') if s.count('GZ=new Set([')==1 else None
R('beach2:["b2_towelset"','beach2:["b4_kit","b2_towelset"'); R('window.__LAZY={ reef:','window.__LAZY={ beach2:["data_b4.js?v=1285"], reef:')

R("            c2 = sc;\n","            if(uB4>0.5) sc*=vec3(0.90,0.89,0.93);\n            c2 = sc;\n")
# the surf: a crest that wanders and breaks in places, not one straight rope
R("float x0Of(float d, float sd){ return uShore-0.6+uKZ*(d-6.0)+0.6*sin(d*0.09+sd); }","float x0Of(float d, float sd){ return uShore-0.6+uKZ*(d-6.0)+0.6*sin(d*0.09+sd)+0.50*sin(d*0.34+sd*1.7)+0.28*sin(d*0.77+sd*4.1); }")
R("  const x0Of=(d,sd)=>SHORE-0.6+KZ*(d-6)+0.6*Math.sin(d*0.09+sd);","  const x0Of=(d,sd)=>SHORE-0.6+KZ*(d-6)+0.6*Math.sin(d*0.09+sd)+0.50*Math.sin(d*0.34+sd*1.7)+0.28*Math.sin(d*0.77+sd*4.1);")
R("float cf=smoothstep(0.30,0.78, vWv.z*(0.22+0.62*dense+0.5*lace))*0.92;","float bq=vn(vec2(d*0.42+3.0,uTime*0.16)), fq2=vn(vec2(x*2.6-uTime*0.8,d*2.2)); float cf=smoothstep(0.26,0.72, vWv.z*(0.16+0.62*dense+0.45*lace)*(0.25+1.15*smoothstep(0.28,0.66,bq))*(0.55+0.8*fq2))*0.92;")

R("vec2 mp=vec2(dot(d,mu), dot(d,mv))/0.042;","vec2 mp=vec2(dot(d,mu), dot(d,mv))/0.034;")
R("  S.splash=(x,pw)=>{ const u=S.levelAt(x);","  S.splash=(x,pw)=>{ if(window.__b4Spl && window.__b4Spl(x,pw)) return; const u=S.levelAt(x);")
R("    if(RGF) for(let k=0;k<2;k++){","    RGM.uniforms.uFogK.value=0.02; if(RGF) for(let k=0;k<2;k++){")
# the drip-castle spires beside the castle: real dribbled sand (Blender) in place of the turned saw-teeth
i=s.index("        for(const [sx,sd,hh] of [[c.x0-1.0,6.5,15]"); j=s.index("\n",i); assert "lathe(B.sandC, sx, sd, prof, 12); }" in s[i:j]; s=s[:i]+s[j+1:]

i=s.index("    /* footprints of a gull, wandering along the wet sand */"); j=s.index("\n",s.index("{ let x=4, d=-5.2",i)); j=s.index("\n",j+1); assert "tube(B.sandC, [[fx,fd,h]" in s[i:j]; s=s[:i]+s[j+1:]      # they read as little planks
R("            vec3 cell = floor(vW*0.62);","            vec3 cell = floor(vW*(uB4>0.5 ? 1.7 : 0.62));")

R("fq*0.85);\n            col = mix(col, nc, uNight); }","fq*0.85);\n            col = mix(col, nc, uNight); }") 
R("vec3(0.10,0.80,0.72)*(0.55+0.45*sin(uTime*2.3+vW.x*0.05))","vec3(0.10,0.80,0.72)*(0.82+0.18*sin(uTime*2.3+vW.x*0.05))")
import re as _r
i=s.index("  function buildBeach2_(){"); m=_r.compile(r"const inSight=\((\w+), ?(\w+), ?(\w+)\) ?=> ?").search(s,i); assert m and m.start()-i<400000; a,b=m.group(1),m.group(2); s=s[:m.end()]+"(%s>151 && %s<166 && %s>4.2 && %s<11.5) || "%(a,a,b,b)+s[m.end():]      # the booth's own ground: nothing grows there
R("        col=mix(col, vec3(1.0), clamp(crest+(lace*0.85+line)*(1.0-lg),0.0,1.0)*(1.0-fb));","        float bkS=1.0-smoothstep(uFS+0.5,uFS+2.0,d); lace*=bkS; line*=bkS;      /* (v1285) no white block where the sea turns the corner behind the beach */\n        col=mix(col, vec3(1.0), clamp(crest+(lace*0.85+line)*(1.0-lg),0.0,1.0)*(1.0-fb));")
