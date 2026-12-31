# (v1270) the ant throws the food
R('/* MKGAME_END */\n','/* MKGAME_END */\n'+open(M3+'toss.js').read())
R('function antTick(e, dt){ const cx','function antTick(e, dt){ if(e.th){ tossTick(e, dt); return; } const cx')
R('    for(const o of MK.rollers){\n      if(o.dead>0){','    for(const o of MK.rollers){\n      if(tossRoll(o, dt)){ if(o.dead>0) o.dead+=dt; continue; }\n      if(o.dead>0){')
s=s.replace('kind:o.big?"cabbage":o.k','kind:o.big&&!o.th?"cabbage":o.k')
R('MK.knock=0.30; MK.kcool=1.1;','o.got=1; MK.knock=0.30; MK.kcool=1.1;')
R('if(o.vy>300){ o.vy=-o.vy*0.26; o.hop=1; }','if(o.vy>300){ if(o.th && !o.land){ o.land=0.001; o.sq=1; MK.fx.push({k:"land", x:o.x, y:r*TILE, id:o.id}); bdS(o.th,"bounce",-0.1,0.05); } o.vy=-o.vy*(o.th ? 0.34 : 0.26); if(o.th) o.vx*=0.72; o.hop=1; }')
R('market:["mk3_produce",','market:["bd_ant","mk3_produce",')
R('else if(o.ds==="spot" || o.ds==="swipe"){','else if(o.ds==="spot" || o.ds==="swipe" || o.ds==="heave" || o.ds==="shot" || o.ds==="side" || o.ds==="miss"){')
R('bdPose(a.rig, cl, tm, once, a.pc, a.ptm, bw);\n','bdPose(a.rig, cl, tm, once, a.pc, a.ptm, bw); if(o.th) duoHold(a, o);\n')
R('  function duoReady(a, g){',open(M3+'hold.js').read()+'  function duoReady(a, g){')
g_='      /* the groceries on the belt: set down at its head, carried along, and bagged at the end */'
R(g_,open(M3+'fly.js').read()+g_)
R('        else g.scale.set(1,1,1);\n        if(o.away)','        else { g.scale.set(1,1,1); if(o.sq>0){ o.sq=Math.max(0,o.sq-dt/0.22); const q=0.22*Math.sin(o.sq*Math.PI); g.scale.set(1+q,1+q,1); } if(o.boom) g.position.z=8; }\n        if(o.away)')
R('const R={ orange:[["bzwedge0",3]','const R={ apple:[["bzcream0",5],["bzcream1",5],["bzcream2",3],["bzskinr0",4],["bzskinr1",3],["bzdropc",10]], tomato:[["bzred0",6],["bzred1",4],["bzskinr0",4],["bzskinr1",3],["bzdropr",16]], melon:[["bzred0",8],["bzred1",8],["bzred2",6],["bzrind0",5],["bzrind1",5],["bzdropr",18]], banana:[["bzyel0",5],["bzyel1",4],["bzpeelb0",3],["bzpeelb1",2]], potato:[["bzcrumb0",5],["bzcrumb1",4],["bzcream0",4],["bzcream1",3]], pop:[["bzcard0",4],["bzcard1",3],["bzice",12]], scoop:[["bzcard0",3],["bzyel0",4],["bzdropc",14]], cancan:[["bzcard0",3],["bzcrumb0",5],["bzdropr",12]], gumbox:[["bzcard0",5],["bzcard1",5]], orange:[["bzwedge0",3]',2)
R('if(e.kind==="orange"){ K.splat(','if(e.kind==="tomato" || e.kind==="melon"){ for(const [a,b,c,d,f] of [[0,0,0.9,3.2,false],[(Math.random()-0.5)*3,Math.random()*1.6,1.1,1.5,false],[(e.dir||1)*0.6,0,0,3.0,true]]) K.splat(e.x+a*TL, f ? -gy+0.06*TL : -e.y+b*TL, c*TL, d*TL, f).mat.color.setHex(e.kind==="tomato" ? 0xd8281a : 0xe8434a); }\n        if(e.kind==="orange"){ K.splat(',2)

R('try{ bdPlace(); }catch(e){ window.__bdErr=String(e&&e.stack||e); }','try{ bdPlace(); }catch(e){ window.__bdErr=String(e&&e.stack||e); } try{ tossPlace(); }catch(e){ window.__tsErr=String(e&&e.stack||e); }')

# (v1270) the Dino battle, better looking: crisp golden breading, the chest's cold light round his edge, frost on his back, shade where he meets the floor
R('  function mk3Mats(K){',open(M3+'rex.js').read()+'  function mk3Mats(K){')
R('if(!MKF.f.value || typeof camera==="undefined" || !camera) return;','if(!MKF.f.value || typeof camera==="undefined" || !camera) return; try{ rexCold(K, dt); }catch(e){ if(!K.rce){ K.rce=1; console.log("rexcold",e); } }')
R('vec3 n=normalize(vN); vec3 base=texture2D(uMap,vUv).rgb; base=pow(base,vec3(2.2));','vec3 n=normalize(vN); vec3 base=texture2D(uMap,vUv).rgb; { float h=dot(base,vec3(0.4,0.45,0.15)); vec3 dx=dFdx(vW), dy=dFdy(vW); vec3 r1=cross(dy,n), r2=cross(n,dx); float dt_=dot(dx,r1); vec3 g=sign(dt_)*(dFdx(h)*r1+dFdy(h)*r2); if(gl_FrontFacing) n=normalize(max(abs(dt_),1e-6)*n-g*3.2); } base=pow(base,vec3(2.2)); base*=vec3(1.06,0.98,0.88);')
R('vec3 col=base*(vec3(1.0,0.96,0.9)*wrap*1.15+vec3(0.30,0.36,0.46)*0.55);','float bk=pow(max(dot(n,normalize(vec3(0.15,0.45,-0.88))),0.0),1.5); vec3 H=normalize(uSun+V); float sp1=pow(max(dot(n,H),0.0),22.0)*0.16; vec3 col=base*(vec3(1.0,0.95,0.88)*wrap*1.00+vec3(0.34,0.44,0.58)*0.50*(0.6+0.4*n.y)+vec3(0.50,0.36,0.22)*0.30*clamp(-n.y,0.0,1.0))+vec3(1.0,0.90,0.72)*sp1+vec3(0.55,0.80,1.0)*bk*0.42;')
R('col+=vec3(0.55,0.75,1.0)*rim*0.35;','col+=vec3(0.55,0.78,1.0)*rim*0.36; col+=base*vec3(1.0,0.45,0.12)*rim*0.6;')
s=s.replace('extensions:{ fragDepth:true },\n      vertexShader:`uniform mat4 uB[','extensions:{ fragDepth:true, derivatives:true },\n      vertexShader:`uniform mat4 uB[')
R('const R={ apple:[["bzcream0",5]','const R={ icefx:[["bzice",24]], apple:[["bzcream0",5]',2)
R("nugget:[[\"bzcrumb0\",5]","nugget:[[\"bzcrumb0\",7],[\"bzice\",6]") if s.count('nugget:[["bzcrumb0",5]')==1 else None
R('gl_FragColor=vec4(c*(1.0+0.06*crest),1.0); }` });','gl_FragColor=vec4(c*(1.0+0.20*min(1.0,0.06*crest)),1.0); }` });')
import base64 as _b; i=s.index('"Supermarket":"data:image/jpeg;base64,')+len('"Supermarket":"data:image/jpeg;base64,'); s=s[:i]+_b.b64encode(open(M3+'card.jpg','rb').read()).decode()+s[s.index('"',i):]
