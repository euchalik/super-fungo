# (v1273) the plant remade; the ground follows the food; no blocks you can't see (run from tools/plane/patch.py on the page text s)
P4='/home/claude/super-fungo/tools/plant4/'; import json as _j
R('"bq_lib","bq_room","bq_stems","pie","bd_ant"','"bq_lib","bq_room","bq4_plant","pie","bd_ant"')
i=s.index('const NMS=['); j=s.index(']',i); s=s[:i]+s[i:j].replace('"bq_stems"','"bq4_plant"')+s[j:]
i=s.index('GZ=new Set(['); j=s.index(']',i); s=s[:i]+s[i:j].replace('"models/bq_stems"','"models/bq4_plant"')+s[j:]
assert s.count('bq4_plant')==3,s.count('bq4_plant')
R('const BQSTEM=(window.__models||{}).bq_stems','const BQSTEM=(window.__models||{}).bq4_plant')
# the parts: new blades take the old ones' names; their uv says which picture they wear
R('for(const q of parts) o[q.node]=q; return o; }catch(err){ window.__bqErr=String(err); return null; } })();','''for(const q of parts) o[q.node]=q;
      const e4=Mx.bq4_plant; if(e4 && e4.json){ if(!e4.parts4){ e4.parts4=xmParts(e4.json, e4.bin); for(const q of e4.parts4){ const k=/^lf_heart/.test(q.node) ? 12 : /^lf_corn|^d_/.test(q.node) ? 16 : /^lf_|\\+leaf$/.test(q.node) ? 14 : 10, uv=new Float32Array(q.uv); for(let a=0;a<uv.length;a+=2) uv[a]=k+Math.min(1.99,uv[a]); q.uv=uv; } } for(const q of e4.parts4) if(/^lf_|^stub/.test(q.node)) o[q.node]=q; }
      return o; }catch(err){ window.__bqErr=String(err); return null; } })();''')
R('''const kind = o.strap || Bt===B.corn ? "lf_corn" :''','''const deep=base.y>15, vr=(Math.abs(Math.round(base.x*7+base.z*13))%2), kind = o.walk ? "lf_walk" : o.strap || Bt===B.corn ? "lf_corn" :''')
R('kind==="lf_zin" ? 0.25 : 0.10;\n        bqAdd(kind,','kind==="lf_zin"||kind==="lf_walk" ? 0.25 : 0.10;\n        bqAdd(kind==="lf_walk" ? kind : kind+(deep ? "_l0" : "_h"+vr),')
R('len, 2.3, {fold:0.1, arch:-0.03, I:12});\n          top=','len, 2.3, {fold:0.1, arch:-0.03, I:12, walk:1});\n          top=')
R('      twine=function(x, d, uTop, uBot, o){ const Lv','      if(BQL["stub"]) twine=function(){}; else twine=function(x, d, uTop, uBot, o){ const Lv')
R('        stem(bt("stem"), [T(0.2,1.0,-0.4), T(0.5,1.3,-1.6), T(0.2,1.6,-3.2)], 0.2, 0.16, 6); });','        if(!bqAdd("stub", {c:T(0,0,0), A:T(1,0,0), B:T(0,1,0), N:T(0,0,1)}, 1)) stem(bt("stem"), [T(0.2,1.0,-0.4), T(0.5,1.3,-1.6), T(0.2,1.6,-3.2)], 0.2, 0.16, 6); });')
R('    bqOpen(BQS, 0, 0, 0);\n','    if(BQL && BQL["stub"]) BQM.userData.peaBox=%s.map(b=>b.map(v=>v*TL));\n    bqOpen(BQS, 0, 0, 0);\n'%_j.dumps([[round(v,2) for v in b] for b in _j.load(open('/home/claude/work/fe/vinebox.json'))],separators=(',',':')))
R('try{ const parts=xmParts(BQSTEM.json, BQSTEM.bin)||[], byKey={};','try{ const parts=BQSTEM.parts4||xmParts(BQSTEM.json, BQSTEM.bin)||[], byKey={}, more=parts.filter(q=>/^v_/.test(q.node));')
R('for(const r of stemRec.concat(drapeRec.map(d=>({drape:d.j})))){ const q=r.drape!=null ? byKey["d_"+r.drape] : byKey[key(r)];','for(const r of stemRec.concat(stemRec.filter(r=>byKey[key(r)+"+leaf"]).map(r=>({q:byKey[key(r)+"+leaf"]})), more.map(q=>({q})), drapeRec.map(d=>({drape:d.j})))){ const q=r.q ? r.q : r.drape!=null ? byKey["d_"+r.drape] : byKey[key(r)];')
# the shading: real blade and stem pictures, relief, light coming through
a_=s.index('  const BQ_FS=`'); b_=s.index('`;',a_); f_=s[a_:b_]
def r_(x,y):
    global f_; assert f_.count(x)==1,(f_.count(x),x); f_=f_.replace(x,y)
r_('uniform vec4 uHole; uniform vec4 uWat;','uniform vec4 uHole; uniform vec4 uWat; uniform sampler2D uLfC,uLfN,uStm;\n    vec3 bump4(vec3 n, vec2 uv, vec2 d, float k){ vec3 px=dFdx(vW), py=dFdy(vW); vec2 ux=dFdx(uv), uy=dFdy(uv); float dt=ux.x*uy.y-uy.x*ux.y; if(abs(dt)<1e-12) return n; vec3 T=normalize((px*uy.y-py*ux.y)*sign(dt)), B=normalize((py*ux.x-px*uy.x)*sign(dt)); return normalize(n+(T*d.x+B*d.y)*k); }')
r_('vec3 base=vCol; float sss=0.55, spec=0.25, rough=0.5, sheen=0.12;','vec3 base=vCol; float sss=0.55, spec=0.25, rough=0.5, sheen=0.12, thru=0.0;')
r_('      if(pat<0.5){','''      if(pat>5.5){                              /* (v1273) a leaf blade: 6 broad, 7 lance, 8 strap */
        vec2 c0=pat<6.5 ? vec2(0.0,0.0) : pat<7.5 ? vec2(0.5,0.0) : vec2(0.0,2.0/3.0), cs=pat<7.5 ? vec2(0.5,2.0/3.0) : vec2(1.0,1.0/3.0), q=c0+cs*clamp(vec2(u,v),0.006,0.994);
        vec3 t=texture2D(uLfC,q).rgb, r=texture2D(uLfN,q).rgb; float lod=1.0-smoothstep(900.0,2200.0,distance(cameraPosition,vW));
        n=bump4(n, vec2(u,v), (r.xy-0.5), 1.05*lod);
        float mo=vn(vW.xy*0.0065+vW.z*0.004); base=t*(vCol*2.0)*mix(vec3(0.80,0.90,0.86),vec3(1.14,1.08,0.86),mo);
        if(!gl_FrontFacing) base=mix(base, vec3(dot(base,vec3(0.35,0.5,0.15)))*vec3(0.86,1.10,0.66), 0.42)*1.10;
        thru=r.z; sss=0.42; spec=gl_FrontFacing ? 0.50 : 0.16; rough=0.42; sheen=0.05;
      } else if(pat<0.5){''')
r_('      } else if(pat>4.5){ ','''      } else if(pat>4.5 && uTL4>0.5){           /* (v1273) a stem: fibers, small marks, a waxy skin; u is tiles along it / 80 */
        vec2 q=vec2(u*80.0/6.0, v); vec3 t=texture2D(uStm,q).rgb; float px=length(fwidth(q*vec2(6.0,1.0)));
        base*=0.72+0.56*t.r; base=mix(base, vec3(0.62,0.66,0.40), t.b*0.30); n=bump4(n, q, vec2(0.0, (texture2D(uStm,q+vec2(0.0,0.012)).g-texture2D(uStm,q-vec2(0.0,0.012)).g)*-1.0), 1.3*smoothstep(0.30,0.05,px));
        sss=0.26; spec=0.42; rough=0.36; sheen=0.16; thru=0.25;
      } else if(pat>4.5){ ''')
r_('      col+=sheen*base*vec3(1.0,0.95,0.9)','      col+=base*vec3(1.25,1.30,0.42)*thru*(0.10+0.42*pow(max(0.0,dot(-V,normalize(vec3(0.10,0.30,0.95)))),3.0)*max(0.0,1.0-ndl))*0.62;\n      col+=sheen*base*vec3(1.0,0.95,0.9)')
r_('uniform vec4 uShP; uniform vec2 uShR; uniform float uShZ;','uniform vec4 uShP; uniform vec2 uShR; uniform float uShZ, uTL4;')
s=s[:a_]+f_+s[b_:]
R('const BQM=new T3.ShaderMaterial({ vertexShader:BQ_VS, fragmentShader:BQ_FS, side:T3.DoubleSide,\n      uniforms:{ ','''const BQ4T=(()=>{ const TX=window.BQ3_TEX||{}; return (n,w,rep)=>{ const cv=document.createElement("canvas"); cv.width=cv.height=4; const c=cv.getContext("2d"); c.fillStyle=n==="LN" ? "#8080c0" : n==="ST" ? "#808000" : "#2f5a1e"; c.fillRect(0,0,4,4); const t=new T3.CanvasTexture(cv); t.flipY=false; t.anisotropy=4; t.wrapS=t.wrapT=rep ? T3.RepeatWrapping : T3.ClampToEdgeWrapping; if(TX[n]){ const im=new Image(); im.onload=()=>{ t.dispose(); t.image=im; t.needsUpdate=true; }; im.src=TX[n]; } return {value:t}; }; })();
    const BQM=new T3.ShaderMaterial({ vertexShader:BQ_VS, fragmentShader:BQ_FS, side:T3.DoubleSide, extensions:{ derivatives:true },
      uniforms:{ uLfC:BQ4T("LC"), uLfN:BQ4T("LN"), uStm:BQ4T("ST",0,1), uTL4:{value:((window.__models||{}).bq4_plant||{}).json ? 1 : 0}, ''')
R('stem(bat("stem"), [b, b.clone().add(T(sg*0.9,0.2,0.35)), b.clone().add(T(sg*1.7,0.3,0.1))], 0.06, 0.03, 4)','stem(bat("stem"), crr([b, b.clone().add(T(sg*0.9,0.2,0.35)), b.clone().add(T(sg*1.7,0.3,0.1))],5), 0.06, 0.02, 5)')
R('data_bq3.js?v=1272','data_bq3.js?v=1273'); s=s.replace('v1272 · models','v1273 · models')
# the turned-up leaf beside the glass is one wall all the way up, no ledges on it
R('''      if(q.c1<wl-1) for(let r=q.r-3; r<=q.r; r++) if(g[r] && g[r][wl-1]===".") g[r][wl-1]="#"; } }catch(e){}''','''      }
      const dr=P.plats.filter(q=>q.k==="drape"&&q.pl===0).map(q=>q.r); if(dr.length) for(let r=Math.min(...dr); r<=Math.max(...dr); r++) if(g[r] && g[r][wl-1]===".") g[r][wl-1]="#"; }catch(e){}''')
exec(open(P4+'ground.py').read())
