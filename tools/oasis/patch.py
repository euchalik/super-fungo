# (v1279) PALM OASIS: a new level (run in the page's build, on the text s, after the cactus and before the rename)
PO='/home/claude/super-fungo/tools/oasis/'; import json as _j,re as _r,os as _o
_L=_j.load(open('/home/claude/work/po/level.json')); _m=open('/home/claude/work/po/marks.json').read()
R('const LEVEL_CAROUSEL = [','const LEVEL_OASIS = '+_j.dumps(_L['rows'])+';\nconst OASIS_PARAMS = '+_j.dumps(_L['par'],separators=(',',':'))+';\nconst LEVEL_CAROUSEL = [')
R('  { name:"Carousel", rows:LEVEL_CAROUSEL,','  { name:"Palm Oasis", rows:LEVEL_OASIS, sky:false, portalShare:0.5, theme:"oasis", gr:%d, jx:999, canopy:12, three:true, clay:true },\n  { name:"Carousel", rows:LEVEL_CAROUSEL,'%_L['par']['GR'])
i=s.index('    if(typeof HB_MESH!=="undefined" && FLOWERS.length){'); j=s.index('\n  }\n',i); _hb=s[i:j]
i=s.index('  function buildCactus(){'); s=s[:i]+open(PO+'po.js').read()+'  function hbirds(FLOWERS, cl){\n'+_hb+'\n  }\n'+open(PO+'build.js').read().replace('/*MARKS*/',_m)+s[i:]
R('    else if(THEME()==="cactus") buildCactus();','    else if(THEME()==="cactus") buildCactus();\n    else if(THEME()==="oasis"){ try{ buildOasis(); }catch(e){ window.__poErr=String(e && e.stack || e); console.error(e); } }')
R('TH.cac=null; TH.b2=null;','TH.cac=null; TH.oas=null; TH.ctGR=0; TH.b2=null;'); R('    if(TH.cac) tickCactus(t, dt);\n','    if(TH.cac) tickCactus(t, dt);\n    if(TH.oas) tickOasis(t, dt);\n')
R('c.position.set(n==="mound" ? 30 : n==="crater" ? 36 : 42, 44, 0);','c.position.set(n==="mound" ? 30 : n==="crater" ? 36 : 42, TH.ctGR||44, 0);'); R('if(THEME()==="cactus" && TH.cac && pl===0','if((THEME()==="cactus" || THEME()==="oasis") && TH.cac && pl===0')
R('/* OASIS_HOOK */','') if '/* OASIS_HOOK */' in s else None
k=[m.start() for m in _r.finditer(r'\n\{ const _tick=themedTick;',s)][-1]; s=s[:k+1]+open(PO+'game.js').read()+s[k+1:]
R('ED=VC.dist+CAMOFF.dist;','ED=VC.dist+CAMOFF.dist+(typeof OAS!=="undefined" && OAS.on ? 0 : 0);'); R('EP=VC.pitch+CAMOFF.pitch+17*(window.__lakeK||0)','EP=VC.pitch+CAMOFF.pitch+17*(window.__lakeK||0)+(typeof OAS!=="undefined" && OAS.on ? OAS.pitch : 0)')
R('    if(!FEAST.on || player.plane!==0 || !player.grounded || player.vy<0','    if(!(FEAST.on || (typeof OAS!=="undefined" && OAS.on)) || player.plane!==0 || !player.grounded || player.vy<0')   # one-tile steps he takes in his stride
R('inVase = LEVELS[levelIdx] && LEVELS[levelIdx].theme==="vase" && window.ZFGR','inVase = LEVELS[levelIdx] && (LEVELS[levelIdx].theme==="vase" || LEVELS[levelIdx].theme==="oasis") && window.ZFGR'); R('SPL.veil && !(window.VASE_WATER && VASE_WATER.wade===0);','SPL.veil && !(LEVELS[levelIdx].theme==="vase" && window.VASE_WATER && VASE_WATER.wade===0);')
# files
R('const NMS=["ct_set"','const NMS=["po_set","ct_set"'); R('  const GROUPS={ cactus:','  const GROUPS={ oasis:["po_set","bd_ant","bd_turtle","bd_bubble"], cactus:'); R('GZ=new Set(["models/ct_set"','GZ=new Set(["models/po_set","models/ct_set"'); R('window.__LAZY={ cactus:','window.__LAZY={ oasis:["data_po.js?v=1279"], cactus:')
# sound: his song on nylon and marimba over an upright bass, slow; the stream always there
R('  if(t==="cactus") return "cactus";','  if(t==="cactus") return "cactus";\n  if(t==="oasis") return "oasis";')
R('  cactus:  { bpm:136,','  oasis:   { bpm:118, tr:-3, swing:0.12, lead:{i:"nylon",g:0.95,o:0}, mid:{i:"marimba",g:0.62}, bass:{i:"upright",g:0.40}, pad:0.22, padCut:900,\n             kit:{K:"conga",H:"shaker",S:"wood",g:1.1}, rev:0.34, revT:2.8, echo:0.16, ding:"marimba" },\n  cactus:  { bpm:136,'); R('cactus:1.26, dish:0.88','cactus:1.26, oasis:1.30, dish:0.88')
R('  cactus:  { beds:[{f:600,','  oasis:   { beds:[{f:950,type:"bandpass",q:0.5,g:0.040,sweep:0.10,swell:0.05},{f:2600,type:"bandpass",q:0.7,g:0.018,sweep:0.14,swell:0.08}],  ev:{bird:[2.2,6.5], frog:[5,13], drip:[1.5,5], cricket:[4,11]} },\n  cactus:  { beds:[{f:600,'); R('cactus:"sand", dish:"ceramic"','cactus:"sand", oasis:"sand", dish:"ceramic"')
R('  "Carousel":{ feel:"waltz", bpm:126 },','  "Palm Oasis":{ feel:"bossa", bpm:112 },\n  "Carousel":{ feel:"waltz", bpm:126 },')
# the menu, his colors here and Hood's
R('const LV_EMOJI={ ','const LV_EMOJI={ "Palm Oasis":"\\u{1F334}", '); R('const MENU_FIRST=["Practice Path",','const MENU_FIRST=["Practice Path","Palm Oasis",')
R('    "Carousel":L_(0,1,"#ffd66a"','    "Palm Oasis":L_(0,1,"#ffe14d",[0.05,"#f4fff2"],[0.5,"#2fd3d6"],[0.95,"#2456d6"]),   /* (v1279) pool blue: he stands out on straw and red rock */\n    "Carousel":L_(0,1,"#ffd66a"')
R('    "Carousel":{v:2,on:1,dir:0,soft:1,stops:[[0.18,','    "Palm Oasis":{v:2,on:1,dir:0,soft:1,stops:[[0.18,"#ffd24a"],[0.42,"#5fe0d0"],[0.62,"#1f9fd0"],[0.82,"#1c3f9c"]]},\n    "Carousel":{v:2,on:1,dir:0,soft:1,stops:[[0.18,'); R('cactus:[48,16,30],beach2','cactus:[48,16,30],oasis:[20,22,12],beach2')
i=s.index('    if(t==="cactus") return {   /* (v1275)'); s=s[:i]+'''    if(t==="oasis") return {   /* (v1279) the canyon: a low warm sun through the palms, blue sky, water light from below */
      fogLo:[0.62,0.62,0.50], fogHi:[0.70,0.80,0.90], skyLo:[0.80,0.84,0.88], skyHi:[0.30,0.48,0.80], sun:[1.08,0.95,0.74], sky:[0.58,0.72,0.86], skyL:[0.56,0.56,0.44], cloud:[0.95,0.95,0.96], sunD:[-0.60,0.655,0.46], rim:[1.0,0.92,0.74,0.36] };
'''+s[i:]
# the crew: ants in the sand and in the grove, the turtle on the bank, frogs in the water; the snails, frogs, hedgehogs and zats place themselves
R('const ANTX_AT={ ','const ANTX_AT={ oasis:[ [20.5,45,{k:"dig"},2], [53.5,46,{k:"dig",late:1},2.5], [80.5,51,{k:"kick",ball:"seed"}], [165.5,47,{k:"nap"},1.6] ], ')
R('  const G=grids[0]; if(!G || !G.length) return; const Hh=G.length, Ww=G[0].length, sx=','''  if(th==="oasis"){ const g=L.gr; for(const [x,u,d] of [[91.2,0,1],[111.4,0,-1],[129.2,4,1],[148,4,-1]]){ const e={ x:x*TILE-13, y:(g-u)*TILE-14, w:20, h:22, vx:42*d, dead:0, plane:0, bd:"frog" }; bdSize(e); e.y=(g-u)*TILE+4-e.h+TILE*0.4; enemies.push(e); }
    if(window.__charId!=="turtle") enemies.push({ x:154.6*TILE-15, y:(g-5)*TILE-46, w:30, h:46, vx:0, dead:0, plane:0, bd:"turtle", duo:1, friend:1, rwD:0.9 }); }
  const G=grids[0]; if(!G || !G.length) return; const Hh=G.length, Ww=G[0].length, sx=''')
if _o.path.exists(PO+'card.jpg'): import base64 as _b; R('const PORTAL_CARDS = {','const PORTAL_CARDS = {"Palm Oasis":"data:image/jpeg;base64,'+_b.b64encode(open(PO+'card.jpg','rb').read()).decode()+'",')
s=s.replace('v1278 · models','v1279 · oasis')
