# orbs.py : (v1254, Eric: "Relay all orbs in the level and make it make sense for jumping or crawling or showing a place to climb or swing") every orb belongs to a move he makes there.
# [name, [[x, z of its middle], ...]] ; a run and jump rises 3.85 tiles and carries him 5.9 (measured); his middle is .7 above his feet
import math      # the drops are his real falls, taken from the running game (tr.js)
from spec import *
R=[]; F=.7; JP=((.95,2.15),(2.95,3.85),(4.95,1.55))
def go(n,*p): R.append([n,[[round(x,2),round(min(z,45.2) if z>41 else z,2)] for q in p for x,z in q]])
def line(x0,x1,z,n): return [(x0+(x1-x0)*i/max(1,n-1),z+F) for i in range(n)]
def arc(x,z,d=1,a=0,b=3): return [(x+d*u,z+v+F) for u,v in JP[a:b]]
def col(x,z0,z1,n): return [(x,z0+(z1-z0)*i/(n-1)) for i in range(n)]
def swing(cx,cz,r,a0,a1,n): return [(cx+r*math.sin(math.radians(a0+(a1-a0)*i/(n-1))),cz-r*math.cos(math.radians(a0+(a1-a0)*i/(n-1)))) for i in range(n)]
G5=(1.4,5.6,9.8,14.0)
# --- the floor: crawl along, hop the resting shoes, up the belts
go('floor 1',line(7.5,12.5,0,3)); go('strap up',[(15.5,z) for z in (2.2,5.2,8.2,11.0)])
go('floor 1b',arc(19.6,0),line(28.5,34.5,0,3),arc(37.8,0)); go('belt 1',[(46.5,z) for z in G5])
go('belt 2',[(59.5,z) for z in G5]); go('pack',arc(60.6,0,1,0,2),line(66,68.6,3,2)); go('floor 2',line(72.5,75.5,0,2),arc(77.6,0),line(86,93,0,3),arc(95.8,0)); go('belt 3',[(104.5,z) for z in G5])
go('belt 4',[(117.5,z) for z in G5]); go('floor 3',arc(121.6,0),line(130,133,0,2),line(137.6,140.4,2,2),line(143.4,143.4,0,1))
# --- across the cushions: over the dividers, up what hangs from the tops
go('seat 1',line(7.5,11,15,2)); go('seat 2',arc(13.9,12)); go('scarf up',col(23.5,14.2,26.6,5)); go('seat 3',arc(27.9,12),line(36,39,14,2),[(43,13.4)])
go('to the case',arc(45.7,15,1,1,3),line(52,54.6,14,2),arc(55.4,14)); go('hoodie up',col(67.5,17.2,26.6,4)); go('seat 5',arc(71.6,12),line(80.6,83.6,15,2)); go('seat 6',arc(85.9,12)); go('plaid up',col(95.5,17.2,26.6,4)); go('seat 6b',arc(100.0,12,1,0,2))
go('seat 7',line(123.5,128.5,13,3),arc(129.7,12.6)); go('cord up',col(139.5,14.4,26.4,5)); go('seat 8',arc(143.4,12)); go('strap 8 up',col(153.5,20.0,26.6,3)); go('cup up',[(158.6,18.2),(158.9,20.6),(159.3,23),(159.8,25.4),(160.2,27.8)])
# --- the seat tops
go('tops 1',line(19,7,28,4)); go('tops 1b',line(27,33,28,3)); go('towel up',col(37.9,31,39,4)); go('into the bin',[(36.2,40.7),(34.3,40.2)]); go('tops 1c',line(42,44.6,28,2)); go('down to the case',[(46.7,26.0),(48.0,21.8),(49.2,17.4)])
go('tops 2',line(63,63,28,1),line(71,71,28,1),arc(72.2,28),line(81,84,28,2),arc(86.2,28),line(98.5,101.5,28,2)); go('down to the cart',[(103.9,27.3)],line(108.5,115,25,3)); go('up off the cart',arc(114.9,25,1,0,2)); go('tops 3',line(122.5,128.5,28,3),arc(130.2,28),line(144,144,28,1),arc(146.2,28),line(156,158.6,28,2))
# --- the bins, and the swing over the aisle between them
go('bin 1',line(31.2,31.2,39,1),arc(29.8,39,-1,0,2),line(24.5,24.5,42,1),arc(21.6,42,-1,0,3),line(14.5,8.8,42,3)); go('swing',swing(40.2,47.2,5.3,-52,52,4),swing(50.0,47.2,5.3,-52,52,4)); go('land',[(57.4,41.8)])
go('bin 2',line(61,77,39,5),arc(80.0,39,1,0,2),line(86,90.5,42,2),arc(95.6,39),line(105,105,39,1)); go('down from the bin',[(108.7,38.6),(110.2,35.1),(111.5,30.9)])
ALL=[p+[i] for i,(n,L) in enumerate(R) for p in L]
