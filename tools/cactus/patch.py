# (v1275) the Cactus level: Palm Springs (run at the end of the page's build, on the text s)
CT='/home/claude/super-fungo/tools/cactus/'; import json as _j,re as _r
_m=_j.dumps(_j.load(open('/home/claude/work/ct/marks.json')),separators=(',',':')); _m=_r.sub(r'(\d+\.\d{2})\d+',r'\1',_m)
i=s.index('  function buildCactus(){'); a=s.index('    /* ---------- the garden floor ---------- */',i); b=s.index('    /* pollen motes drifting gold in the last light */',a)
s=s[:i]+open(CT+'ct.js').read()+s[i:a]+open(CT+'build.js').read().replace('/*MARKS*/',_m)+s[b:]
i=s.index('  function buildCactus(){'); a=s.index("    const tx=(name,tint,scale,o)=>cl(",i); b=s.index('    const rb=rng(5150);',a); s=s[:a]+s[b:]      # the old plants' paints
i=s.index('  function cactBackdrop(layer){'); 
R('const NMS=["bq3_kitchen"','const NMS=["ct_set","bq3_kitchen"'); R('  const GROUPS={ plane:["pl_set"','  const GROUPS={ cactus:["ct_set","bd_ant"], plane:["pl_set"'); R('GZ=new Set(["models/bq3_kitchen"','GZ=new Set(["models/ct_set","models/bq3_kitchen"'); R('window.__LAZY={ vase:','window.__LAZY={ cactus:["data_ct.js?v=1275"], vase:')
R('for(let i=0;i<90;i++){ const s=new T3.Sprite(new T3.SpriteMaterial({map:mt, transparent:true, depthWrite:false, blending:T3.AdditiveBlending, opacity:0, color:0xffd8a8}));\n      const sz=U(rb,2,5); s.scale.set(sz,sz,1); scene.add(s); TH.cac','for(let i=0;i<40;i++){ const s=new T3.Sprite(new T3.SpriteMaterial({map:mt, transparent:true, depthWrite:false, blending:T3.AdditiveBlending, opacity:0, color:0xffe2b8}));\n      const sz=U(rb,1.5,3.5); s.scale.set(sz,sz,1); scene.add(s); TH.cac')
R('    const C=TH.cac; if(!C) return; dt=Math.min(dt, 0.05);\n','    const C=TH.cac; if(!C) return; dt=Math.min(dt, 0.05); if(TH.ctSky) TH.ctSky.value=0.012*Math.sin(t*0.011);   /* the clouds move over the ridge */\n')
i=s.index('    if(t==="cactus") return {   /* (v1168)'); j=s.index('    if(t==="oak") return {',i)
s=s[:i]+'''    if(t==="cactus") return {   /* (v1275) Palm Springs, a winter afternoon: warm sun from high on the left, blue sky, sand throwing light back */
      fogLo:[0.74,0.72,0.66], fogHi:[0.72,0.80,0.90], skyLo:[0.80,0.84,0.88], skyHi:[0.30,0.48,0.80],
      sun:[1.10,0.93,0.70], sky:[0.56,0.68,0.94], skyL:[0.66,0.54,0.40], cloud:[0.95,0.95,0.96],
      sunD:[-0.60,0.655,0.46], rim:[1.0,0.90,0.72,0.34] };
'''+s[j:]
s=s.replace('v1274 · models','v1278 · models')
import base64 as _b; i=s.index('const PORTAL_CARDS = {'); k=s.index('"Cactus Sunset":"data:image',i)+len('"Cactus Sunset":"'); s=s[:k]+'data:image/jpeg;base64,'+_b.b64encode(open(CT+'card.jpg','rb').read()).decode()+s[s.index('"',k):]
# (v1276, Eric: "Add ants to it, and have them be like hiding in the sand and they jump out")
R('/* ANTX_END */',open(CT+'sand.js').read()+'/* ANTX_END */')
R('function antxTick(e, dt){ const A=e.ax,','function antxTick(e, dt){ if(e.ax.k==="dig"){ digTick(e, dt); return; } const A=e.ax,')
R('if(e.ax){ antxTick(e, dt); return; } const cx=','if(e.ax){ antxTick(e, dt); return; } if(e.dg && digBack(e, dt)) return; const cx=')
R('function antHit(e, prevBottom, ey){ ','function antHit(e, prevBottom, ey){ if(e.ax && e.ax.k==="dig" && digHit(e, prevBottom, ey)) return true; ')
R('ds:ax.k==="nap" ? "nap" :','ds:ax.k==="dig" ? "hide" : ax.k==="nap" ? "nap" :')
R('const ANTX_AT={ vase:','const ANTX_AT={ cactus:[ [22.5,44,{k:"dig"},3], [40.5,44,{k:"dig",late:1},3], [58.5,44,{k:"dig"},3], [70,44,{k:"dig",late:1},2], [92.5,44,{k:"dig"},3], [105,44,{k:"dig",late:1},2], [121,44,{k:"dig"},2] ], vase:')
R('o.ds==="nap" || o.ds==="stomp" || o.ds==="hold") ? (a.face<0','o.ds==="nap" || o.ds==="stomp" || o.ds==="hold" || o.ds==="hide" || o.ds==="duck" || o.ds==="burst") ? (a.face<0')
R('o.ds==="stomp" || o.ds==="kick"){ cl=o.ds;','o.ds==="stomp" || o.ds==="kick" || o.ds==="burst"){ cl=o.ds;')
R('    else if(o.ds==="carry"){ cl="carry";','    else if(o.ds==="hide" || o.ds==="duck") cl="lurk";\n    else if(o.ds==="carry"){ cl="carry";')
R('if(vis!==null && o.dead>=0 && k>0.5 && o.swim==null){','if(vis!==null && o.dead>=0 && k>0.5 && o.swim==null && !((o.hy||0)<-6)){')
R('  function tickCactus(t, dt){\n',open(CT+'sand_draw.js').read()+'  function tickCactus(t, dt){\n    try{ sandDraw(t, Math.min(dt,0.05)); }catch(e){ window.__sdErr=String(e&&e.stack||e); }\n')
