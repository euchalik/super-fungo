# (v1272) Bouquet: his kitchen, the table and the dinner rebuilt; the ants move in (run from tools/market3/patch.py, on the page text s)
F2='/home/claude/super-fungo/tools/feast2/'
_n=['bq3_kitchen','bq3_top','bq3_table','bq3_rolls','bq3_cran','bq3_cran2','bq3_mash','bq3_gravy','bq3_ladle','bq3_turkey','bq3_candle','bq3_plates','bq3_center','bq3_props']; _o=["tg_mash","tg_rolls","tg_gravy","tg_turkey","tg_cran","tg_candle","tg_plates","tg_center","tg_ladle","tg_setting"]; q_=lambda l,p='':','.join('"%s%s"'%(p,x) for x in l)
R('vase:["bq_lib","bq_room","bq_stems","pie",'+q_(_o)+']','vase:["bq_lib","bq_room","bq_stems","pie","bd_ant","mk3_items","mk3_bits",'+q_(_n)+']')
i=s.index('const NMS=['); j=s.index(']',i); l=s[i:j]
for k in _o: l=l.replace('"%s",'%k,'').replace(',"%s"'%k,'')
s=s[:i]+l.replace('const NMS=[','const NMS=['+q_(_n)+',')+s[j:]
i=s.index('GZ=new Set(['); j=s.index(']',i); l=s[i:j]
for k in _o: l=l.replace('"models/%s",'%k,'').replace(',"models/%s"'%k,'')
s=s[:i]+l.replace('GZ=new Set([','GZ=new Set(['+q_(_n,'models/')+',')+s[j:]
R('window.__LAZY={ market:','window.__LAZY={ vase:["data_bq3.js?v=1272"], market:')
i=s.index('const FEAST_PARAMS = {'); a=s.index('"models":[',i); b=s.index(']',a)+1; s=s[:a]+'"models":[]'+s[b:]
R('  function buildFeast(){\n',open(F2+'bq3.js').read()+'  function buildFeast(){\n')
# the dishes in place of the old ones
R('    const T={ G, FU, mats:MATS, steam:[], flameSp:[] };\n','''    const T={ G, FU, mats:MATS, steam:[], flameSp:[] }; T.n3={}; for(const n of ["kitchen","top","table","rolls","cran","cran2","mash","gravy","ladle","turkey","candle","plates","center"]) T.n3[n]=bq3Put(n, n==="rolls" ? "roll" : n==="cran"||n==="cran2" ? "jelly" : null);
''')
R('if(k.indexOf("tg_gravy|")===0 && k!=="tg_gravy|gravy_x")','if(0)')
R('    if(F.jellies && F.jellies.length) sq("tg_cran|jelly", F.jellies);\n    if(F.rolls && F.rolls.length) sq("tg_rolls|roll", F.rolls);\n','''    for(const [n,k] of [["cran","jelly"],["cran2","jelly"],["rolls","roll"]]) if(T.n3[n]) T.mats[n]=T.n3[n].own[k];
    if(F.jellies && F.jellies.length){ sq("cran", [F.jellies[0]]); if(F.jellies[1]) sq("cran2", [F.jellies[1]]); } if(F.rolls && F.rolls.length) sq("rolls", F.rolls);
    if(BQ3.U) (F.flames||[]).slice(0,5).forEach((f,i)=>BQ3.U.flm.value[i].set(f.x*TL, -(f.row-0.9-0.6*f.flare)*TL, 0.3*TL, 0.10*Math.sin(t*17+i*2)*Math.sin(t*7.3+i)+0.10+1.1*f.flare));
''')
R('const d=F.dug||[], n=Math.min(160, d.length), A=T.FU.dig.value;','const d=F.dug||[], n=Math.min(160, d.length), A=BQ3.U ? BQ3.U.dig.value : T.FU.dig.value;')
R('for(const k in T.mats) if(k.indexOf("tg_mash|")===0) T.mats[k].uniforms.uDigN.value=n;','if(T.n3.mash) for(const k in T.n3.mash.own) if(k==="mash"||k==="herb"||k==="butter"||k==="melt") T.n3.mash.own[k].uniforms.uDigN.value=n;')
# no more colored sheet over the whole picture
i=s.index('    { let G=T.grade; const cv=renderer && renderer.domElement;'); j=s.index('    /* the candles: flicker and flare, light the food (and him) */',i); s=s[:i]+s[j:]
# the old flat backdrop and the old table are gone
R('      const mesh=Bc.mesh(m); mesh.renderOrder=-5; mesh.userData.noGround=true;\n    }\n\n    /* ---------- LIVE BITS','      const mesh=Bc.mesh(m); mesh.renderOrder=-5; mesh.userData.noGround=true; mesh.visible=!(window.__models||{}).bq3_kitchen;\n    }\n\n    /* ---------- LIVE BITS')
R('const mm=Bm.mesh(m); mm.userData.noGround=true; }\n    function PUMP_X()','const mm=Bm.mesh(m); mm.userData.noGround=true; mm.visible=!(window.__models||{}).bq3_top; }\n    function PUMP_X()')
# the ants
R('/* DUO_END */',open(F2+'antx.js').read()+'/* DUO_END */')
R('function antTick(e, dt){ if(e.th){ tossTick(e, dt); return; }','function antTick(e, dt){ if(e.th){ tossTick(e, dt); return; } if(e.ax){ antxTick(e, dt); return; }')
R('if(e.ds==="dazed" || e.ds==="pant" || e.ds==="laugh") return true;','if(e.ds==="dazed" || e.ds==="pant" || e.ds==="laugh" || e.ax) return true;')
R('try{ tossPlace(); }catch(e){','try{ antxPlace(); }catch(e){ window.__axErr=String(e&&e.stack||e); } try{ tossPlace(); }catch(e){')
R('else if(o.ds==="run"){ cl="run"; a.ct=','else if(o.ds==="carry"){ cl="carry"; a.ct=(a.ct||0)+dt*(0.25+Math.abs(o.vx||0)/62); tm=a.ct; }\n    else if(o.ds==="run"){ cl="run"; a.ct=')
R('o.ds==="side" || o.ds==="miss"){ cl=o.ds;','o.ds==="side" || o.ds==="miss" || o.ds==="stomp" || o.ds==="kick"){ cl=o.ds;')
R('(o.ds==="laugh" || o.ds==="dazed" || o.ds==="idle") ?','(o.ds==="laugh" || o.ds==="dazed" || o.ds==="idle" || o.ds==="nap" || o.ds==="stomp" || o.ds==="hold") ?')
R('  function buildFeast(){\n',open(F2+'antx_draw.js').read()+'  function buildFeast(){\n')
R('    try{ tickFeast(t, dt); }catch(e)','    try{ antxDraw(t, dt); }catch(e){ if(!window.__axD){ window.__axD=String(e&&e.stack||e); console.log(window.__axD); } }\n    try{ tickFeast(t, dt); }catch(e)')
exec(open(F2+'patch_light.py').read())
s=s.replace('v1271 · models','v1272 · models')

# the portal picture
import re as _re, base64 as _b; s,_n=_re.subn(r'("Bouquet":"data:image/jpeg;base64,)[^"]+"',lambda m:m[1]+_b.b64encode(open('/home/claude/work/fe/card.jpg','rb').read()).decode()+'"',s); assert _n==1

exec(open('/home/claude/super-fungo/tools/plant4/patch.py').read())
