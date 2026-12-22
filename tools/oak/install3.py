import json, re
p='/home/claude/super-fungo/index.html'; s=open(p).read()
L=json.load(open('/home/claude/oak/oak_v3.json')); META=json.load(open('/home/claude/oak/oaktree3_meta.json')); BM=json.load(open('/home/claude/oak/oakbirds_meta.json'))
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:90],s.count(a)); s=s.replace(a,b)
def arr_replace(name, rows):
    global s
    a=s.index('const %s = ['%name); b=s.index('];',a)
    s=s[:a]+'const %s = [\n'%name+',\n'.join('  "%s"'%x for x in rows)+'\n'+s[b:]
arr_replace('LEVEL_OAK', L['front']); arr_replace('LEVEL_OAK_BACK', L['back'])
a=s.index('const OAK_PARAMS = '); b=s.index('window.OAK_PARAMS = OAK_PARAMS;')
s=s[:a]+'const OAK_PARAMS = '+json.dumps(L['P'],indent=1)+';\nconst OAKTREE_META = '+json.dumps(META)+';\nconst OAKBIRDS_META = '+json.dumps(BM)+';\n'+s[b:]
if '"models/rf3_oakbirds"' not in s:
    lines=s.split('\n'); assert '"models/rf3_oaktree"' in lines[12]; lines[12]=lines[12].replace('"models/rf3_oaktree"','"models/rf3_oaktree","models/rf3_oakbirds"',1); s='\n'.join(lines)
    r('"rf3_treasure","rf3_oak","rf3_oaktree"','"rf3_treasure","rf3_oak","rf3_oaktree","rf3_oakbirds"')
    r('const GROUPS={ oak:["rf3_oak","rf3_oaktree"],','const GROUPS={ oak:["rf3_oak","rf3_oaktree","rf3_oakbirds"],')
r('        leafC: M.leaf, foxfire: lit({vcol:true, glow:1.1, tint:[1,1,1]}) };',
  '''        leafC: M.leaf, foxfire: lit({vcol:true, glow:1.1, tint:[1,1,1]}),
        inside: lit({tex:"bark", rep:[1,1/150], tint:[1.30,1.18,1.08], bump:4, fogk:0.01, vcol:true}),   /* (v1189) the hollow's heartwood walls */
        beam: lit({tex:"bark", rep:[0.5,1/140], tint:[1.15,1.02,0.92], moss:0.25, bump:3, vcol:true}),
        hroot: lit({tex:"bark", rep:[0.5,1/90], tint:[1.25,1.1,0.95], bump:2, vcol:true}),
        hold: lit({clay:1, vcol:true, bump:0.8}) };''')
r('        m.userData.noGround = /^(leaf|crack|foxfire|wood|crownleaf|leafC|limb_W)/.test(k);','        m.userData.noGround = /^(leaf|crack|foxfire|wood|crownleaf|leafC|limb_W|hold|limb_LZ)/.test(k);')
r('      if(OMm && OMm.th_deck){','      if(OMm && OMm.th_deck && P.treehouse){')
# the new build and tick code
a='      TH.oak_tree.windLimbs={}; for(const lb of limbs) if(lb._wind) TH.oak_tree.windLimbs[lb.row]=lb;\n'
i=s.index(a); j=s.index('    }\n',i)+6
s=s[:j]+open('/home/claude/oak/js_v3_build.js').read()+s[j:]
E=s.index('  function tickOak(t, dt){'); E2=s.index('    /* (v1186) THE STORM: gusts in the leaves', E)
s=s[:E2]+open('/home/claude/oak/js_v3_tick.js').read()+s[E2:]
open(p,'w').write(s); print('ok')
