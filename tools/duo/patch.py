# laid on by tools/plane/patch.py: the turtle to play, the turtle and the ant in the tutorial
D2='/home/claude/super-fungo/tools/duo/'
R('new Set(["models/pl_set"','new Set(["turtle_zb","models/bd_ant","models/bd_turtle","models/pl_set"')
R('<button data-c="jawa3">Colorful</button></div>','<button data-c="jawa3">Colorful</button><button data-c="turtle">Turtle</button></div>'); R('<option value="jawa3">Colorful</option></select>','<option value="jawa3">Colorful</option><option value="turtle">Turtle</option></select>')
R('jawa3:{file:"jawa3_zb.json", name:"Colorful"},','jawa3:{file:"jawa3_zb.json", name:"Colorful"}, turtle:{file:"turtle_zb.json", name:"Turtle"},')
R('const ORDER=["fungo","scout","sword","hood","jawa3"];','const ORDER=["fungo","scout","sword","hood","jawa3","turtle"];')
R('for(const c of ["fungo","hood","scout","sword","jawa3"]) o[c]=','for(const c of ["fungo","hood","scout","sword","jawa3","turtle"]) o[c]=')
R('const CHK=()=>window.__charId==="jawa3" ? "_jawa3" :','const CHK=()=>window.__charId==="turtle" ? "_turtle" : window.__charId==="jawa3" ? "_jawa3" :')
R('lastLvl=L.name; if(!AUTO) return; const pal=','lastLvl=L.name; if(CHK()==="_turtle"){ st.on=0; st.look="Turtle"; apply(); return; } if(!AUTO) return; const pal=')
R('uTexG:{value:(meta.alt && !/foot|boot/','uTexG:{value:(meta.alt && !meta.plain && !/foot|boot/')
R('const cc=meta.hoodFungo ?','const cc=meta.lidCol ? meta.lidCol : meta.hoodFungo ?'); R('uBodyG:{value:(meta.parts||meta.hoodFungo)?0:1}','uBodyG:{value:(meta.parts||meta.hoodFungo||meta.lidCol)?0:1}')
R('  const ZF_EXPR_N=Object.keys(ZF_EXPR);\n','  const ZF_EXPR_N=Object.keys(ZF_EXPR); window.__ZF_EXPR=ZF_EXPR;\n')
R('      if(!/^sf_(head|face|frond_|eye_|pupils|lid_)/.test(pt.name)) continue;\n','      if(!/^sf_(head|face|frond_|eye_|pupils|lid_)/.test(pt.name) && !(meta.faceZ && pt.name==="tt_body")) continue;\n')
R('      for(let v=0;v<n;v++){ const x=P[v*3], y=P[v*3+1], z=P[v*3+2], i=v*3;\n        M.squash[i]','      for(let v=0;v<n;v++){ const x=P[v*3], y=P[v*3+1], fz=meta.faceZ, z=fz ? 0.62+(P[v*3+2]-fz[0])*1.45 : P[v*3+2], i=v*3; if(fz && !eye && (P[v*3+2]<=fz[0] || y>0.02)) continue;      /* (v1258) the turtle: only his head moves with his face */\n        M.squash[i]')
R('          M.cheeks[i+2]=0.026','          if(fz){ const g=sm(fz[0],fz[1],P[v*3+2])*(1-sm(-0.06,0.02,y)); for(const K_ of [M.squash,M.stretch]) for(let j=0;j<3;j++) K_[i+j]*=g; for(let j=0;j<3;j++) M.brow[i+j]*=0.15*g; }\n          M.cheeks[i+2]=(fz ? 0.006 : 0.026)')
R('M.cheeks[i+1]=-0.01*front','M.cheeks[i+1]=(fz ? -0.002 : -0.01)*front')
R('const NMS=["pl_set",','const NMS=["bd_ant","bd_turtle","pl_set",'); R('practice:["frog",','practice:["bd_turtle","bd_ant","frog",')
R('function REEFY(){ const L=LEVELS[levelIdx];',open(D2+'duo.js').read()+'function REEFY(){ const L=LEVELS[levelIdx];')
R('keep.vx=keep.vx||-30; }','''keep.vx=keep.vx||-30; }
    /* (v1258) the turtle says hello by the first stone; the ant holds the last one */
    if(window.__charId!=="turtle"){ const y=PRACTICE_INFO.R0*TILE-46, e={ x:7.6*TILE-15, y, w:30, h:46, vx:0, dead:0, plane:0, bd:"turtle", duo:1, friend:1, rwD:0.95 }; enemies.push(e); }
    { const e={ x:166*TILE-18, y:PRACTICE_INFO.R2*TILE-50, w:36, h:50, vx:-46, dead:0, plane:0, bd:"ant", duo:1, rg:5.5*TILE, rwD:0 }; enemies.push(e); }''')
R('function bdPre(e, dt){ e.bdT=(e.bdT||0)+dt; if(e.sd===undefined) e.sd=Math.sign(e.vx)||1;\n','function bdPre(e, dt){ e.bdT=(e.bdT||0)+dt; if(e.sd===undefined) e.sd=Math.sign(e.vx)||1;\n  if(e.duo){ if(e.bd==="ant") antTick(e, dt); else turtleTick(e, dt); return; }\n')
R('    if(!hit) continue;\n    /* (v1071','    if(!hit) continue;\n    if(e.bd==="ant" && antHit(e, prevBottom, ey)) continue;\n    /* (v1071')
R('v=B.m[b0*Z+i]*(1-bf)+B.m[b1*Z+i]*bf; M[i]+=(v-M[i])*w; } }\n  const P=o.m.geometry','v=B.m[b0*Z+i]*(1-bf)+B.m[b1*Z+i]*bf; M[i]+=(v-M[i])*w; } }\n  if(o.face) duoFacePose(o);\n  const P=o.m.geometry')
R('      if(e.emb){ add(g); ACT.list.push({kind:"bug", emb:1','      if(e.duo){ add(g); ACT.list.push({kind:"bug", duo:1, bd:e.bd, o:e, g, body, legs:[], face:e.vx<0?-1:1, pt:-1}); continue; }\n      if(e.emb){ add(g); ACT.list.push({kind:"bug", emb:1')
R('        if(a.emb && !emPose(a, o, g, t)) continue;\n','        if(a.emb && !emPose(a, o, g, t)) continue;\n        if(a.duo && !duoReady(a, g)) continue;\n')
R("const ty=(a.bd===\"fuzz\" && !o.ko)","if(a.duo && !o.vx && o.sd) a.face=o.sd; const ty=a.duo ? duoYaw(a, o) : (a.bd===\"fuzz\" && !o.ko)")
R('            if(a.bd==="snail") bdPose(a.rig, "slide"','            if(a.duo) duoAnim(a, o, t);\n            else if(a.bd==="snail") bdPose(a.rig, "slide"')
R('  function emScrap(k){',open(D2+'duo_draw.js').read().replace('DUO_FLIP','true')+'  function emScrap(k){')
R('let want = prof + dpf*(stepOn ? (fz>0.5?1:0) : fz);','let want = prof + dpf*(stepOn ? (fz>0.5?1:0) : fz)*(Z.meta && Z.meta.sideEyes ? 1-Z.meta.sideEyes : 1);')      # his eyes are on the sides of his head: he stands three-quarter on
# (v1261, Eric: "In the color settings preset no on start screen") Junie: a Look in the colors panel, right after Classic; nothing on the start screen
R('  delete PRE.Toy;\n','  delete PRE.Toy;\n  { const o=Object.assign({}, PRE); for(const k in PRE) delete PRE[k]; PRE.Classic=o.Classic; PRE.Junie={v:2,on:1,dir:0,soft:1,stops:[[0.659,"#ff9ad0"],[0.417,"#a98bff"],[1,"#38f7ff"],[0,"#7822ff"]],ring:"#1903ff"}; for(const k in o) if(k!=="Classic") PRE[k]=o[k]; }   /* (v1261) Eric\'s own code */\n')
# (v1263) Eric's own gait for the turtle's run: arms back, head up
R('    window.GAIT_DEF.jawa3={','    window.GAIT_DEF.turtle={Run:Array.from({length:8},()=>({aSwing:-43,F_aSwing:-43,hNod:-33}))};   /* (v1263) Eric\'s tune */\n    window.GAIT_DEF.jawa3={')
# (v1264, Eric: "The roll is stupid. Improve it so it's the shell from the side rolling close to the ground") a character with meta.rollMesh rolls as that one part: seen from the side, resting on the ground, turning with its travel
R('    let spin = (!leaping && !roped3 && (player.spin || player.spinAng)) ? -player.spinAng : 0;','    { const on=!!Z.meta.rollMesh && !leaping && !roped3 && (window.__zfHold==="Roll" || (Z.curlKind==="roll" && (player.rolling>0 || (Z.shOn && (w.curl||0)>0.35)))), k=Math.max(0,Math.min(1,((w.curl||0)-0.1)/0.7));   /* (v1264) the shell */\n      if(on && !Z.shOn) Z.shA=0; Z.shOn=on; if(on){ const rs=0.24*S*(+window.ZF3D.rollSize||1); Z.shA=(Z.shA||0)-(player.vx||0)*dt/rs*0.6; Z.shPop=0.9+0.1*k*k*(3-2*k); } }\n    let spin = Z.shOn ? (Z.shA||1e-5) : (!leaping && !roped3 && (player.spin || player.spinAng) && !(Z.meta.rollMesh && Z.curlKind==="roll")) ? -player.spinAng : 0;')
R('    Z.inner.matrix.premultiply(new T3.Matrix4().makeRotationY(Z.yaw));\n    /* LASSO','    Z.inner.matrix.premultiply(new T3.Matrix4().makeRotationY(Z.shOn ? (player.dir>=0 ? -0.16 : Math.PI+0.16) : Z.yaw));\n    /* LASSO')
R("const kc=Z.curlKind==='roll' ? Math.max(0,Math.min(1,w.curl||0)) : 0, bc=","const kc=Z.shOn ? 1 : Z.curlKind==='roll' ? Math.max(0,Math.min(1,w.curl||0)) : 0, bc=")
R('sc=1+(rz-1)*kc*kc*(3-2*kc);\n','sc=(1+(rz-1)*kc*kc*(3-2*kc))*(Z.shOn ? Z.shPop : 1);\n')
R('    for(const pt of Z.parts){\n      if(pt.hat){','    for(const pt of Z.parts){\n      if(Z.meta.rollMesh){ const v_=(pt.name===Z.meta.rollMesh)===!!Z.shOn; pt.mesh.visible=v_; if(pt.hull && !v_) pt.hull.visible=false; if(!v_) continue; }   /* (v1264) rolling: only the shell */\n      if(pt.hat){')
R('Z.grp.position.y += py_*(sc-1); Z.rollPY=py_*sc; } } }','Z.grp.position.y += py_*(sc-1); Z.rollPY=py_*sc; }\n        if(Z.shOn && Z.meta.rollSup){ const H=Z.meta.rollSup, n=H.length, u=((((Z.shA||0)*(player.dir>=0?1:-1)/(2*Math.PI))%1)+1)%1*n, i=Math.floor(u)%n, h=H[i]+(H[(i+1)%n]-H[i])*(u-Math.floor(u)), dy=(h/Z.meta.rollC[2]-1)*py_*sc; Z.grp.position.y+=dy; Z.rollPY+=dy; } } }   /* whichever part of the shell is lowest rests on the ground */')
# (v1265, Eric: "Why ... is there a shit bug in the super market level? These are not allowed in the game") the old bug is gone from the game: a creature whose model has not landed yet waits unseen (and cannot hurt) and appears when it does
R('(e.bd==="fuzz" || e.zat)){ if(!M.bdMat)','true){ e.noShow=1; if(!M.bdMat)')
R('a.rig=rig; a.bd=a.bdWait; a.bdWait=null;','a.rig=rig; a.bd=a.bdWait; a.bdWait=null; o.noShow=0;')
i=s.index('      const bugM = reef ? actMat('); j=s.index('      g.add(body); add(g); ACT.list.push({kind:"bug", o:e, g, body, legs}); }\n',i); k=s.index('\n',j)+1; s=s[:i]+'      e.noShow=1; }      /* (v1265) nothing of ours to draw: nothing is drawn, never a bug */\n'+s[k:]
R('G.shroom=shroomModel(); G.beetle=beetleModel(); }','G.shroom=shroomModel(); }')
i=s.index('  function beetleModel(){'); j=s.index('\n  }\n',i)+5; s=s[:i]+s[j:]
R('    if(e.bd && e.ko){ bdKoTick(e, dt); continue; }\n','    if(e.noShow) continue;\n    if(e.bd && e.ko){ bdKoTick(e, dt); continue; }\n')
R('try{ bdPlace(); }catch(e){ window.__bdErr=String(e&&e.stack||e); } return r;','try{ bdPlace(); }catch(e){ window.__bdErr=String(e&&e.stack||e); } try{ const L_=LEVELS[levelIdx], t_=(L_&&L_.theme)||""; if(t_!=="retro") enemies=enemies.filter(e=>e.bd || (L_ && L_.three && (t_==="reef" || t_==="redwood"))); }catch(e){} return r;')
R('      for(const m of meta.meshes){\n','      if(meta.rollPart && !meta.meshes.some(m=>m.name===meta.rollPart.name)) meta.meshes.push(meta.rollPart);   /* (v1267) the rolling shell comes apart from his body, so a page that does not know it never shows it */\n      for(const m of meta.meshes){\n')
s=s.replace('v1257 · models','v1269 · models')
exec(open('/home/claude/super-fungo/tools/market3/patch.py').read())
