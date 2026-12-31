#!/usr/bin/env python3
"""Supermarket: one layout -> the tiles he walks (level_market.js) and the params the Blender world and the game rules read.
x = column, row = down. A surface's 'top' is the row whose upper edge he stands on."""
import json, os
W, H = 324, 62
g = [['.']*W for _ in range(H)]
def solid(c0, c1, top, thick=4):
    for c in range(c0, c1+1):
        for r in range(top, min(H, top+thick)): g[r][c] = '#'
def put(c, r, ch): g[r][c] = ch
def orbs(cs, r):
    for c in cs: put(c, r, 'o')
P = {"W": W, "H": H, "sections": [], "walk": [], "rollers": [], "ice": [], "belt": None, "signs": []}
def sec(kind, c0, c1, top, **k):
    d = {"kind": kind, "c0": c0, "c1": c1, "top": top}; d.update(k); P["sections"].append(d); return d

# ---- A. apples: the start ----
solid(3, 24, 44); sec("apples", 3, 24, 44)
put(6, 42, 'P'); orbs([11, 13, 15, 19, 21], 42)
# ---- B. the orange pyramid: oranges roll down it at him ----
steps = [(28,31,44),(32,35,42),(36,39,40),(40,43,38),(44,49,36),(50,53,38),(54,57,40),(58,61,42),(62,65,44)]
for c0, c1, t in steps: solid(c0, c1, t, 4 + (44-t))
sec("oranges", 28, 65, 44, steps=steps)
P["rollers"].append({"kind": "orange", "x": 47.0, "row": 36, "dir": -1, "r": 1.0, "v": 4.6, "every": 2.9, "x0": 26, "x1": 50, "bag": [46.5, 49.5],
                     "H": 4.0, "path": [[47, 36], [39, 40], [33, 42], [37, 40]]})
orbs([33, 37, 41], 36); orbs([45, 48], 33); put(47, 31, '1'); orbs([52, 56, 60], 35)
# ---- C. bananas, grapes, a pineapple ----
# (Eric: "Bananas are hung ... climb a banana and jump to a new bunch") a chrome banana tree: bunches hung on hooks at
# rising heights, each one a climb ('|'), the next a jump away; the letter over the highest; a pineapple crate after
# (Eric: "No ground under banana just death if fall") nothing under the bunches but the store floor far below
HANG = [[69, 32, 9], [74, 29, 8], [79, 26, 8], [84, 29, 8]]            # [column, hook row, rows of bunch under it]
sec("bananas", 69, 94, 44, hang=HANG, pole=76.5, pine=[89, 94, 40])
for c, hk, n in HANG:
    for r in range(hk + 1, hk + 1 + n): put(c, r, '|')
solid(89, 94, 40, 22)                                                   # a stack of pineapple crates up from the floor
solid(88, 90, 40, 4)
orbs([71], 35); orbs([76], 32); orbs([81], 29); put(79, 24, '2'); orbs([86], 32); orbs([91, 92], 38)
# ---- D. watermelons ----
solid(99, 128, 45, 3)
melons = [[100, 107, 43], [109, 117, 42], [119, 126, 43]]
for c0, c1, t in melons:
    solid(c0, c1, t+1, 2); solid(c0+1, c1-1, t, 2)
sec("melons", 99, 128, 45, melons=melons)
orbs([103, 105], 41); orbs([112, 114], 39); orbs([122, 124], 41)
# ---- E. the veg rack: cabbages, then tiers the onions roll down ----
solid(132, 147, 44); solid(148, 153, 44); solid(154, 159, 42, 6); solid(160, 165, 40, 8); solid(166, 178, 38, 10)
sec("veg", 132, 178, 44, cabb=[132, 147, 44], tiers=[[148,153,44,"tomato"],[154,159,42,"potato"],[160,165,40,"onion"],[166,178,38,"onion"]])
P["rollers"].append({"kind": "onion", "x": 170.0, "row": 38, "dir": -1, "r": 0.8, "v": 5.0, "every": 2.9, "x0": 130, "x1": 172, "bag": [171, 177], "H": 4.0, "path": [[170, 38], [162, 40], [152, 44], [143, 44], [140, 42]], "big": {"kind": "cabbage", "r": 1.6, "v": 3.6, "nth": 4}})
orbs([135, 138, 141, 144], 42); orbs([150, 152], 42); orbs([156, 158], 39); orbs([162, 164], 37); put(168, 34, '3'); orbs([174, 176], 36)
# ---- the hanging scale between the rack and the freezer ----
# (Eric: "you should ride this scale down and if you don't jump off you get transported in a fall") its pan is a platform
# the game moves: no tiles; it rests at row 39 and sinks under him past the freezer's rim (41) until it gives way
P["scale"] = {"c0": 181, "c1": 183, "row": 39, "drop": 7.0}; orbs([182], 36)
# ---- F. the freezer chest ----
# (Eric: "glass enclosed ... It needs to be open and go in. Have enough depth to add some sort of challenge later")
# an open island freezer, glass on all four sides: he gets up on its end wall, drops in onto the frozen floor ten rows
# down, and climbs out up stacked boxes at the far end. The well (cols 188-239, rows 37-46) is room for a challenge.
solid(186, 187, 37, 25); solid(240, 241, 37, 25)                    # the end walls (their tops he stands on)
solid(188, 239, 47, 15)                                              # the frozen floor
STAIRS = [[228, 231, 44], [232, 235, 41], [236, 239, 39]]           # boxes stacked to climb out
for a_, b_, t in STAIRS: solid(a_, b_, t, 47 - t)
# (Eric: "this Dino nuggets box propped up ... the frozen Dino nuggets rip and come popping out as little enemies")
sec("freezer", 186, 241, 37, rail=37, floor=47, stairs=STAIRS, dino={"x": 214.0, "d": 5.2, "yaw": 0.0, "W": 10.4, "H": 10.8, "D": 3.6})
P["ice"].append({"x0": 188, "x1": 240})
orbs([192, 196, 200, 204, 208], 45); orbs([212, 216, 220], 44); put(216, 41, '4'); orbs([224], 45); orbs([230], 42); orbs([234], 39); orbs([238], 37)
# ---- G. the checkout: the belt carries him and the groceries to the scanner ----
solid(245, 247, 44); solid(248, 297, 44); solid(298, 305, 44); solid(306, 320, 44); solid(319, 321, 36, 12)      # the register stand closes the lane's end
sec("checkout", 245, 320, 44, belt=[248, 297], scan=[298, 305], bag=[309, 316], stand=[319, 321, 36])
P["belt"] = {"x0": 248, "x1": 298, "row": 44, "v": 2.0, "gap": [7.5, 10.5],
             "items": [["soda", 1.8, 3.2], ["eggs", 7.6, 1.8], ["bread", 7.0, 2.8], ["cereal", 8.0, 1.4], ["can", 1.8, 2.7], ["milk", 6.8, 2.5], ["cheese", 3.4, 1.9], ["soda", 1.8, 3.2], ["jar", 2.2, 3.0]],
             "bagAt": [312.5, 6.0]}
orbs([256, 264, 272, 280, 288], 39); put(276, 37, '5'); orbs([301, 303], 42)
put(314, 42, 'F')
P["start"] = [6, 42]; P["portal"] = [314, 42]

rows = [''.join(r) for r in g]
out = os.path.join(os.path.dirname(__file__), '..', 'out')
json.dump(P, open(os.path.join(out, 'market_params.json'), 'w'))
js = "/* MK_BEGIN Supermarket: written by market/tools/gen_level.py (the same layout builds the Blender world) */\n"
js += "const LEVEL_MARKET = [\n" + ",\n".join('"%s"' % r for r in rows) + "\n];\n"
js += "const MK_PARAMS = " + json.dumps(P, separators=(',', ':')) + ";\n/* MK_END */\n"
open(os.path.join(out, 'level_market.js'), 'w').write(js)
print(len(js), 'bytes;', sum(r.count('o') for r in rows), 'orbs')
for r in rows[30:48]: print(r)
