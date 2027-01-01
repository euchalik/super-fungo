# (v1288) THE PRACTICE PATH's country remade (in the page's build, on the text s, after the string lights)
PF='/home/claude/super-fungo/tools/practice/'; import json as _j,os as _o,base64 as _b,re as _re
s=s.replace('v1287 · string lights','v1290 · river of light')
_i=s.index('  function buildPractice(){'); _A=lambda a:s.index(a,_i)
_p=_A('    /* ---------- THE STONES he walks'); _q=_A('    /* ---------- THE BLUE SPIRAL'); s=s[:_p]+open(PF+'pr.js').read()+s[_q:]
_p=_A('    /* ---------- THE FLOATS: a round'); _q=_A('    window.__pracT=T;'); s=s[:_p]+open(PF+'pr2.js').read()+open(PF+'fly.js').read()+s[_q:]
R('q.g.position.y=(q.u0 - k*(q.h+0.4))*TL; q.g.visible = k<0.995; });','q.g.position.y=(q.u0 - k*(q.h+0.4))*TL; q.g.visible = k<0.995; if(q.gl){ const d=Math.abs((player.x+player.w/2)/TILE-q.c-0.5), w=Math.max(0,1-Math.max(0,d-3)/5)*(k>0?1.5:0.8); q.gl.value+=(w-q.gl.value)*Math.min(1,dt*3); } }); if(T.duskU) T.duskU.value=T.dusk; if(T.PRU){ const f=T.PRU.uFun.value, k=Math.min(1,dt*2.6), X=player.x+player.w/2, Y=-(player.y+player.h/2), Z=player.plane===1 ? -backD()*TL : 0; if(Math.abs(X-f.x)>400||Math.abs(Y-f.y)>400) f.set(X,Y,Z); else f.set(f.x+(X-f.x)*k,f.y+(Y-f.y)*k,f.z+(Z-f.z)*k); }')
R('practice:["bd_turtle","bd_ant","frog","sp_rocks","sp_props","sp_land","sp_clouds","sp_fly"]','practice:["bd_turtle","bd_ant","frog","pr_set"]')
R('const NMS=["sl_trees",','const NMS=["pr_set","sl_trees",')
R('GZ=new Set(["models/sl_trees"','GZ=new Set(["models/pr_set","models/sl_trees"')
R('window.__LAZY={ ','window.__LAZY={ practice:["data_pr.js?v=1290"], ')
R('else if(THEME()==="practice") buildPractice();','else if(THEME()==="practice"){ try{ buildPractice(); }catch(e){ window.__prErr=String(e && e.stack || e); console.error(e); } }')
for _n in("sp_rocks","sp_props","sp_land","sp_clouds","sp_fly"):
    i=s.index('const NMS=['); j=s.index(']',i); s=s[:i]+s[i:j].replace('"'+_n+'",','').replace(',"'+_n+'"','')+s[j:]
if _o.path.exists(PF+'card.jpg'):
    c='data:image/jpeg;base64,'+_b.b64encode(open(PF+'card.jpg','rb').read()).decode(); i=s.index('const PORTAL_CARDS = {'); m=_re.search(r'"Practice Path":"data:image/[^"]+"',s[i:])
    s=s[:i+m.start()]+'"Practice Path":"'+c+'"'+s[i+m.end():] if m else s.replace('const PORTAL_CARDS = {','const PORTAL_CARDS = {"Practice Path":"'+c+'",',1)
