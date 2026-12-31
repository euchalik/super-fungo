# index.html = the frozen v1232 page + the Airplane level
import json,re,sys,os; sys.path.insert(0,'/home/claude/super-fungo/tools/plane'); import spec as S
D='/home/claude/super-fungo/tools/plane/'; s=open('/home/claude/work/idx_v1232.html').read(); L=json.load(open('/home/claude/work/pl/level.json'))
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rows=L['rows']; par=L['par']; surf=[]; x0=S.WTE
for x in range(x0,S.NAC['x1']+1):   # what he walks on out on the wing, in rows, column by column (nothing past the ends)
    c=x+.5; r=next((i for i in range(len(rows)) if rows[i][x]=='#'),None)
    if r is None: surf.append(None); continue
    ideal=None; t=S.wing_top(c)
    if t is not None:
        for (a,b,l) in S.SPOIL:
            if a<=c<=b: t+=l*(1-(c-a)/(b-a))
        ideal=t
    elif c<S.PYL[1]: k=(c-(S.WTE+S.WCH-2))/(S.PYL[1]-(S.WTE+S.WCH-2)); ideal=S.wing_top(S.WTE+S.WCH-2.5)*(1-k)+S.nac_top(S.PYL[1]+.5)*k
    else: ideal=S.nac_top(c)
    surf.append(round(S.GR-ideal,3) if ideal is not None else r)
gnd={}
for r_,q in json.load(open('/home/claude/work/pl/ground.json')).items():      # heights as offsets from the tile's top, gaps filled from beside them, eased
    v=q[1:]; z=S.GR-int(r_); ok=[i for i,a in enumerate(v) if a is not None]; v=[max(-.95,min(.8 if r_=='20' else .95 if int(r_)<=9 else .5 if S.GR-int(r_) in [q[2] for q in S.PERCH] else .3,v[min(ok,key=lambda o:abs(o-i))]-z)) for i in range(len(v))]; v=[(v[max(0,i-1)]+2*v[i]+v[min(len(v)-1,i+1)])/4 for i in range(len(v))]; gnd[r_]=[q[0]]+[round(a,2) for a in v]
par.update(surf=surf,sx0=x0,gnd=gnd); par.pop('wtop',None); par['cloth']=json.load(open('/home/claude/work/pl/cloth.json'));  NM='Airplane'
R('const LEVEL_CAROUSEL = [','const LEVEL_PLANE = '+json.dumps(rows)+';\nconst PLANE_PARAMS = '+json.dumps(par,separators=(',',':'))+';\nconst LEVEL_CAROUSEL = [')
R('  { name:"Carousel", rows:LEVEL_CAROUSEL,','  { name:"Airplane", climbSide:true, rows:LEVEL_PLANE, backD:12, sky:false, portalShare:0.5, theme:"plane", gr:%d, jx:999, canopy:12, three:true, clay:true },\n  { name:"Carousel", rows:LEVEL_CAROUSEL,'%S.GR)
R('"models/bth2_set","models/bd_bubble"','"models/pl_set","models/bth2_set","models/bd_bubble"'); R('const NMS=["bth2_set",','const NMS=["pl_set","bth2_set",'); R('  const GROUPS={ oak:','  const GROUPS={ plane:["pl_set"], oak:')
R('  if(t==="carousel") return "toy";','  if(t==="carousel") return "toy";\n  if(t==="plane") return "plane";   /* (v1238) the band of the call chime, and the sound of the flight itself */')
R('  function gndVis(pl, xs, surf){\n','  function gndVis(pl, xs, surf){\n    if(typeof PLN!=="undefined" && PLN.on && typeof plnVis==="function" && PLY()) return pl===0 ? plnVis(xs, surf) : null;   /* (v1238) */\n')
R('SHU.z.value = FT ? FT.z : (player.plane===1 ? backZ() : 0) + FNUDGE_Z;','SHU.z.value = FT ? FT.z : (typeof PLN!=="undefined" && PLN.on ? zNow() : player.plane===1 ? backZ() : 0) + FNUDGE_Z;   /* (v1240) */')
R('const settled = Math.abs(zNow() - (player.plane===1 ? backZ() : 0)) < 1;','const settled = (typeof PLN!=="undefined" && PLN.on) || Math.abs(zNow() - (player.plane===1 ? backZ() : 0)) < 1;   /* (v1249) in the plane he stands at many depths: always onto the measured surface */')
R('performance.now()-window.__zfFeet.t<200 &&','performance.now()-window.__zfFeet.t<600 &&')
exec(open(D+'sound.py').read())
R("GND.dy += (tg-GND.dy)*k; if(Math.abs(GND.dy)<0.05) GND.dy=tg===0?0:GND.dy; }\n","""GND.dy += (tg-GND.dy)*k; if(Math.abs(GND.dy)<0.05) GND.dy=tg===0?0:GND.dy; }
      /* (v1238, Eric: "not adhering correctly to slopes") on the wing he goes on the skin itself, not on the stairs of solid under it, up the slopes and down them */
      if(typeof PLN!=="undefined" && PLN.on && PLN.wing){ const wt=plnTop(cx), now_=TILT_DT||1/60; PLN.gw=player.grounded ? 0.12 : Math.max(0,(PLN.gw||0)-now_);
        if(wt!=null && PLN.gw>0 && player.vy>=0 && Math.abs(wt-footY)<1.9*TL){ const d=wt-footY; if(PLN.stk) GND.dy=d; else { GND.dy+=(d-GND.dy)*Math.min(1,now_*30); if(Math.abs(d-GND.dy)<1.5) PLN.stk=true; } vis=wt; GND.vis=wt; } else PLN.stk=false; }
""")
R('  "Carousel":{ feel:"waltz", bpm:126 },','  "Airplane":{ feel:"cabin", bpm:66 },   /* (v1238, Eric: "The music needs have the tonal value of the call button tone on a plane, slow it down") */\n  "Carousel":{ feel:"waltz", bpm:126 },')
R('"art","car","carousel","xmas"]);\n','"art","car","carousel","xmas","plane"]);\n')
R('    if(t==="bath") return {\n','''    if(t==="plane") return {   /* (v1233) sun through the windows, pale blue cabin light; the same open sky out on the wing */
      fogLo:[0.80,0.88,0.97], fogHi:[0.86,0.93,1.0], skyLo:[0.74,0.87,0.99], skyHi:[0.30,0.58,0.94],
      sun:[0.86,0.81,0.73], sky:[0.62,0.72,0.86], skyL:[0.66,0.70,0.78], cloud:[1,1,1], sunD:[0.55,0.72,0.42], rim:[1.0,0.97,0.90,0.12] };
    if(t==="bath") return {
''')
R('    else if(THEME()==="bath") buildBath();','    else if(THEME()==="bath") buildBath();\n    else if(THEME()==="plane"){ try{ buildPlane(); }catch(e){ window.__plErr=String(e && e.stack || e); console.error(e); } }')
R('TH.cac=null; TH.b2=null;','TH.cac=null; TH.b2=null; TH.pln=null; if(typeof camera!=="undefined" && camera && camera.far===36000){ camera.far=9000; camera.updateProjectionMatrix(); }')
R('    if(TH.cr) tickCarousel(t, dt);\n','    if(TH.cr) tickCarousel(t, dt);\n    if(TH.pln) tickPlane(t, dt);\n')
R('  function buildCarousel(){\n',(open(D+'monov.js').read()+open(D+'build.js').read())+'  function buildCarousel(){\n')
i=s.index('/* PLANE_BEGIN') if '/* PLANE_BEGIN' in s else -1; assert i<0
# after the last file-level wrapper of themedTick, so it runs with the others
k=[m.start() for m in re.finditer(r'\n\{ const _tick=themedTick;',s)][-1]; j=s.index('\n}\n',k)+3 if False else k+1
s=s[:j]+open(D+'game.js').read()+open(D+'mon.js').read()+s[j:]
R('    } else if(mode===4) stiff=60;\n','    } else if(mode===4) stiff=60;\n    if(typeof PLN!=="undefined" && PLN.on && typeof PLY==="function" && PLY()){ yaw+=PLN.yaw; pit+=PLN.pit; dist+=PLN.dz; }   /* (v1233) the plane: by the last seat the view swings round to the window */\n')
R('    const tx=cx+(midX-cx)*VC.wide, ty=','    const tx=(typeof PLN!=="undefined" && PLN.on && !PLN.wing && PLN.cxm ? Math.max(cx, PLN.cxm*TL) : cx)+(midX-cx)*VC.wide, ty=')      # (v1251) high up by the left wall the camera stays inside the plane
R('      camera.up.set(0,1,0);\n      camera.lookAt(tx, -ty, zc);\n','      camera.up.set(0,1,0);\n      camera.lookAt(tx, -ty, zc);\n      if(typeof PLN!=="undefined" && PLN.on && PLN.roll) camera.rotateZ(PLN.roll);\n')
R('const LV_EMOJI={ "Carousel"','const LV_EMOJI={ "Airplane":"\\u2708\\uFE0F", "Carousel"'); R('const MENU_FIRST=["Practice Path",','const MENU_FIRST=["Practice Path","Airplane",')
R('    "Carousel":L_(0,1,"#ffd66a"','    "Airplane":L_(0,1,"#ffe6a0",[0.05,"#ffffff"],[0.5,"#ffb02e"],[0.95,"#f05a28"]),   /* (v1233) sunrise gold and orange: he stands out on navy */\n    "Carousel":L_(0,1,"#ffd66a"')
R('    "Carousel":{v:2,on:1,dir:0,soft:1,stops:[[0.18,','    "Airplane":{v:2,on:1,dir:0,soft:1,stops:[[0.18,"#fff1c4"],[0.42,"#ffc13a"],[0.62,"#ff7a2e"],[0.82,"#c8323a"]]},\n    "Carousel":{v:2,on:1,dir:0,soft:1,stops:[[0.18,')
# trash guy (his Meshy model, tools/trash) and the dust bunnies under the seats: the embers' ways, never lit
R('"models/pl_set",','"models/pl_set","models/pl_feet","models/pl_heads","models/bd_trash","models/bd_trashp","models/pl_back","models/pl_land","models/pl_seat","models/pl_stuff","models/pl_hood","models/pl_aisle","models/pl_soft","models/pl_end","models/pl_cup","models/pl_roof","models/pl_lid",'); R('const NMS=["pl_set",','const NMS=["pl_set","pl_feet","pl_heads","bd_trash","bd_trashp","pl_back","pl_land","pl_seat","pl_stuff","pl_hood","pl_aisle","pl_soft","pl_end","pl_cup","pl_roof","pl_lid",'); R('plane:["pl_set"]','plane:["pl_set","pl_feet","pl_heads","bd_trash","bd_trashp","pl_back","pl_land","pl_seat","pl_stuff","pl_hood","pl_aisle","pl_soft","pl_end","pl_cup","pl_roof","pl_lid"]')
R('  const G=grids[0]; if(!G || !G.length) return; const Hh=G.length, Ww=G[0].length, sx=','  /* (v1233, Eric: "Just like the fire dudes add this trash guy along with dust bunnies under the seats") no snails or frogs on a plane */\n  if(th==="plane"){ const P=PLANE_PARAMS, y=P.GR*TILE-22; [18.5,32,72.5,76.5,91,124.5,130.5].forEach((x,i)=>{ const e={ x:x*TILE-10, y, w:20, h:22, vx:0, dead:0, plane:0, bd:"fuzz", emb:1, tr:1+i%2, fs:1.35, lit:0, out:9, nest:0, rwD:0, home:x*TILE, wk:1.5+srnd(x*7)*2.5 }; bdSize(e); enemies.push(e); });\n    [28,44.5,74.5,88.5,102,120.5,127.5,133.5].forEach((x,i)=>{ const e={ x:x*TILE-10, y, w:20, h:22, vx:0, dead:0, plane:0, bd:"fuzz", fs:1 }; bdSize(e); enemies.push(e); }); window.__bdPlaced=enemies.length; window.__zatPlaced=0; return; }\n  const G=grids[0]; if(!G || !G.length) return; const Hh=G.length, Ww=G[0].length, sx=')
R('function emNear(e){ const c=','function emNear(e){ if(e.tr) return false; const c='); R('emBurst(a,"dust",Math.round(16*b),P0,b);','if(!o.tr) emBurst(a,"dust",Math.round(16*b),P0,b);'); R('const c=e.x/TILE; if(c>78 && c<101){','const c=e.x/TILE; if(!e.tr && c>78 && c<101){')
R('  function emPose(a, o, g, t){ if(!a.rF){ if(!bdData("flame")','  /* (v1233) trash guy: his own picture on him (the napkin\'s print), and paper scraps when he is hit */\n  const TRM={};   /* (v1252, Eric: "Add a variant of the trash dude that has pretzel and wrapper in it") */\n  function trMake(v){ const kn=v===2 && bdData("trashp") ? "trashp" : "trash", M0=window.__models["bd_"+kn].rig, r=bdMake(kn, null, T3, 0), EMM=TRM[kn]||(TRM[kn]={}); if(!EMM.tr){ const cv=document.createElement("canvas"); cv.width=cv.height=768; const x=cv.getContext("2d"); x.fillStyle="#ecebe6"; x.fillRect(0,0,768,768); const t=EMM.trT=cvTex(cv); const im=new Image(); im.onload=()=>{ x.drawImage(im,0,0); t.generateMipmaps=true; t.minFilter=T3.LinearMipmapLinearFilter; try{ t.anisotropy=Math.min(8, renderer.capabilities.getMaxAnisotropy()); }catch(e){} t.needsUpdate=true; }; im.src=M0.tex; EMM.tr=lit({clay:1, vcol:true, uvtex:true, tex:t, sheen:-0.25, bump:0.1, tint:[0.92,0.92,0.91]}); }\n    if(!EMM.trUV){ const s=atob(M0.mesh.uv), b=new Uint8Array(s.length); for(let i=0;i<s.length;i++) b[i]=s.charCodeAt(i); const q=new Uint16Array(b.buffer), u=EMM.trUV=new Float32Array(q.length); for(let i=0;i<q.length;i++) u[i]=q[i]/65535; }\n    const ua=new T3.BufferAttribute(EMM.trUV,2); r.m.geometry.setAttribute("uv",ua); r.m.geometry.setAttribute("auv",ua); r.m.material=EMM.tr; return r; }\n  function emScrap(k){ TEX.trS=TEX.trS||[]; if(TEX.trS[k]) return TEX.trS[k]; const c=document.createElement("canvas"); c.width=c.height=64; const x=c.getContext("2d"); let sd=k*9.1+5; const r=()=>{ sd=(sd*16807+11)%2147483647; return (sd%1000)/1000; }; const P=[], n=6+k%3; for(let i=0;i<n;i++){ const an=i/n*6.283+r()*0.5, q=17+r()*12; P.push([32+Math.cos(an)*q, 32+Math.sin(an)*q*0.8]); } x.beginPath(); P.forEach((p,i)=>i ? x.lineTo(p[0],p[1]) : x.moveTo(p[0],p[1])); x.closePath(); x.save(); x.clip(); x.fillStyle="#f3f2ee"; x.fillRect(0,0,64,64); for(let i=0;i<5;i++){ x.fillStyle=i%2 ? "rgba(120,126,140,0.22)" : "rgba(255,255,255,0.7)"; x.beginPath(); x.moveTo(r()*64,r()*64); x.lineTo(r()*64,r()*64); x.lineTo(r()*64,r()*64); x.fill(); } if(k===1){ x.fillStyle="#24305c"; x.fillRect(16,28,26,5); x.fillRect(20,38,18,5); } if(k===2){ x.strokeStyle="#c8323a"; x.lineWidth=3; x.beginPath(); x.moveTo(10,40); x.lineTo(54,34); x.stroke(); } x.restore(); return (TEX.trS[k]=cvTex(c)); }\n  function emPose(a, o, g, t){ if(!a.rF){ if(o.tr){ if(!bdData("trash")){ g.visible=false; return false; } } else if(!bdData("flame")')
R('      a.rF=bdMake("flame", EMM.emF, T3, 0); a.rC=bdMake("coal", EMM.emC, T3, 0); { const C=','      if(o.tr) a.rF=a.rC=trMake(o.tr); else { a.rF=bdMake("flame", EMM.emF, T3, 0); a.rC=bdMake("coal", EMM.emC, T3, 0); const C=')
R('map:kind==="chunk" ? emChunk(i%4)','map:kind==="chunk" ? (a.o && a.o.tr ? emScrap(i%4) : emChunk(i%4))'); R('q.c=0.10+0.12*Math.random(); }','q.c=a.o && a.o.tr ? 0.82 : 0.10+0.12*Math.random(); }')
# the miniature blur, in the last pass (only a level whose preset has mini)
R('uniform vec2 uRayP;\n        uniform vec3 uBt','uniform vec2 uRayP; uniform float uMini, uAsp;\n        uniform vec3 uBt')
R('          vec3 b=texture2D(uB,vU).rgb; float tw=','          if(uMini>0.0){ float tl=0.55*smoothstep(0.20,0.62,abs(vU.y-uFy)), cc=max(1.0-texture2D(uT,uv).a, tl); if(cc>0.03){ vec3 ac=vec3(0.0); float aw=0.0; for(int i=0;i<34;i++){ float fi=float(i)+0.5, r=sqrt(fi/34.0), an=fi*2.39996; vec2 o=vec2(cos(an)*uAsp,sin(an))*r*cc*0.0125*uMini; vec4 q=texture2D(uT,uv+o); float sc=max(1.0-q.a, tl), w=clamp((sc+0.02)/(r*cc+0.02),0.0,1.0); w*=w; w*=1.0+2.5*pow(max(q.r,max(q.g,q.b)),6.0); ac+=q.rgb*w; aw+=w; } c=mix(c, ac/max(aw,0.001), smoothstep(0.03,0.12,cc)); } }\n          vec3 b=texture2D(uB,vU).rgb; float tw=')
R('{ uSwirl:{value:0}, uHaze:{value:0}','{ uMini:{value:0}, uAsp:{value:1}, uSwirl:{value:0}, uHaze:{value:0}'); R('F.uSat.value=S.sat; F.uCon.value=S.con;','F.uMini.value=S.mini||0; F.uAsp.value=Hd/Wd; F.uSat.value=S.sat; F.uCon.value=S.con;')
c='/home/claude/work/pl/card.jpg'
if os.path.exists(c): import base64; R('const PORTAL_CARDS = {','const PORTAL_CARDS = {"Airplane":"data:image/jpeg;base64,%s",'%base64.b64encode(open(c,'rb').read()).decode())
R('el.textContent = PORTAL.open ? "✦" : PORTAL.need; }','el.textContent = PORTAL.open ? "✦" : (typeof PLN!=="undefined" && PLN.on && !PLN.wing) ? (PLN.ok ? "✦" : plnNeed()) : PORTAL.need; }')      # (v1252) in the cabin: what the window asks
R('    if(PORTAL.on && gate){\n','    if(typeof PLN!=="undefined" && PLN.on && !PLN.wing && PLN.lk){ const P=PLANE_PARAMS, px=P.port[0]*TILE, py=(P.GR-P.port[1])*TILE; if(!monUp()) if(PLN.lkT>0 || Math.hypot(player.x-px, player.y-py)/TILE<10) bubble((n=>n+(n===1 ? " more orb" : " more orbs"))(Math.max(1,plnNeed()-collected)), px-1.2*TILE, py-3.2*TILE, 0.95, "#5a2a8a"); }\n    if(PORTAL.on && gate){\n')
R('      if(o.grp.position.x!==o.s.x) o.grp.position.x=o.s.x; ','      if(o.s.pl){ if(o.s.dz===undefined) o.s.dz=plnOrbDepth(o.s.x,o.s.y); o.grp.position.z=12-o.s.dz*TL; }\n      if(o.grp.position.x!==o.s.x) o.grp.position.x=o.s.x; ')      # (v1254)
R('  if(state==="play") dt *= 1 - CROSS_SLOMO*crossArc();','  if(state==="play") dt *= 1 - CROSS_SLOMO*crossArc();\n  if(state==="play" && typeof PLN!=="undefined" && PLN.on && PLN.mon && PLN.mon.slU>performance.now()) dt*=PLN.mon.slK;      /* (v1255) a blow in the fight with Monica */')
# (v1257, Eric: "Trying to walk or run outside on wing makes strange bumps in surface") on the wing he stands on the skin itself; the tiles under it are not stairs any more
R('    if(!solidAt(c,r) || (SAND && player.plane===0 && SAND.under(c,r))) continue;\n    if(curveStepUp','    if(!solidAt(c,r) || (SAND && player.plane===0 && SAND.under(c,r)) || plnSkin(c)) continue;\n    if(curveStepUp')
R('    if(t==="#" && !(SAND && player.plane===0 && SAND.under(c,r))){\n      if(player.vy>0 && player.y+player.h>top','    if(t==="#" && !(SAND && player.plane===0 && SAND.under(c,r)) && !plnSkin(c)){\n      if(player.vy>0 && player.y+player.h>top')
R('collideY0(prevBottom); if(SAND && player.plane===0) sandFloor(wg && !player.onVine); }','collideY0(prevBottom); if(SAND && player.plane===0) sandFloor(wg && !player.onVine); if(PLN.on && PLN.wing) plnFloor(wg && !player.onVine); }')
s=s.replace('v1232 · models','v1257 · models'); n=s.count('v1232'); print('left v1232',n,[s[m.start()-40:m.start()+20] for m in re.finditer('v1232',s)][:6])
exec(open('/home/claude/super-fungo/tools/duo/patch.py').read()); exec(open('/home/claude/super-fungo/tools/cactus/patch.py').read()); exec(open('/home/claude/super-fungo/tools/plane/rename.py').read()); open('/home/claude/super-fungo/index.html','w').write(s); print('ok',len(s)//1024)
