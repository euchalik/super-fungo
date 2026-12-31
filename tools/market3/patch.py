# (v1270) the Supermarket rebuilt: run from tools/duo/patch.py, on the page text s
M3='/home/claude/super-fungo/tools/market3/'; import re as _re
R('window.__LAZY={ market:["data_market.js?v=1",','window.__LAZY={ market:["data_mk3.js?v=1270",')
_n='"mk3_produce","mk3_store","mk3_freezer","mk3_checkout","mk3_items","mk3_bits","mk3_scale","mk3_bananas","mk3_dinobox"'
R('market:["mk_store","mk_produce","mk_freezer","mk_checkout","mk_items","mk_scale","mk_bananas","mk_dinobox","mk_gum"]','market:[%s,"mk_gum"]'%_n)
i=s.index('const NMS=['); j=s.index(']',i); l=s[i:j]
for k in ('mk_store','mk_produce','mk_freezer','mk_checkout','mk_items','mk_scale','mk_bananas','mk_dinobox'): assert '"%s"'%k in l,k; l=l.replace('"%s",'%k,'').replace(',"%s"'%k,'')
s=s[:i]+l.replace('const NMS=[','const NMS=['+_n+',')+s[j:]
i=s.index('GZ=new Set(['); s=s[:i+len('GZ=new Set([')]+','.join('"models/%s"'%k for k in _n.replace('"','').split(','))+','+s[i+len('GZ=new Set(['):]
R('  function buildMarket(){\n',open(M3+'mk3.js').read()+'  function buildMarket(){\n')
R('    const addModel=(name)=>{ const g=xmModel(name, mats); if(!g) return null; g.scale.setScalar(TL);\n','    const M3=mk3Mats(K); K.M3=M3; const m3=(name,dyn,pre)=>{ const o={}; const p=(window.__models||{})[name]; try{ for(const q of (p && p.json && p.json.materials)||[]){ const k=q.name, b=k.split("__").pop().replace(/^w_/,""); o[k]= b==="fglass" ? M.fglass : b==="glass"||b==="glassd" ? GL3 : M3(b,dyn); } }catch(e){} o.default=o.default||M3("F_matte",dyn); return o; };\n    const GL3=new T3.ShaderMaterial({ transparent:true, depthWrite:false, side:T3.DoubleSide, vertexShader:"varying vec3 vW; varying vec2 vU; void main(){ vU=uv; vec4 w=modelMatrix*vec4(position,1.0); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }", fragmentShader:"varying vec3 vW; varying vec2 vU; void main(){ float x=(vW.x-cameraPosition.x*0.55)/32.0+vW.y/32.0*0.5; float s=smoothstep(0.75,1.0,sin(x*0.55))*0.6+smoothstep(0.93,1.0,sin(x*1.7+1.0))*0.5; float fg=smoothstep(0.16,0.0,vU.y)*0.35; gl_FragColor=vec4(vec3(0.80,0.92,1.0),0.05+0.10*s+0.25*fg); }" });\n    const addModel=(name)=>{ const g=xmModel(name, m3(name,0)); if(!g) return null; g.scale.setScalar(TL);\n')
R('g.children.forEach(m=>{ const nm=m.userData.mat||"", walk=nm.indexOf("w_")===0;','g.children.forEach(m=>{ const nm=m.userData.mat||"", walk=nm.indexOf("w_")===0; if(nm==="glassd") m.renderOrder=6;')
R('addModel("mk_store"); addModel("mk_produce"); const fz=addModel("mk_freezer"); addModel("mk_checkout");','addModel("mk3_store"); addModel("mk3_produce"); const fz=addModel("mk3_freezer"); addModel("mk3_checkout");')
R('const gm=lit({clay:1, tex:tt, uvtex:true, tint:[1.12,1.12,1.12], gloss:0.45, bump:0, fogk:0.004, fog0:10});','const gm=M3("F_paint",1).clone(); gm.uniforms.uTex.value=tt; gm.uniforms.uTime=FOGU.time; gm.uniforms.uShP=SHU.p; gm.uniforms.uShR=SHU.r; gm.uniforms.uShZ=SHU.z; gm.uniforms.uFoc=MKF.f; gm.uniforms.uCF=MKF.cf;')
R('const dm={ default:M.matte }; for(const p of ["body","inside","flapF","flapB","flapL","flapR"]){ dm["db"+p+"__dx_matte"]=M.dx_matte; dm["db"+p+"__matte"]=M.matte; }\n        const g=xmModel("mk_dinobox", dm);','const g=xmModel("mk3_dinobox", m3("mk3_dinobox",1));')
R('const bm={ default:M.matte }; H.forEach((h,i)=>{ for(const k of ["fx_waxy","matte","metal"]) bm["bn"+i+"__"+k]=M[k]; });\n        const g=xmModel("mk_bananas", bm);','const g=xmModel("mk3_bananas", m3("mk3_bananas",0));')
i=s.index('sm={ default:M.metal };'); j=s.index('const g=xmModel("mk_scale", sm);',i); s=s[:i]+'sm=m3("mk3_scale",1); '+s[j:].replace('const g=xmModel("mk_scale", sm);','const g=xmModel("mk3_scale", sm);',1)
R('{ const g=xmModel("mk_items", { default:M.matte });\n      if(g) g.children.forEach(m=>{ const a=(m.userData.mat||"").split("__"), kind=a[0].slice(3), mat=a[1]; (K.tpl[kind]=K.tpl[kind]||[]).push({ nm:mat, geo:m.geometry, mat:(mat==="glass" ? M.plastic : mats[mat])||M.matte }); }); }',
  'for(const nm3 of ["mk3_items","mk3_bits"]){ const g=xmModel(nm3, m3(nm3,1));\n      if(g) g.children.forEach(m=>{ const a=(m.userData.mat||"").split("__"), kind=a[0].slice(3), mat=a[1]; (K.tpl[kind]=K.tpl[kind]||[]).push({ nm:mat, geo:m.geometry, mat:M3(mat,1) }); }); }')
R('    if(renderer) renderer.setClearColor(0xe9ecef, 1);\n  }\n  function tickMarket(t, dt){','    if(renderer) renderer.setClearColor(0x1d1917, 1); { const m=new T3.Mesh(new T3.PlaneGeometry(900*TL,400*TL), new T3.MeshBasicMaterial({ color:0x1d1917 })); m.position.set(162*TL,-40*TL,-150*TL); m.userData.noGround=true; K.grp.add(m); }\n  }\n  function tickMarket(t, dt){')
R('const K=TH.mk; if(!K) return; const G=(typeof MK!=="undefined" && MK.on) ? MK : null; K.t+=dt;','const K=TH.mk; if(!K) return; const G=(typeof MK!=="undefined" && MK.on) ? MK : null; K.t+=dt; try{ tickMarket3(K, dt); }catch(e){ if(!K.m3e){ K.m3e=1; console.log("mk3",e); } }')
R('if(window.POSTFX && !window.POSTFX.plane)','if(window.POSTFX && !window.POSTFX.market) window.POSTFX.market={ exp:1.0, con:1.03, sat:1.0, shadow:[0.98,0.97,1.0], high:[1.03,1.0,0.95], thr:0.90, chroma:0, bloom:0.12, bloomR:1.8, bloomTint:[1.0,0.94,0.84], twinkle:0, dof:0, dofR:1, band:0.12, vig:0.34, mini:1 };   /* (v1270) */\nif(window.POSTFX && !window.POSTFX.plane)')
i=s.index('    if(t==="market") return {\n'); j=s.index('};\n',i)+3
s=s[:i]+'''    if(t==="market") return {   /* (v1270) warm lamps over a dim store */
      fogLo:[0.15,0.13,0.12], fogHi:[0.12,0.11,0.11], skyLo:[0.16,0.14,0.13], skyHi:[0.11,0.10,0.10],
      sun:[1.02,0.96,0.87], sky:[0.72,0.72,0.78], skyL:[0.74,0.68,0.60], cloud:[1,1,1],
      sunD:[-0.20,0.80,0.56], rim:[1.0,0.92,0.80,0.38] };
'''+s[j:]
exec(open(M3+'patch2.py').read())
s=s.replace('v1269 · models','v1270 · models')
exec(open(M3+'patch3.py').read())
exec(open('/home/claude/super-fungo/tools/feast2/patch.py').read())
