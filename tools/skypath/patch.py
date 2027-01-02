# (v1291) THE PRACTICE PATH in the clouds (in the page's build, on the text s, after the string lights)
PF='/home/claude/super-fungo/tools/skypath/'; import json as _j,os as _o,base64 as _b,re as _re
s=s.replace('v1287 · string lights','v1291 · in the clouds')
_i=s.index('  function buildPractice(){'); _A=lambda a:s.index(a,_i)
_p=_A('    /* ---------- THE SKY: deep blue overhead'); _q=_A('    /* ---------- THE BLUE SPIRAL'); s=s[:_p]+open(PF+'sky.js').read()+s[_q:]
_p=_A('    /* ---------- THE FLOATS: a round'); _q=_A('    window.__pracT=T;'); s=s[:_p]+open(PF+'floats.js').read()+s[_q:]
_p=s.index('  const PRAC_LOOK={'); _q=s.index('  const pracMix=',_p); s=s[:_p]+'''  const PRAC_LOOK={   /* his evening: [gold, low on the path; blue, up in the sky] */
    fogLo:[[0.80,0.70,0.62],[0.66,0.64,0.74]], fogHi:[[0.74,0.70,0.68],[0.50,0.56,0.72]],
    sun:[[1.34,0.98,0.64],[1.14,0.84,0.72]], sky:[[0.66,0.64,0.74],[0.52,0.58,0.88]], skyL:[[0.92,0.74,0.62],[0.70,0.62,0.72]],
    rim:[[1.0,0.78,0.42,0.62],[1.0,0.76,0.56,0.55]],
    cLit:[[1.06,0.74,0.45],[1.00,0.72,0.58]], cSh:[[0.50,0.445,0.475],[0.400,0.420,0.560]], cEdge:[[1.00,0.72,0.32],[1.00,0.70,0.44]], cMist:[[0.70,0.615,0.575],[0.545,0.545,0.650]] };
'''+s[_q:]
# the rain pool mirrors the evening
_w=_A('    /* ---------- THE WATER: the tub'); 
def W(a,b):
    global s
    i=s.index(a,_w); assert i<_w+9000,a; s=s[:i]+b+s[i+len(a):]
W('vec3 env=mix(vec3(1.0,0.70,0.56), vec3(0.24,0.36,0.78), smoothstep(-0.05,0.55,R.y));','vec3 env=mix(vec3(1.0,0.78,0.48), vec3(0.50,0.60,0.80), smoothstep(0.0,0.50,R.y));')
W('mix(vec3(0.22,0.38,0.70), env, clamp(0.22+0.7*fr,0.0,1.0))','mix(vec3(0.30,0.47,0.62), env, clamp(0.34+0.7*fr,0.0,1.0))')
W('vec3(0.50,0.40,0.46), smoothstep(0.80,0.97,vRho)*0.45)','vec3(0.86,0.76,0.74), smoothstep(0.80,0.97,vRho)*0.5)')
R("    if(CS.dome) CS.dome.visible=false;\n    /* a fall into the river",open(PF+'tick.js').read()+"    if(CS.dome) CS.dome.visible=false;\n    /* a fall into the river")
R('"Push up on the vine to climb" : "Swipe up on the vine to climb"','"Push up on the kite tail to climb" : "Swipe up on the kite tail to climb"')
R('to lasso the branch, "+pracBtn("jump")','to lasso the balloon, "+pracBtn("jump")'); R('swipe again to lasso the branch, tap','swipe again to lasso the balloon, tap')
R('practice:["bd_turtle","bd_ant","frog","sp_rocks","sp_props","sp_land","sp_clouds","sp_fly"]','practice:["bd_turtle","bd_ant","frog","sk_set"]')
R('const NMS=["sl_trees",','const NMS=["sk_set","sl_trees",')
R('GZ=new Set(["models/sl_trees"','GZ=new Set(["models/sk_set","models/sl_trees"')
R('window.__LAZY={ ','window.__LAZY={ practice:["data_sk.js?v=1291"], ')
R('else if(THEME()==="practice") buildPractice();','else if(THEME()==="practice"){ try{ buildPractice(); }catch(e){ window.__prErr=String(e && e.stack || e); console.error(e); } }')
for _n in("sp_rocks","sp_props","sp_land","sp_clouds","sp_fly"):
    i=s.index('const NMS=['); j=s.index(']',i); s=s[:i]+s[i:j].replace('"'+_n+'",','').replace(',"'+_n+'"','')+s[j:]
if _o.path.exists(PF+'card.jpg'):
    c='data:image/jpeg;base64,'+_b.b64encode(open(PF+'card.jpg','rb').read()).decode(); i=s.index('const PORTAL_CARDS = {'); m=_re.search(r'"Practice Path":"data:image/[^"]+"',s[i:])
    s=s[:i+m.start()]+'"Practice Path":"'+c+'"'+s[i+m.end():] if m else s.replace('const PORTAL_CARDS = {','const PORTAL_CARDS = {"Practice Path":"'+c+'",',1)
