# (v1293) THE SAVANNA, a new level (run in the page's build, on the text s)
SV='/home/claude/super-fungo/tools/savanna/'; import json as _j,re as _r,os as _o,base64 as _b
_L=_j.load(open('/home/claude/work/sav/level.json')); _m=open('/home/claude/work/sav/marks.json').read(); _a=open('/home/claude/work/sav/anim.json').read()
R('const LEVEL_OASIS = ','const LEVEL_SAVANNA = '+_j.dumps(_L['rows'])+';\nconst SAVANNA_PARAMS = '+_j.dumps(_L['par'],separators=(',',':'))+';\nconst SAV_ANIM = '+_a+';\nconst LEVEL_OASIS = ')
R('  { name:"Palm Oasis", rows:LEVEL_OASIS,','  { name:"Savanna", rows:LEVEL_SAVANNA, sky:false, portalShare:0.45, theme:"savanna", gr:%d, jx:999, canopy:12, three:true, clay:true },\n  { name:"Palm Oasis", rows:LEVEL_OASIS,'%_L['par']['GR'])
i=s.index('  function buildOasis(){'); s=s[:i]+open(SV+'sv.js').read()+open(SV+'build.js').read().replace('/*MARKS*/',_m)+s[i:]
R('    else if(THEME()==="oasis"){ try{ buildOasis(); }','    else if(THEME()==="savanna"){ try{ buildSavanna(); }catch(e){ window.__svErr=String(e && e.stack || e); console.error(e); } }\n    else if(THEME()==="oasis"){ try{ buildOasis(); }')
R('TH.cac=null; TH.oas=null;','TH.cac=null; TH.oas=null; TH.sav=null;'); R('    if(TH.oas) tickOasis(t, dt);\n','    if(TH.oas) tickOasis(t, dt);\n    if(TH.sav){ try{ tickSavanna(t, dt); }catch(e){ window.__svErr=String(e && e.stack || e); } }\n')
i=s.index('/* OASIS_END */'); s=s[:i+len('/* OASIS_END */')]+'\n'+open(SV+'game.js').read()+s[i+len('/* OASIS_END */'):]
# the water's rules are the oasis's own
R('return !!(L && L.three && L.theme==="oasis") && typeof OASIS_PARAMS!=="undefined"; }','return !!(L && L.three && (L.theme==="oasis" || L.theme==="savanna")) && typeof OASIS_PARAMS!=="undefined"; }')
R('G=LEVELS[levelIdx].gr; for(const [a,b,u] of OASIS_PARAMS.pools)','G=LEVELS[levelIdx].gr; if(SAVY()){ const P=SAVANNA_PARAMS; return c>=P.pool[0] && c<P.pool[1]+1 ? { y:(G-P.wl)*TILE, bed:(G-P.tops[Math.max(0,Math.min(W-1,Math.floor(c)))])*TILE } : null; } for(const [a,b,u] of OASIS_PARAMS.pools)')
R('    OAS.buds=[[98,2.0]','    if(L && L.theme==="savanna" || SAVY()) return; OAS.buds=[[98,2.0]')
R('(typeof OAS!=="undefined" && OAS.on ? OAS.pitch :','(typeof SAV!=="undefined" && SAV.on ? SAV.pitch : typeof OAS!=="undefined" && OAS.on ? OAS.pitch :')
R('ED=VC.dist+CAMOFF.dist+(typeof OAS!=="undefined" && OAS.on ? 0 : 0);','ED=(VC.dist+CAMOFF.dist)*(1+(typeof SAV!=="undefined" && SAV.on ? SAV.dz : 0));')
R('|| LEVELS[levelIdx].theme==="oasis" || LEVELS[levelIdx].theme==="nightpool") && window.ZFGR','|| LEVELS[levelIdx].theme==="oasis" || LEVELS[levelIdx].theme==="savanna" || LEVELS[levelIdx].theme==="nightpool") && window.ZFGR')
_n='["sv_set","sv_lion","sv_zebra","sv_elephant"'
i=s.index('  const NMS=['); s=s[:i]+'  const NMS='+_n+','+s[i+len('  const NMS=['):]
R('  const GROUPS={ ','  const GROUPS={ savanna:'+_n+',"bd_turtle"], '); R('GZ=new Set([','GZ=new Set(["models/sv_set","models/sv_lion","models/sv_zebra","models/sv_elephant",'); R('window.__LAZY={ ','window.__LAZY={ savanna:["data_sv.js?v=1293"], ')
R('  if(t==="oasis") return "oasis";','  if(t==="oasis" || t==="savanna") return t;')
R('  oasis:   { bpm:118,','''  savanna: { bpm:126, tr:-2, swing:0.10, lead:{i:"marimba",g:1.0,o:0}, mid:{i:"nylon",g:0.55}, bass:{i:"upright",g:0.44}, pad:0.20, padCut:1000,
             kit:{K:"conga",H:"shaker",S:"wood",g:1.3}, rev:0.30, revT:2.4, echo:0.14, ding:"marimba" },
  oasis:   { bpm:118,'''); R('oasis:1.30, ','oasis:1.30, savanna:1.28, ')
R('  oasis:   { beds:[','  savanna: { beds:[{f:520,type:"bandpass",q:0.45,g:0.045,sweep:0.07,swell:0.07},{f:2400,type:"bandpass",q:0.6,g:0.020,sweep:0.10,swell:0.09}],  ev:{bird:[2.5,7], cricket:[1.2,4]} },\n  oasis:   { beds:['); R('oasis:"sand", ','oasis:"sand", savanna:"sand", ')
R('  "Palm Oasis":{ feel:"bossa", bpm:112 },','  "Savanna":{ feel:"shuffle", bpm:126 },\n  "Palm Oasis":{ feel:"bossa", bpm:112 },')
R('const LV_EMOJI={ ','const LV_EMOJI={ "Savanna":"\\u{1F981}", '); R('const MENU_FIRST=["Practice Path",','const MENU_FIRST=["Practice Path","Savanna",')
R('    "Palm Oasis":L_(0,1,','    "Savanna":L_(0,1,"#ff5a3c",[0.05,"#ffe9c8"],[0.5,"#ff4f2e"],[0.95,"#a3123f"]),   /* (v1293) hot coral to berry: he stands out on gold grass and striped hide */\n    "Palm Oasis":L_(0,1,')
R('    "Palm Oasis":{v:2,on:1,','    "Savanna":{v:2,on:1,dir:0,soft:1,stops:[[0.18,"#7a1fa0"],[0.42,"#c2318a"],[0.62,"#ff6a3d"],[0.82,"#ffc24a"]]},\n    "Palm Oasis":{v:2,on:1,'); R('oasis:[20,22,12],','oasis:[20,22,12],savanna:[26,16,8],')
i=s.index('    if(t==="oasis") return {   /* (v1279)'); s=s[:i]+'''    if(t==="savanna") return {   /* (v1293) late sun, low on the left, over gold grass */
      fogLo:[0.80,0.66,0.44], fogHi:[0.86,0.80,0.66], skyLo:[0.94,0.82,0.58], skyHi:[0.30,0.48,0.76], sun:[1.22,0.98,0.68], sky:[0.56,0.64,0.78], skyL:[0.70,0.54,0.34], cloud:[0.95,0.95,0.96], sunD:[-0.60,0.655,0.46], rim:[1.0,0.84,0.52,0.55] };
'''+s[i:]
if _o.path.exists(SV+'card.jpg'): R('const PORTAL_CARDS = {','const PORTAL_CARDS = {"Savanna":"data:image/jpeg;base64,'+_b.b64encode(open(SV+'card.jpg','rb').read()).decode()+'",')
s=s.replace('v1292 · in the clouds','v1293 · savanna')
