# (v1286) CAROUSEL remade (in the page's build, on the text s, after the beach)
CF='/home/claude/super-fungo/tools/carousel/'; import json as _j,os as _o,base64 as _b,re as _re
_L=_j.load(open('/home/claude/work/cs/level.json' if _o.path.exists('/home/claude/work/cs/level.json') else CF+'level.json')); _j.dump(_L,open(CF+'level.json','w'))
s=s.replace('v1285 · beach','v1286 · carousel')
i=s.index('/* (v1079, Eric: "make it so that fungo is on the carousels") ON THE CAROUSEL'); j=s.index('/* in the creek: he comes back on the last snow he stood on */',i); s=s[:i]+s[j:]
i=s.index('const LEVEL_CAROUSEL = ['); j=s.index('];',i)+2; s=s[:i]+'const LEVEL_CAROUSEL = '+_j.dumps(_L['rows'])+';'+s[j:]
i=s.index('const CR_PARAMS = {'); j=s.index('};',i)+2; s=s[:i]+'const CR_PARAMS = '+_j.dumps(_L['par'],separators=(',',':'))+';'+s[j:]
R('{ name:"Carousel", rows:LEVEL_CAROUSEL, sky:false, portalShare:0.5, theme:"carousel", gr:34,','{ name:"Carousel", rows:LEVEL_CAROUSEL, backD:12, climbSide:true, sky:false, portalShare:0.5, theme:"carousel", gr:%d,'%_L['par']['GR'])
k=s.index('/* OASIS_END */')+len('/* OASIS_END */\n'); s=s[:k]+open(CF+'game.js').read()+s[k:]
i=s.index('     CAROUSEL (v1078/v1079, Eric, eight photos'); i=s.rindex('\n  /*',0,i)+1; j=s.index('  function buildSnow(){',i); tail=s[i:j]; m=tail.rfind('\n  /* '); q=tail.index('  function tickCarousel'); keep=tail[m+1:] if m>q else ''; s=s[:i]+open(CF+'build.js').read()+keep+s[j:]
i=s.index('      if(THEME()==="carousel" && window.__models && window.__models.cr_ball){'); j=s.index('      } else\n',i)+len('      } else\n'); s=s[:i]+s[j:]
R('  const ONDEMAND={ carousel:["cr_static","cr_spin","cr_animals"], ','  const ONDEMAND={ carousel:["cr_kit","cr_an"], ')
i=s.index('  const GROUPS={ '); i=s.index('carousel:[',i); j=s.index(']',i)+1; print('was',s[i:j]); s=s[:i]+'carousel:["cr_kit","cr_an","bd_ant"]'+s[j:]
R('window.__LAZY={ ','window.__LAZY={ carousel:["data_cr.js?v=1286"], ')
R('  if(th==="reef"){ window.__bdPlaced=0;','  if(th==="reef" || th==="carousel"){ window.__bdPlaced=0;')
R("THEME()==='carousel' ? 0xb4cbc7 :","THEME()==='carousel' ? 0x2a2018 :")
i=s.index('    if(t==="carousel") return {'); j=s.index('};',i)+2; s=s[:i]+'''    if(t==="carousel") return {   /* (v1286) in the old hall, late in the day: bulbs overhead, gold in the windows */
      fogLo:[0.30,0.20,0.13], fogHi:[0.34,0.26,0.18], skyLo:[0.30,0.24,0.18], skyHi:[0.30,0.30,0.27], sun:[1.16,1.00,0.78], sky:[0.56,0.54,0.52], skyL:[0.62,0.42,0.26], cloud:[1,1,1], sunD:[-0.34,0.76,0.56], rim:[1.0,0.80,0.48,0.40] };'''+s[j:]
if _o.path.exists(CF+'card.jpg'):
    c='data:image/jpeg;base64,'+_b.b64encode(open(CF+'card.jpg','rb').read()).decode(); i=s.index('const PORTAL_CARDS = {'); m=_re.search(r'"Carousel":"data:image/[^"]+"',s[i:])
    s=s[:i+m.start()]+'"Carousel":"'+c+'"'+s[i+m.end():] if m else s.replace('const PORTAL_CARDS = {','const PORTAL_CARDS = {"Carousel":"'+c+'",',1)
# the ants' loads where there is no dinner table (they were never drawn in Night Pool and Palm Oasis)
R('else if(!D.tpl)','else if(!D.tpl)') if False else None
_a='const k=m.userData.mat.split("__")[0].slice(3); (D.tpl[k]=D.tpl[k]||[]).push(m); }); }'
_i=s.index('  function antxDraw(t, dt){'); _j=s.index(_a,_i); _h=s[_i:_j]; assert _h.count('if(!g) return; D.tpl={};')==1
s=s[:_i]+_h.replace('const g=xmModel("bq3_props",','let fair=0, g=xmModel("bq3_props",').replace('if(!g) return; D.tpl={};','if(!g){ g=xmModel("ant_fair",{ default:lit({clay:1, vcol:true, sheen:0.55, gloss:0.7}) }); fair=1; } if(!g) return; D.tpl={};')+_a+s[_j+len(_a):]
for _n in ('carousel:["cr_kit","cr_an","bd_ant"','nightpool:["np_set","bd_ant"','oasis:["po_set","bd_ant"'): R(_n,_n+',"ant_fair"')
R('const NMS=["b4_kit",','const NMS=["ant_fair","b4_kit",')
R('GZ=new Set([','GZ=new Set(["models/cr_kit","models/cr_an","models/ant_fair",')
# each thing at its thrower's depth
R('-foot+(ANTX.HEAD+dip-(A.on ? 0.10 : 0)+0.04*Math.abs(w)+(A.load==="petal" ? 0.16 : 0))*TL, 0);','-foot+(ANTX.HEAD+dip-(A.on ? 0.10 : 0)+0.04*Math.abs(w)+(A.load==="petal" ? 0.16 : 0))*TL, -(e.rwD||0)*TL);')
R('0.15*TL); g.rotation.set(0,0.4,0.3);','(0.15-(e.rwD||0))*TL); g.rotation.set(0,0.4,0.3);'); R('0.35*TL); g.rotation.set(u*9,0,u*7);','(0.35-(e.rwD||0))*TL); g.rotation.set(u*9,0,u*7);'); R('b.k==="petal"||b.k==="roll" ? 0.3*TL : 0), 0.1*TL);','b.k==="petal"||b.k==="roll" ? 0.3*TL : 0), (0.1-((b.by&&b.by.rwD)||0)*Math.max(0,1-b.t*1.2))*TL);')
R('    if(TH.cr) tickCarousel(t, dt);','    if(TH.cr) tickCarousel(t, dt);\n    if(typeof ANTX!=="undefined" && /^(carousel|nightpool|oasis|cactus)$/.test(THEME()||"")) try{ antxDraw(t, dt); }catch(e){ if(!window.__axD){ window.__axD=String(e&&e.stack||e); console.error("ant loads "+window.__axD); } }')
