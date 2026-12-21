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
# ---- OUTSIDE C (119-144): up the kelp and the table coral to the top of the third cave ----
put(35,122,'^'); put(31,121,'oo'); put(35,126,'U'); put(29,124,'=====')
for r in range(20,36): G[r][132]='|'
put(28,128,'ooo'); put(22,130,'o'); put(19,131,'o')
put(21,135,'======'); put(20,136,'oooo'); put(35,138,'U.U'); put(35,142,'^')
# ---- CAVE 3 (145-188): the dark cave. Glowing coral, jellies, eels that strike in the low tunnel, the wreck's chest ----
fill(18,31,145,188)        # the mass; its top (row 17) is the lookout where the big shark comes
fill(32,32,145,147); fill(32,32,186,188)   # mouth lips
fill(26,31,158,175,'.')    # the chamber in the middle, high and dark
fill(32,35,145,188,'.')    # the low tunnel through
put(35,166,'T')            # the sunken chest: the letter sits in it
put(33,166,'5')
put(29,161,'J'[:0]); put(30,170,'J')
put(34,150,'o.o'); put(34,182,'o.o'); put(31,163,'ooo'); put(33,172,'oo')
put(17,151,'o.o.o'); put(17,163,'H'); put(16,157,'oo'); put(16,170,'oo'); put(17,180,'o.o')
# ---- OUTSIDE D (189-213): down and out ----
put(35,192,'U'); put(35,196,'^'); put(31,195,'oo'); put(29,199,'====='); put(28,200,'ooo')
put(35,203,'K'); put(35,207,'U'); put(35,210,'F')
# the eels: x, u (the hole's mouth), which way it comes out, kind (peek: looks and hides; strike: lunges on a beat)
EELS=[
 (31.0,-25.0,'right','peek'),(37.0,-30.0,'down','peek'),(45.0,-28.0,'down','peek'),
 (84.0,-30.0,'down','peek'),(103.0,-30.0,'down','peek'),(98.0,-21.0,'down','peek'),(113.0,-23.0,'left','peek'),(86.0,-23.5,'right','peek'),
 (152.0,-32.0,'down','strike'),(156.0,-32.0,'down','strike'),(179.0,-32.0,'down','strike'),(184.0,-32.0,'down','strike'),
 (158.0,-29.0,'right','peek'),(176.0,-28.5,'left','peek'),(164.0,-26.0,'down','peek'),(171.0,-26.0,'down','peek'),
]
rows=[''.join(r) for r in G]
for i,r in enumerate(rows): print('%2d %s'%(i,r))
import json; json.dump(rows,open('grid.json','w')); json.dump(EELS,open('eels.json','w'))
print(sum(r.count('o') for r in rows),'orbs')
