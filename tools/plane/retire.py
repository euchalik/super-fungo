# (v1284, Eric: "Remove/hide the canopy, clay climb, climb 3D, clay beach. Maybe they are saved to [git] but not in the game anymore"): out of the picker and out of every portal's draw. The levels stay in the code; take the words away here to bring one back
for _n in ("Canopy 3D","Climb 3D","Clay Climb","Clay Beach","The Canopy"):
    _i=s.index('const LEVELS = ['); _j=s.index('{ name:"%s",'%_n,_i); s=s[:_j]+'{ name:"%s", cut:true, hidden:true,'%_n+s[_j+len('{ name:"%s",'%_n):]
R('if(i===levelIdx || !M.three || M.hidden) return; any.push(i);','if(i===levelIdx || !M.three || M.hidden || M.cut) return; any.push(i);')
R('filter(i=>i!==pi && i!==levelIdx && LEVELS[i].three)','filter(i=>i!==pi && i!==levelIdx && LEVELS[i].three && !LEVELS[i].hidden && !LEVELS[i].cut)')
R('if(LEVELS[levelIdx] && !LEVELS[levelIdx].three){ const g','if(LEVELS[levelIdx] && (!LEVELS[levelIdx].three || LEVELS[levelIdx].cut)){ const g')
