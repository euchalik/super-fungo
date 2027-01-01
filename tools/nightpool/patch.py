# (v1280) NIGHT POOL: a new level (in the page's build, on the text s, after the oasis and before the rename)
NP='/home/claude/super-fungo/tools/nightpool/'; import json as _j,re as _r,os as _o,base64 as _b
_L=_j.load(open('/home/claude/work/np/level.json'))
R('const LEVEL_CAROUSEL = [','const LEVEL_NIGHT = '+_j.dumps(_L['rows'])+';\nconst NIGHT_PARAMS = '+_j.dumps(_L['par'],separators=(',',':'))+';\nconst LEVEL_CAROUSEL = [')
R('  { name:"Palm Oasis", rows:LEVEL_OASIS,','  { name:"Night Pool", rows:LEVEL_NIGHT, sky:false, portalShare:0.5, theme:"nightpool", gr:%d, jx:999, canopy:12, three:true, clay:true },\n  { name:"Palm Oasis", rows:LEVEL_OASIS,'%_L['par']['GR'])
i=s.index('  function buildCactus(){'); s=s[:i]+open(NP+'np.js').read()+open(NP+'build.js').read()+s[i:]
R('    else if(THEME()==="oasis"){ try{','    else if(THEME()==="nightpool"){ try{ buildNightPool(); }catch(e){ window.__npErr=String(e && e.stack || e); console.error(e); } }\n    else if(THEME()==="oasis"){ try{')
R('TH.cac=null; TH.oas=null;','TH.cac=null; TH.oas=null; TH.np=null;'); R('    if(TH.oas) tickOasis(t, dt);\n','    if(TH.oas) tickOasis(t, dt);\n    if(TH.np) tickNightPool(t, dt);\n')
k=s.index('/* OASIS_END */')+len('/* OASIS_END */\n'); s=s[:k]+open(NP+'game.js').read()+s[k:]
R('(typeof OAS!=="undefined" && OAS.on ? OAS.pitch : 0)','(typeof OAS!=="undefined" && OAS.on ? OAS.pitch : typeof NPL!=="undefined" && NPL.on ? NPL.pitch : 0)')
R('(typeof OAS!=="undefined" && OAS.on)) || player.plane!==0','(typeof OAS!=="undefined" && (OAS.on || NPL.on))) || player.plane!==0')
R('const NIGHT_PARAMS = ','const NP_MARKS = '+open('/home/claude/work/np/marks.json').read()+';\nconst NIGHT_PARAMS = ')
R('LEVELS[levelIdx].theme==="oasis") && window.ZFGR','LEVELS[levelIdx].theme==="oasis" || LEVELS[levelIdx].theme==="nightpool") && window.ZFGR')
# files
R('const NMS=["po_set"','const NMS=["np_set","po_set"'); R('  const GROUPS={ oasis:','  const GROUPS={ nightpool:["np_set","bd_ant","bd_turtle","bd_bubble"], oasis:'); R('GZ=new Set(["models/po_set"','GZ=new Set(["models/np_set","models/po_set"') if 'GZ=new Set(["models/po_set"' in s else R('"models/po_set",','"models/np_set","models/po_set",'); R('window.__LAZY={ oasis:','window.__LAZY={ nightpool:["data_np.js?v=1281"], oasis:')
# sound: his song slow and late, on vibes and nylon; crickets, the spill
R('  if(t==="oasis") return "oasis";','  if(t==="oasis") return "oasis";\n  if(t==="nightpool") return "nightpool";')
R('  oasis:   { bpm:118,','  nightpool:{ bpm:104, tr:-5, swing:0.20, lead:{i:"kalimba",g:0.95,o:0}, mid:{i:"epiano",g:0.50}, bass:{i:"upright",g:0.44}, pad:0.26, padCut:800,\n             kit:{K:"conga",H:"shaker",S:"wood",g:0.95}, rev:0.42, revT:3.2, echo:0.22, ding:"marimba" },\n  oasis:   { bpm:118,'); R('oasis:1.30, dish:0.88','oasis:1.30, nightpool:1.28, dish:0.88')
R('  oasis:   { beds:[','  nightpool:{ beds:[{f:1500,type:"bandpass",q:0.6,g:0.022,sweep:0.06,swell:0.05},{f:420,g:0.030,color:"brown",swell:0.02}],  ev:{cricket:[0.8,2.6], drip:[2,6], frog:[9,22]} },\n  oasis:   { beds:['); R('oasis:"sand", dish:"ceramic"','oasis:"sand", nightpool:"ceramic", dish:"ceramic"')
R('  "Palm Oasis":{ feel:"bossa", bpm:112 },','  "Night Pool":{ feel:"bossa", bpm:100 },\n  "Palm Oasis":{ feel:"bossa", bpm:112 },')
# the menu, his colors here and Hood's
R('const LV_EMOJI={ ','const LV_EMOJI={ "Night Pool":"\\u{1F9A9}", '); R('const MENU_FIRST=["Practice Path",','const MENU_FIRST=["Practice Path","Night Pool",')
R('    "Palm Oasis":L_(0,1,','    "Night Pool":L_(0,1,"#5ff0d6",[0.05,"#fff1c4"],[0.45,"#ffb52e"],[0.95,"#ff4a86"]),   /* (v1280) cream, mango and hot pink: warm against the mint water and the violet evening */\n    "Palm Oasis":L_(0,1,')
R('    "Palm Oasis":{v:2,on:1,','    "Night Pool":{v:2,on:1,dir:0,soft:1,stops:[[0.18,"#ffe08a"],[0.42,"#ff8f5c"],[0.62,"#ea4a92"],[0.82,"#6a34b8"]]},\n    "Palm Oasis":{v:2,on:1,')
R('oasis:[20,22,12],','oasis:[20,22,12],nightpool:[10,8,18],')
R('    if(t==="oasis") return {','''    if(t==="nightpool") return {   /* (v1280) after sunset: violet sky, a warm porch lamp from the left, the pool from below (moved by the level) */
      fogLo:[0.16,0.13,0.24], fogHi:[0.24,0.20,0.34], skyLo:[0.40,0.32,0.50], skyHi:[0.12,0.10,0.22], sun:[0.82,0.66,0.56], sky:[0.50,0.44,0.74], skyL:[0.34,0.28,0.44], cloud:[0.5,0.44,0.62], sunD:[-0.45,0.62,0.62], rim:[0.62,0.56,1.0,0.50] };
    if(t==="oasis") return {''')
R('const ANTX_AT={ ','const ANTX_AT={ nightpool:[ [41,46,{k:"nap"},2], [84,50,{k:"stomp"}], [200.5,50,{k:"kick",ball:"berry"}], [209,47,{k:"nap"},1.2] ], ')
R('  if(th==="oasis"){ const g=L.gr;','  if(th==="nightpool"){ const g=L.gr; if(window.__charId!=="turtle") enemies.push({ x:8.8*TILE-15, y:g*TILE-46, w:30, h:46, vx:0, dead:0, plane:0, bd:"turtle", duo:1, friend:1, rwD:0.9 }); }\n  if(th==="oasis"){ const g=L.gr;')
if _o.path.exists(NP+'card.jpg'): R('const PORTAL_CARDS = {','const PORTAL_CARDS = {"Night Pool":"data:image/jpeg;base64,'+_b.b64encode(open(NP+'card.jpg','rb').read()).decode()+'",')
s=s.replace('v1279 · oasis','v1281 · night pool')
