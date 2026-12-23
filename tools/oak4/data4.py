import json
p='/home/claude/super-fungo/index.html'; s=open(p).read()
L=json.load(open('/home/claude/oak4/oak_v4.json')); META=json.load(open('/home/claude/oak4/oaktree4_meta.json')); BM=json.load(open('/home/claude/oak/oakbirds_meta.json'))
def arr_replace(name, rows):
    global s
    a=s.index('const %s = ['%name); b=s.index('];',a)
    s=s[:a]+'const %s = [\n'%name+',\n'.join('  "%s"'%x for x in rows)+'\n'+s[b:]
arr_replace('LEVEL_OAK', L['front']); arr_replace('LEVEL_OAK_BACK', L['back'])
a=s.index('const OAK_PARAMS = '); b=s.index('window.OAK_PARAMS = OAK_PARAMS;')
s=s[:a]+'const OAK_PARAMS = '+json.dumps(L['P'],indent=1)+';\nconst OAKTREE_META = '+json.dumps(META)+';\nconst OAKBIRDS_META = '+json.dumps(BM)+';\n'+s[b:]
open(p,'w').write(s); print('data ok')
