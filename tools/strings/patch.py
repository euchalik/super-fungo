# (v1287) STRING LIGHTS remade (in the page's build, on the text s, after the carousel)
SF='/home/claude/super-fungo/tools/strings/'; import json as _j,os as _o,base64 as _b,re as _re
s=s.replace('v1286 · carousel','v1287 · string lights')
i=s.index('const LIGHTS_PARAMS = ')+len('const LIGHTS_PARAMS = '); _P,_n=_j.JSONDecoder().raw_decode(s[i:]); _P['plugs']=[dict(row=60,ant=66.2,box=60.6,sd=1),dict(row=59,ant=132.3,box=127.2,sd=1),dict(row=64,ant=142.9,box=148.0,sd=-1)]; s=s[:i]+_j.dumps(_P,separators=(',',':'))+s[i+_n:]
k=s.index('/* CAROUSEL_END */')+len('/* CAROUSEL_END */\n'); s=s[:k]+open(SF+'game.js').read()+s[k:]
i=s.index('  function buildLights(){'); j=s.index('\n  /* =========================',s.index('  function tickLights(t, dt){',i)); _o0=s.index('  const LG_VS=`'); s=s[:i]+open(SF+'sl.js').read()+s[j+1:]
R('  const GROUPS={ ','  const GROUPS={ lights:["sl_trees","sl_kit","bd_ant"], ')
R('const NMS=["ant_fair",','const NMS=["sl_trees","sl_kit","ant_fair",')
R('GZ=new Set([','GZ=new Set(["models/sl_trees","models/sl_kit",')
R('window.__LAZY={ ','window.__LAZY={ lights:["data_sl.js?v=1287"], ')
R('  if(th==="reef" || th==="carousel"){','  if(th==="reef" || th==="carousel" || th==="lights"){')
R('/^(carousel|nightpool|oasis|cactus)$/','/^(carousel|nightpool|oasis|cactus|lights)$/')
R('if(!g){ g=xmModel("ant_fair",','if(!g && THEME()==="lights"){ const g0=xmModel("sl_kit", new Proxy({}, { get:(o,k)=>typeof k==="string" ? slMat(k) : undefined })); if(g0){ g={ children:g0.children.filter(m=>m.userData.mat.startsWith("ax_")) }; fair=1; } } if(!g){ g=xmModel("ant_fair",')
if _o.path.exists(SF+'card.jpg'):
    c='data:image/jpeg;base64,'+_b.b64encode(open(SF+'card.jpg','rb').read()).decode(); i=s.index('const PORTAL_CARDS = {'); m=_re.search(r'"String Lights":"data:image/[^"]+"',s[i:])
    s=s[:i+m.start()]+'"String Lights":"'+c+'"'+s[i+m.end():] if m else s.replace('const PORTAL_CARDS = {','const PORTAL_CARDS = {"String Lights":"'+c+'",',1)
