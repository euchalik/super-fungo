W,H=150,42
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
# ---- OUTSIDE C (119-149): the finale ----
put(35,122,'^'); put(31,121,'oo'); put(35,127,'U.U'); put(29,125,'======'); put(28,126,'oooo')
put(35,133,'K'); put(30,133,'o'); put(26,134,'=====');  put(25,135,'ooo'); put(24,136,'5')
put(35,141,'U'); put(35,146,'F')
rows=[''.join(r) for r in G]
for i,r in enumerate(rows): print('%2d %s'%(i,r))
import json; json.dump(rows,open('grid.json','w'))
print(sum(r.count('o') for r in rows),'orbs')
