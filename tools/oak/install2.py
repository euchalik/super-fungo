"""Install the Great Oak v1187 overhaul into index.html: the new map, and buildOak drawing the Blender tree
(rf3_oaktree) instead of the coded trunk/limbs/ledges/crown."""
import json, re
p='/home/claude/super-fungo/index.html'; s=open(p).read()
L=json.load(open('/home/claude/oak/oak_v2.json')); META=json.load(open('/home/claude/oak/oaktree_meta.json'))
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
def arr_replace(name, rows):
    global s
    a=s.index('const %s = ['%name); b=s.index('];',a)
    s=s[:a]+'const %s = [\n'%name+',\n'.join('  "%s"'%x for x in rows)+'\n'+s[b:]
arr_replace('LEVEL_OAK', L['front']); arr_replace('LEVEL_OAK_BACK', L['back'])
a=s.index('const OAK_PARAMS = '); b=s.index('window.OAK_PARAMS = OAK_PARAMS;')
s=s[:a]+'const OAK_PARAMS = '+json.dumps(L['P'],indent=1)+';\nconst OAKTREE_META = '+json.dumps(META)+';\n'+s[b:]
# ---- the model
if '"models/rf3_oaktree"' not in s:
    lines=s.split('\n')
    assert '"models/rf3_oak"' in lines[12]; lines[12]=lines[12].replace('"models/rf3_oak"','"models/rf3_oak","models/rf3_oaktree"',1)
    s='\n'.join(lines)
    r('"rf3_cave","rf3_treasure","rf3_oak"','"rf3_cave","rf3_treasure","rf3_oak","rf3_oaktree"')
    r('const GROUPS={ oak:["rf3_oak"],','const GROUPS={ oak:["rf3_oak","rf3_oaktree"],')
B=s.index('  function buildOak(){'); E=s.index('  function tickOak(t, dt){'); body=s[B:E]
def rb_(a,b,n=1):
    global body
    assert body.count(a)==n,(a[:80],body.count(a)); body=body.replace(a,b)
rb_('    const B={}; for(const k in M) B[k]=new Batch();\n',
    '    const B={}; for(const k in M) B[k]=new Batch();\n    const OTG=xmModel("rf3_oaktree", {default:M.trunk}), OT=!!OTG;   /* (v1187) the whole tree, modeled in Blender (tools/oak/oaktree.py) */\n')
rb_('    /* ---------------- THE TRUNK ----------------\n','    if(!OT){\n    /* ---------------- THE TRUNK ----------------\n')
rb_('    /* ---------------- THE GROUND ---------------- */\n','    }\n    /* ---------------- THE GROUND ---------------- */\n')
rb_('    for(let i=0;i<14;i++){ const a=U(rb,-1.4,1.4)+(i%2?Math.PI:0)','    if(!OT) for(let i=0;i<14;i++){ const a=U(rb,-1.4,1.4)+(i%2?Math.PI:0)')
rb_('    for(let i=0;i<22;i++){ const x=U(rb,-24,50), d=U(rb,-8,30);','    if(!OT) for(let i=0;i<22;i++){ const x=U(rb,-24,50), d=U(rb,-8,30);')
rb_('    for(const [x,d,s] of [[14.5,3.2,1.1]','    if(!OT) for(const [x,d,s] of [[14.5,3.2,1.1]')
rb_('    for(let i=0;i<30;i++){ const x=U(rb,-6,32), d=U(rb,-3,8); if(d<1 && x>1 && x<24) continue; const a=rb()*6.28;','    if(!OT) for(let i=0;i<30;i++){ const x=U(rb,-6,32), d=U(rb,-3,8); if(d<1 && x>1 && x<24) continue; const a=rb()*6.28;')
rb_('    if(P.ramp){ const R=P.ramp, ry=','    if(P.ramp && !OT){ const R=P.ramp, ry=')
rb_('    for(const lb of limbs){ if(lb.deck) continue;\n','    if(OT) for(const lb of limbs){ const mi=OAKTREE_META.limbs[lb.n]; if(mi){ lb._xr=mi.xr; lb._xt=mi.xt; lb._s=mi.s; lb._rR=mi.rR; lb._rT=mi.rT; lb._wind=mi.wind; } }\n    if(!OT) for(const lb of limbs){ if(lb.deck) continue;\n')
rb_('    for(const l of ledges){\n      const xc=(l.x0+l.x1)/2, hw=(l.x1-l.x0)/2, up=-l.row, dT=frontAt(xc,up), reach=dT-(DB-1.05);\n',
    '''    if(OT) for(const l of ledges){ const up=-l.row;     /* (v1187) the shelves are part of the trunk model; only the dreys are placed here */
      if(l.kind==="drey" && OAKM.drey && (l.n==="Y1" || l.n==="Y3")){ const ex=l.x1+0.5, m=new T3.Mesh(OAKM.drey, lit({clay:1, vcol:true, double:true}));
        m.scale.setScalar(TL*0.95); m.position.set(ex*TL, (up+0.45)*TL, -(DB+1.45)*TL); m.rotation.y=rb()*6; m.frustumCulled=false; scene.add(m); } }
    if(!OT) for(const l of ledges){
      const xc=(l.x0+l.x1)/2, hw=(l.x1-l.x0)/2, up=-l.row, dT=frontAt(xc,up), reach=dT-(DB-1.05);
''')
rb_('    { const SC=ledges.filter(l=>l.kind==="scar"); if(SC.length){','    { const SC=OT?[]:ledges.filter(l=>l.kind==="scar"); if(SC.length){')
rb_('    { const wx=3.2, wu=-100; holeAt(wx, wu+0.9, 0.28, 0.36);','    if(!OT){ const wx=3.2, wu=-100; holeAt(wx, wu+0.9, 0.28, 0.36);')
rb_('    /* ---------------- THE CROWN, up where the sky opens ---------------- */\n    { const clearOfPath','    /* ---------------- THE CROWN, up where the sky opens ---------------- */\n    if(!OT){ const clearOfPath')
rb_('    for(const k in B) if(B[k].I.length) B[k].mesh(M[k]);\n', open('/home/claude/oak/js_tree.js').read()+'    for(const k in B) if(B[k].I.length) B[k].mesh(M[k]);\n')
# the treehouse's old stick ladder is gone (the new ladder is in the tree model)
rb_('for(const k of ["th_deck","th_cabin","th_roof","th_ladder"]) g.add(mesh(k, OMmat));','for(const k of ["th_deck","th_cabin","th_roof"].concat(OT?[]:["th_ladder"])) g.add(mesh(k, OMmat));')
s=s[:B]+body+s[E:]
# ---- the tick: the wind limbs, the hollow's cracks
E=s.index('  function tickOak(t, dt){'); E2=s.index('    /* (v1186) THE STORM: gusts in the leaves', E)
s=s[:E2]+open('/home/claude/oak/js_tree_tick.js').read()+s[E2:]
# ---- the surface under his feet on a wind limb gives with it
r("  if(typeof WEAVEY===\"function\" && WEAVEY() && g===grid) return r*TILE + weaveDip(r, c);",
  "  if(typeof WEAVEY===\"function\" && WEAVEY() && g===grid) return r*TILE + weaveDip(r, c);\n  if(g===grid && window.__oakDipPx){ const od=window.__oakDipPx(r, wx); if(od) return r*TILE + od; }   /* (v1187) the Great Oak's wind limbs sway and give underfoot */")
open(p,'w').write(s); print('ok')
