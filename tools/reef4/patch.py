# (v1283) CORAL REEF remade (in the page's build, on the text s, after Night Pool and the critter rules)
RF='/home/claude/super-fungo/tools/reef4/'; import json as _j,os as _o,base64 as _b
_L=_j.load(open('/home/claude/work/rf/level.json'))
i=s.index('const LEVEL_REEF = ['); j=s.index('\n];',s.index('const LEVEL_REEF_BACK = ['))+3; s=s[:i]+'const LEVEL_REEF = '+_j.dumps(_L['rows'])+';\nconst REEF_MARKS = {eel:'+open('/home/claude/work/rf/eel.json').read()+',clown:'+open('/home/claude/work/rf/clown.json').read()+'};\nconst REEF_PARAMS = '+_j.dumps(_L['par'],separators=(',',':'))+';'+s[j:]
R('{ name:"Coral Reef", rows:LEVEL_REEF, back:LEVEL_REEF_BACK, backD:12, sky:false, beach:true, theme:"reef", gr:36,','{ name:"Coral Reef", rows:LEVEL_REEF, sky:false, theme:"reef", gr:%d,'%_L['par']['GR'])
i=s.index('  function buildReef(){'); j=s.index('  function cloudTex(kind){'); tail=s[i:j]; k=tail.rfind('\n  /* '); keep=tail[k+1:] if k>0 and len(tail)-k<1500 and tail[k:].count('\n')<14 else ''; s=s[:i]+keep+s[j:]; i=s.index('  function buildCactus(){'); s=s[:i]+open(RF+'rf.js').read()+open(RF+'build.js').read()+s[i:]
k=s.index('/* OASIS_END */')+len('/* OASIS_END */\n'); s=s[:k]+open(RF+'game.js').read()+s[k:]
OLD=["rf3_reef","rf3_cave","rf3_treasure","rf2_props","rf2_fish"]
for n in OLD:
    i=s.index('const NMS=['); j=s.index('];',i); s=s[:i]+s[i:j].replace('"%s",'%n,'')+s[j:]
R('reef:["rf3_reef","rf3_fish","rf3_cave","rf3_treasure","rf2_props","rf2_fish","rf2_crust"]','reef:["rf_set","rf_big","rf3_fish"]')
R('const NMS=["np_set"','const NMS=["rf_set","rf_big","np_set"'); R('"models/np_set","models/po_set"','"models/rf_set","models/rf_big","models/np_set","models/po_set"'); R('window.__LAZY={ nightpool:','window.__LAZY={ reef:["data_rf.js?v=1283"], nightpool:')
R('LEVELS[levelIdx].theme==="nightpool") && window.ZFGR','LEVELS[levelIdx].theme==="nightpool") && window.ZFGR')
import re as _re; i=s.index('    if(t==="reef") return {'); j=s.index('};',i)+2; s=s[:i]+'''    if(t==="reef") return {   /* (v1283) bright morning water */
      fogLo:[0.03,0.22,0.38], fogHi:[0.24,0.66,0.78], skyLo:[0.14,0.50,0.66], skyHi:[0.46,0.88,0.94], sun:[0.98,0.96,0.80], sky:[0.42,0.70,0.84], skyL:[0.34,0.44,0.50], cloud:[1,1,1], sunD:[-0.32,0.78,0.54], rim:[0.45,0.90,1.0,0.55] };'''+s[j:]
if _o.path.exists(RF+'card.jpg'):
    c='data:image/jpeg;base64,'+_b.b64encode(open(RF+'card.jpg','rb').read()).decode(); i=s.index('const PORTAL_CARDS = {'); m=_re.search(r'"Coral Reef":"data:image/[^"]+"',s[i:])
    s=s[:i+m.start()]+'"Coral Reef":"'+c+'"'+s[i+m.end():] if m else s.replace('const PORTAL_CARDS = {','const PORTAL_CARDS = {"Coral Reef":"'+c+'",',1)
s=s.replace('v1282 · night pool','v1283 · coral reef')
R('    if(THEME()==="reef") buildReef();','    if(THEME()==="reef"){ try{ buildReef(); }catch(e){ window.__rfErr=String(e && e.stack || e); console.error("reef "+window.__rfErr); } }')
