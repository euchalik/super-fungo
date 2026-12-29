# The Airplane level's layout, shared by the level map (level.py) and the Blender scene.
# Tile units (1 tile = 4 cm): x along the cabin toward the nose, z up from the cabin floor, y depth away from the aisle.
import math
GR=48; H=52; W=350            # first floor row, rows, columns
# x runs across the plane from the left wall to the right one; the row faces us; y goes back toward the tail; z up
B=[2,60,118]; P=14; BW=44; SEATS=[b+P*k for b in B for k in range(3)]   # three blocks of three seats, two aisles; the outer blocks stand right against the window walls
def sc(i): return SEATS[i]+7.7          # a seat's middle; its left divider (armrest) stands on columns SEATS[i], +1
CUSH=12; ARM=15; TOP=28; WL=2; WR=162   # cushion, armrest and seat-top heights; the walls
VWIDE={1:1,3:3,5:3}           # (v1243) thick cloth: columns to each side of its middle he can climb on, his back to us; the cords are thin, he climbs those from the side
VINES={1:'scarf',3:'hoodie',5:'plaid',7:'phones',8:'strap'}   # hung over these seats' fronts: the way up to the tops
BELTS=[B[0]+BW,B[1]-1,B[1]+BW,B[2]-1]       # belts hanging off the aisle sides: the way up from the floor
BELT0=15                                # and one off the front of the very first seat, by the window, where he starts
STEP={0:'duffel',2:'bottle',4:'pillow',5:'books',6:'laptop',8:'pack'}
FEET=[1,2,4,5,6,8]                      # seats that feet come in under, from the row behind
CASE=(50,56,14); CART=(105,117,25)      # a carry-on in the first aisle, the drinks cart in the second
WINZ=(21.5,31); WINY=4.5; WINP=13; PORT=(160.5,28.5)
PERCH=[(136,138,17,1.41),(150,153,18,1.72)]   # (v1250) columns, height and depth of two small tops: the headphones' band (seat 7), the camera (window seat)
BINS=[(2,34),(58,106)]; ZB=39; TOWEL=(27,32,29)   # (v1251) the two open bins (columns he can stand on), their floor; the towel hanging from the first one: columns, where it ends
THINGS=[(7,17,3),(21,27,3),(83,93,3),(99,102,2)]   # in them: suitcase, hat box, old suitcase, rolled mat (columns, height)
PX=[8,18.2,28.4]+[sc(3),sc(4),sc(5)]+[135.8,146,156.2]   # where the lamps and nozzles sit under the bins
CUP=(158.5,-.35,4)             # (v1244) the trampoline cup on the last cushion: middle, depth, height; it throws him up to the portal
def xcs(z): return 3.45-2.0*(z-11)/17   # the back's lean, in the seat's own frame
# ---- the wing: the lane runs along the chord near the root; trailing edge on the left
WTE=206; WCH=110; WZ=12       # trailing edge x, chord, height of the trailing edge
def wing_top(x):
    u=(x-WTE)/WCH
    if u<0 or u>1: return None
    s=1-u; yt=5*.125*(.2969*math.sqrt(s)-.126*s-.3516*s*s+.2843*s**3-.1036*s**4); cam=.02*(1-(2*u-1)**2)*1.2
    return WZ+5.8*u+(yt+cam)*WCH
def wing_bot(x):      # (v1239) a thin wing, so the land shows under it
    u=(x-WTE)/WCH; s=1-u; yt=5*.125*(.2969*math.sqrt(s)-.126*s-.3516*s*s+.2843*s**3-.1036*s**4); return WZ+5.8*u+(yt*.34+.02*(1-(2*u-1)**2)*.8)*WCH
SPOIL=[]                      # (v1239) no raised panels: a clean wing
NAC=dict(x0=292,x1=345,cz=-6.5,r=14.5)   # the engine: from, to (lip), axis height, radius
def nac_top(x):
    a=NAC; t=(x-a['x0'])/(a['x1']-a['x0'])
    if t<0 or t>1: return None
    r=a['r']*(0.80+0.20*math.sin(min(1,t/0.62)*math.pi/2)) if t<0.62 else a['r']*(1-0.10*((t-0.62)/0.38)**2)
    if t>0.93: r-=a['r']*0.16*((t-0.93)/0.07)**2
    return a['cz']+r
PYL=(304,330)                 # the pylon's top runs from the wing's underside ahead to the engine
WARR=(232,)                   # where he arrives on the wing
GATE=341
