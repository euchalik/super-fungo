W,H=214,42
G=[['.']*W for _ in range(H)]
for r in range(36,42):
    for c in range(W): G[r][c]='#'
for r in range(H): G[r][0]='#'; G[r][W-1]='#'
def fill(r0,r1,c0,c1,ch='#'):
    for r in range(r0,r1+1):
        for c in range(c0,c1+1): G[r][c]=ch
def put(r,c,s):
    for i,ch in enumerate(s): G[r][c+i]=ch
# ---- OUTSIDE A (1-23): the open reef ----
put(35,4,'P'); put(35,11,'^'); put(33,9,'o.o'); put(32,10,'o')
put(35,16,'U.U'); put(30,13,'======'); put(29,14,'oooo'); put(28,16,'1')
# ---- CAVE 1 (24-54): the first coral cave ----
fill(19,27,24,54)          # the mass
fill(28,28,24,26); fill(28,28,52,54)   # the mouths a little lower at the lips
fill(28,29,36,40)          # the ceiling dips
fill(19,27,31,32,'.')      # a skylight: light falls in
fill(34,35,43,46)          # a coral mound on the cave floor
put(35,29,'U'); put(33,28,'ooo'); put(34,34,'o.o.o'); put(32,41,'2'); put(33,44,'oo'); put(35,49,'U.U')
put(31,31,'o'); put(29,31,'o')   # up into the skylight's light
put(35,38,'E'); put(35,31,'^'); put(33,47,'ooo')
# ---- OUTSIDE B (55-79): ledges, kelp, jellies ----
put(35,58,'^'); put(31,57,'oo')
for r in range(24,36): G[r][62]='|'
put(23,60,'======'); put(22,61,'oooo'); put(21,63,'3')
put(30,66,'J'); put(28,71,'J'); put(31,68,'o..o')
put(35,74,'U'); put(35,77,'V'); put(30,76,'ooo'); put(27,73,'=====')
# ---- CAVE 2 (80-118): two levels; a vent up, a hole back down ----
fill(16,29,80,118)         # the mass
fill(30,35,80,118,'.')     # the lower tunnel
fill(21,25,86,112,'.')     # the upper tunnel
fill(26,29,106,108,'.')    # the shaft up (vent below it)
fill(26,29,88,89,'.')      # the hole back down
fill(30,30,80,82); fill(30,30,116,118)   # mouth lips
fill(34,35,96,99)          # a floor mound
put(35,107,'V'); put(35,85,'U'); put(35,93,'U'); put(33,90,'oo'); put(33,101,'ooo'); put(35,111,'E'); put(35,104,'J'[:0])
put(25,95,'oooooo'); put(24,92,'4'); put(25,104,'oo'); put(25,100,'U'[:0])
put(35,114,'U')
# ---- (v1181, Eric: "No dark tunnels" / "Eel garden + coral") THE EEL GARDEN (119-188): open sand between four coral arches,
# each riddled with moray holes: eels rise out of the tops, hang from the undersides, lean out of the sides ----
put(35,122,'^'); put(31,121,'oo'); put(35,126,'U')
fill(24,31,129,137)                         # arch A
put(33,130,'o.o.o.o'); put(35,139,'U')
for r in range(22,36): G[r][138]='|'        # kelp up to the tall arch
put(21,139,'====')                          # table coral off the kelp's top, against arch B
fill(20,30,143,152)                         # arch B, the tall one: the lookout on its top
put(19,147,'H'); put(18,145,'oo'); put(18,150,'oo'); put(28,139,'o')
put(35,156,'T'); put(33,156,'5')            # the chest, out in the open sand, the last letter in it
put(31,155,'ooo')
fill(23,31,159,167)                         # arch C
put(33,160,'o.o.o.o'); put(35,169,'^'); put(31,169,'oo')
fill(22,30,173,182)                         # arch D
put(33,174,'o.o.o.o.o'); put(35,178,'U')
# ---- OUTSIDE D (183-213): out of the garden ----
put(35,186,'U'); put(35,192,'U'); put(35,196,'^'); put(31,195,'oo'); put(29,199,'====='); put(28,200,'ooo')
put(35,203,'K'); put(35,207,'U'); put(35,210,'F')
# the eels: x, u (the hole's mouth on the rock face), which way it comes out, kind. All peek now (no strikers).
EELS=[
 # cave 1: ceiling and skylight
 (27.5,-28.0,'down','peek'),(31.0,-25.0,'right','peek'),(37.0,-30.0,'down','peek'),(45.0,-28.0,'down','peek'),(50.5,-28.0,'down','peek'),
 # cave 2: lower ceiling, upper tunnel sides
 (84.0,-30.0,'down','peek'),(115.0,-30.0,'down','peek'),(86.0,-23.5,'right','peek'),
 # arch A
 (131.0,-24.0,'up','peek'),(135.5,-24.0,'up','peek'),(133.0,-32.0,'down','peek'),(129.0,-28.0,'left','peek'),(138.0,-27.5,'right','peek'),
 # arch B
 (144.5,-20.0,'up','peek'),(151.0,-20.0,'up','peek'),(145.5,-31.0,'down','peek'),(149.5,-31.0,'down','peek'),(143.0,-26.0,'left','peek'),(153.0,-25.0,'right','peek'),
 # arch C
 (161.0,-23.0,'up','peek'),(165.5,-23.0,'up','peek'),(163.0,-32.0,'down','peek'),(159.0,-27.0,'left','peek'),(168.0,-27.5,'right','peek'),
 # arch D
 (175.5,-22.0,'up','peek'),(180.0,-22.0,'up','peek'),(177.5,-31.0,'down','peek'),(173.0,-26.0,'left','peek'),(183.0,-26.5,'right','peek'),
]
rows=[''.join(r) for r in G]
for i,r in enumerate(rows): print('%2d %s'%(i,r))
import json; json.dump(rows,open('grid.json','w')); json.dump(EELS,open('eels.json','w'))
print(sum(r.count('o') for r in rows),'orbs')
