# (v1276, Eric: "Also it's no longer sunset so rename the level" ... "Desert"); a phone that has already played it keeps its mark
assert s.count('"Cactus Sunset"')>=5; s=s.replace('"Cactus Sunset"','"Desert"')
R('function portalPlayed(){ try{ return JSON.parse(localStorage.getItem("fungoPlayed")||"[]"); }','function portalPlayed(){ try{ return JSON.parse(localStorage.getItem("fungoPlayed")||"[]").map(n=>n==="Cactus "+"Sunset" ? "Desert" : n); }')
