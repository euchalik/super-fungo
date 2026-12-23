/* ---------- (v1016-v1018, Eric: "I kinda want to make a Mario 3 like game" / "I don't want you to lift anything. I want the style" /
   "Match key aesthetic elements to Mario 3. Not generic game." / v1018: "Remove super jump and power indicator ... Creat a jump lasso
   pose. Great a standing lasso pose. Create an entire world map ... Create a variety of level types for own world map. Create some new
   enemies like squirrel who throws nuts ... Mushrooms are boring. Create a Mario 3 inspired level songs.")
   FUNGO WORLD: the second game on the 8-bit console, started from the third line of its title screen. This file is loaded by the page
   (fw_game.js); the page calls fwStart / fwTick / fwRender / fwRetry and holds its state in R8.fw.
   A whole world on a board map (six stops, two houses, a fortress that opens the lock, a castle), eight levels of seven kinds (plains,
   hills, cave, sky, sand, ice, fortress), creatures of his woods (snail, frog, squirrel that throws acorns, hedgehog, bee, bat, ember),
   its own tunes on the console's four voices. Moves: A jumps as in Mario 3 (its numbers); B runs and throws the lasso.
   His sprite is Eric's own (models/fw_hero.png: idle, walk, walk, jump, and two lasso frames made from those). Art: s3/art2.py. ---------- */
const FW={ t:null, h:null, l:null, ok:0 };
const FW_AT={"gtop":[0,0,16,16],"gfill":[17,0,16,16],"big_pink":[34,0,48,48],"big_blue":[83,0,48,48],"big_green":[132,0,48,48],"big_white":[181,0,48,48],"qb0":[230,0,16,16],"qb1":[0,49,16,16],"qb2":[17,49,16,16],"used":[34,49,16,16],"brick":[51,49,16,16],"wood":[68,49,16,16],"logTop":[85,49,32,16],"logBody":[118,49,32,16],"orb0":[151,49,12,14],"orb1":[164,49,12,14],"orb2":[177,49,12,14],"orb3":[190,49,12,14],"bushBig":[0,66,98,64],"bushMed":[99,66,58,40],"bushS":[158,66,16,10],"cloud2":[175,66,42,24],"cloud3":[0,131,58,24],"cardFrame":[59,131,26,28],"arrowOff":[86,131,7,7],"arrowOn":[94,131,7,7],"orbS":[102,131,8,8],"clock":[111,131,8,8],"heart":[120,131,8,8],"mGround":[129,131,16,16],"mPathH":[146,131,16,16],"mPathV":[163,131,16,16],"mPathX":[180,131,16,16],"mLv1":[197,131,16,16],"mLv2":[214,131,16,16],"mLv3":[231,131,16,16],"mStart":[0,160,16,16],"mDone":[17,160,16,16],"mLock":[34,160,16,16],"mHouse":[51,160,16,16],"mBush0":[68,160,16,16],"mBush1":[85,160,16,16],"mRock":[102,160,16,16],"mWater":[119,160,16,16],"gtop_cave":[136,160,16,16],"gfill_cave":[153,160,16,16],"gtop_sand":[170,160,16,16],"gfill_sand":[187,160,16,16],"gtop_ice":[204,160,16,16],"gfill_ice":[221,160,16,16],"gtop_fort":[238,160,16,16],"gfill_fort":[0,177,16,16],"big_gray":[17,177,48,48],"cloud_l":[66,177,16,16],"cloud_m":[83,177,16,16],"cloud_r":[100,177,16,16],"plank":[117,177,48,8],"cactus0":[166,177,16,16],"cactus1":[183,177,16,16],"heartBig":[200,177,13,12],"ltr":[214,177,14,14],"cAcorn":[229,177,12,12],"cShoe":[242,177,12,12],"spikes":[0,226,16,16],"lava0":[17,226,16,16],"lava1":[34,226,16,16],"ring":[51,226,14,14],"squirrel0":[66,226,20,22],"squirrel1":[87,226,20,22],"acorn":[108,226,8,8],"snail0":[117,226,16,16],"snail1":[134,226,16,16],"hedge0":[151,226,16,16],"hedge1":[168,226,16,16],"bee0":[185,226,16,16],"bee1":[202,226,16,16],"frog0":[219,226,16,16],"frog1":[236,226,16,16],"bat0":[0,249,16,16],"bat1":[17,249,16,16],"bat2":[34,249,16,16],"ember":[51,249,16,16],"dune":[68,249,84,36],"snowhill":[153,249,76,32],"stal":[230,249,8,8],"mLv4":[239,249,16,16],"mLv5":[0,286,16,16],"mLv6":[17,286,16,16],"mFort":[34,286,16,16],"mCastle":[51,286,16,16],"mWater0":[68,286,16,16],"mWater1":[85,286,16,16],"mTree0":[102,286,16,16],"mTree1":[119,286,16,16],"mFlower0":[136,286,16,16],"mFlower1":[153,286,16,16],"mHill":[170,286,16,16],"mDot":[187,286,8,8],"mBridge":[196,286,16,16],"mHero0":[213,286,19,26],"mHero1":[233,286,19,26],"curt":[0,313,16,8],"curtHem":[17,313,16,8],"mStar":[34,313,5,5],"kbb":[40,313,25,20],"knk":[66,313,22,19],"dzStar":[89,313,5,5],"nb":[95,313,16,16],"sw0":[112,313,16,16],"sw1":[129,313,16,6],"spore4":[146,313,4,4],"knob":[151,313,16,8],"cardBk":[168,313,20,27],"mCard":[189,313,16,16]};
function fwLoad(){ if(FW.t) return; FW.robo=new Image(); FW.robo.src="models/fw_robo.png?v=1159";   /* (v1160) not FW.rb: that is the rainbow-sneaker sheet cache */ FW.t=new Image(); FW.t.onload=()=>{ FW.ok|=1; }; FW.t.src="models/fw_tiles.png?v=1131"; FW.h=new Image(); FW.h.onload=()=>{ FW.ok|=2; }; FW.h.src="models/fw_hero.png?v=1045"; FW.l=new Image(); FW.l.onload=()=>{ FW.ok|=4; }; FW.l.src="models/fw_logo.png?v=1031"; }
function fwT(g,n,x,y){ const a=FW_AT[n]; g.drawImage(FW.t,a[0],a[1],a[2],a[3],Math.round(x),Math.round(y),a[2],a[3]); }
/* (v1049) the bosses at 2x: each of his pixels a 2 x 2 block */
function fwT2(g,n,x,y,flip){ const a=FW_AT[n], X=Math.round(x), Y=Math.round(y); g.save(); g.translate(flip ? X+a[2]*2 : X,Y); g.scale(flip ? -2 : 2,2); g.drawImage(FW.t,a[0],a[1],a[2],a[3],0,0,a[2],a[3]); g.restore(); }
function fwTF(g,n,x,y,flip){ const a=FW_AT[n], X=Math.round(x), Y=Math.round(y); if(!flip){ g.drawImage(FW.t,a[0],a[1],a[2],a[3],X,Y,a[2],a[3]); return; } g.save(); g.translate(X+a[2],Y); g.scale(-1,1); g.drawImage(FW.t,a[0],a[1],a[2],a[3],0,0,a[2],a[3]); g.restore(); }
/* his frames, 32 x 36 cells: 0 idle, 1 2 walk, 3 jump, 4 standing lasso throw, 5 lasso in the air. x, y = the middle of his feet */
function fwHero(g,f,x,y,flip,hh){ const X=Math.round(x), Y=Math.round(y), H=hh||36, SH=FW.sheet||FW.h; if(flip){ g.save(); g.translate(X+16,Y-H); g.scale(-1,1); g.drawImage(SH,f*32,0,32,36,0,0,32,H); g.restore(); } else g.drawImage(SH,f*32,0,32,36,X-16,Y-H,32,H); }
/* (v1130) his rainbow sneakers: his own frames, only the white of his shoes (white pixels in the bottom rows of each cell) coloured, the
   colour stepping round the rainbow; no other pixel touched */
function fwRbSheet(k){ if(!FW.rb){ FW.rb=[]; const C=[[248,56,40],[248,152,24],[248,224,72],[72,200,72],[72,184,248],[160,96,248]], src=FW.h, w=src.width, h=src.height;
    for(const c of C){ const cv=document.createElement("canvas"); cv.width=w; cv.height=h; const x=cv.getContext("2d"); x.drawImage(src,0,0); const id=x.getImageData(0,0,w,h), d=id.data;
      for(let y=0;y<h;y++){ if(y%36<27) continue; for(let xx=0;xx<w;xx++){ const i=(y*w+xx)*4; if(d[i+3]>200 && d[i]>235 && d[i+1]>235 && d[i+2]>235){ d[i]=c[0]; d[i+1]=c[1]; d[i+2]=c[2]; } } }
      x.putImageData(id,0,0); FW.rb.push(cv); } } return FW.rb[k]; }
function fwTxt(g,s,x,y,c){ rgmText8(g,String(s),Math.round(x),Math.round(y),1,c||"#fcfcfc"); }
/* ----- the map. S start, 1-6 levels, F fortress, K castle, H a house (one more life, once), L the lock the fortress opens, + a turn, - | path, = a bridge -----
   FW_DECO, same grid (15 x 9): t tree, f flowers, h hill, r boulders, w water. (v1020, Eric: "Remake map. Looks like shit": scenery now stands in fields, a river winds to a lake with a grassy bank, bridges, round markers at the turns, flat ground, after a close look at the Mario 3 maps) */
const FW_MAP=["...............",
              ".S-1-+-2-=-3-+.",
              ".....|.......|.",
              ".H---+-=-N.4-+.",
              "...........|...",
              ".F---+-5-=-+-H.",
              ".....|.........",
              ".....L-6-=-K...",
              "..............."];
const FW_DECO=["ttt..ttt.w.tttt",
               "t........w....t",
               "tttt..twwwttt.t",
               "t.....tw..t...t",
               "rr.ttttwww..hht",
               "r........w....t",
               "rrr.t.tt.w.fwww",
               ".rr.t....w..www",
               "..rr.ttt.wwwwww"];
const FW_FKEY=(()=>{ for(let r=0;r<FW_MAP.length;r++){ const c=FW_MAP[r].indexOf("F"); if(c>=0) return c+","+r; } return ""; })();
/* ----- the kinds of place ----- */
const FW_TH={
  plains:{ sky:"#b0f8f0", g:"", song:"plains" },
  cave:{ sky:"#080818", g:"_cave", song:"cave", dark:1 },
  sky:{ sky:"#68b0fc", g:"", song:"sky" },
  sand:{ sky:"#fce4a0", g:"_sand", song:"dunes" },
  ice:{ sky:"#c8dcfc", g:"_ice", song:"ice", ice:1 },
  fort:{ sky:"#000000", g:"_fort", song:"fort", lava:1, dark:1 },
  bonus:{ sky:"#000000", g:"_cave", song:"cave", dark:1 } };
/* ----- the levels. Columns and rows are tiles; the ground's top is row 10.
   ground [c0,c1]; hi [c0,c1,topRow]; ceil [c0,c1,bottomRow]; big [c,r,w,h,colour] (stand on top, jump up through); cl [c,r,w] a cloud to
   stand on; mv [c,r,ax,ay,seconds] a plank that swings ax, ay pixels either way; blocks [c,r,"?"|"B"|"W"]; haz [c,r] cactus or spikes;
   logs [c,h]; orbs [c,r]; pegs [c,r] lasso rings; en [kind,c,r]: s snail, f frog, q squirrel, g hedgehog (on the ground: r = the row
   they stand on, left out = the ground there), b bee (r = its height), t bat (r = where it hangs), e ember (r = how high it leaps);
   bush [kind,c]: B M S bushes, D dune, N snow hill; cloud [kind,c,r]; stal [c,r] ----- */
const FW_LV={
  "1":{ th:"plains", w:128, ground:[[0,37],[41,75],[82,127]], hi:[[100,111,8]],
    big:[[10,5,3,5,"blue"],[8,7,3,3,"pink"],[14,8,4,2,"green"],[46,6,3,4,"white"],[44,8,3,2,"pink"],[50,7,4,3,"green"],[62,4,3,6,"blue"],[60,7,3,3,"green"],[66,8,3,2,"pink"],[88,7,4,3,"pink"],[93,5,3,5,"white"]],
    pipes:[[24,8,"1b"],[83,8,null]], sws:[[54,9]], hooks:[[61,1.9]],
    blocks:[[18,6,"?"],[19,6,"?"],[26,6,"B"],[27,6,"R"],[28,6,"B"],[27,2,"?"],[35,6,"I"],[55,6,"B"],[56,6,"B"],[57,6,"?"],[58,6,"B"],[53,3,"B"],[54,3,"B"],[55,3,"B"],[56,3,"B"],[57,3,"B"],[58,3,"B"],[59,3,"B"],[70,6,"?"],[85,6,"?"],[104,4,"B"],[105,4,"?"],[106,4,"B"],[22,9,"W"],[97,9,"W"],[98,9,"W"],[98,8,"W"]],
    logs:[[32,2],[72,3],[114,2]],
    orbs:[[10,3],[11,3],[12,3],[15,6],[16,6],[38,6],[39,5],[40,6],[47,4],[48,4],[51,5],[52,5],[63,2],[64,2],[76,5],[77,4],[78,3],[79,3],[80,4],[81,5],[89,5],[90,5],[94,3],[101,6],[102,6],[108,6],[109,6]],
    pegs:[[78.5,1.6]],
    en:[["s",21],["s",30],["q",52,7],["f",36],["s",59],["g",68],["b",39,4],["s",86],["q",94,5],["f",107,8],["g",118]],
    bush:[["B",0],["S",17],["S",18],["S",19],["M",34],["S",43],["B",56],["S",70],["M",84],["S",96],["B",116]], cloud:[[3,6,1],[2,20,2],[3,33,1],[2,45,3],[3,58,1],[2,74,2],[3,90,1],[2,104,2]],
    goal:120 },
  "2":{ th:"plains", w:136, ground:[[0,21],[30,45],[58,70],[82,96],[104,135]], hi:[[36,45,8],[88,96,7]],
    big:[[6,6,3,4,"green"],[10,4,3,6,"pink"],[14,7,4,3,"blue"],[22,7,3,3,"white"],[26,6,3,2,"green"],[47,6,3,2,"pink"],[52,5,3,2,"blue"],[62,5,3,5,"white"],[60,8,3,2,"green"],[66,7,3,3,"pink"],[72,6,3,2,"green"],[77,5,3,2,"blue"],[98,6,3,2,"white"],[108,6,4,4,"blue"],[106,8,3,2,"pink"]],
    blocks:[[4,6,"?"],[18,3,"?"],[32,6,"B"],[33,6,"?"],[34,6,"B"],[40,4,"?"],[64,2,"?"],[85,3,"B"],[86,3,"?"],[87,3,"B"],[114,6,"?"],[115,6,"B"],[116,6,"R"],[92,6,"W"],[93,6,"W"],[19,9,"N"]],
    logs:[[42,2],[68,2],[118,3]],
    orbs:[[7,4],[8,4],[11,2],[12,2],[15,5],[16,5],[23,5],[24,5],[27,4],[48,4],[49,4],[53,3],[54,3],[73,4],[74,4],[78,3],[79,3],[99,4],[100,4],[109,4],[110,4],[75.5,1],[50.5,1],[101,2],[102,2]],
    pegs:[[50.5,1.2],[76,1.2],[100,1.4]],
    en:[["s",9],["q",11,4],["g",17],["f",20],["s",31],["q",38],["b",25,3],["b",55,3],["s",61],["g",69],["f",84],["q",90],["b",80,3],["s",106],["g",112],["f",122]],
    bush:[["M",0],["S",19],["B",30],["S",59],["M",62],["S",83],["B",104],["S",124],["S",125]], cloud:[[2,5,2],[3,18,1],[2,34,3],[3,49,1],[2,66,2],[3,82,1],[2,95,3],[3,112,1]],
    goal:128 },
  "3":{ th:"cave", w:128, ground:[[0,20],[25,44],[50,63],[70,90],[96,127]], hi:[[30,36,8],[54,58,7],[76,80,8],[104,110,8]],
    ceil:[[0,119,1],[38,44,3],[82,88,4]], big:[],
    blocks:[[8,6,"?"],[9,6,"?"],[16,6,"B"],[17,6,"?"],[33,4,"?"],[56,3,"?"],[72,6,"R"],[26,6,"I"],[73,6,"B"],[74,6,"?"],[100,6,"?"],[107,4,"?"],[12,9,"W"],[13,9,"W"],[13,8,"W"]],
    logs:[],
    orbs:[[5,8],[6,8],[21,6],[22,5],[23,5],[24,6],[31,6],[32,6],[34,6],[45,6],[46,5],[47,5],[48,5],[49,6],[55,5],[57,5],[65,5],[66,6],[67,6],[68,5],[77,6],[78,6],[91,6],[92,5],[93,5],[94,5],[95,6],[105,6],[106,6],[112,8],[113,8],[114,8]],
    pegs:[[66.5,3]],
    en:[["s",10],["t",15,2],["s",18],["g",28],["t",34,2],["s",41],["f",52],["g",61],["t",73,2],["s",78],["s",85],["t",86,5],["f",98],["g",102],["s",108],["t",112,2],["g",116]],
    bush:[], cloud:[], stal:[[6,2],[20,2],[27,2],[51,2],[62,2],[71,2],[97,2],[111,2],[46,2],[93,2]],
    goal:120 },
  "4":{ th:"sky", w:136, ground:[[0,10],[74,84],[118,135]], hi:[],
    big:[[41,7,3,5,"blue"],[46,5,3,7,"pink"]],
    cl:[[13,9,4],[19,8,3],[24,7,4],[35,6,4],[58,8,4],[64,7,3],[69,6,3],[87,8,3],[97,5,4],[103,7,3]],
    mv:[[30,7.5,0,24,3],[51,9.5,40,0,4],[92,6.5,0,30,3.4],[110,8.5,36,0,3.6]],
    blocks:[[5,6,"?"],[26,3,"?"],[37,2,"?"],[60,4,"?"],[78,6,"?"],[79,6,"B"],[80,6,"?"],[99,1,"?"],[124,6,"?"]],
    logs:[],
    orbs:[[11,7],[12,6],[17,6],[18,5],[22,5],[23,4],[28,5],[29,5],[30,4],[31,4],[33,4],[34,3],[39,4],[40,4],[44,3],[45,2],[50,7],[52,7],[54,7],[56,7],[52,3],[53.5,3.5],[55,3],[62,5],[63,4],[67,4],[68,3],[72,6],[73,7],[85,6],[86,6],[90,5],[91,4],[95,3],[96,2],[101,4],[102,4],[106,5],[107,5],[108,6],[114,6],[116,7]],
    pegs:[[53.5,1.6]],
    en:[["b",16,6],["b",22,4],["b",33,3],["q",47,5],["b",62,5],["s",77],["q",82],["b",90,4],["b",100,2],["b",107,4],["s",126]],
    bush:[["S",2],["M",119]], cloud:[[3,4,2],[2,12,1],[3,22,2],[2,31,1],[3,40,3],[2,50,5],[3,60,2],[2,71,1],[3,80,3],[2,90,1],[3,100,8],[2,110,2],[3,122,2],[2,16,10],[3,36,10],[2,66,10],[3,94,10]],
    goal:128 },
  "5":{ th:"sand", w:128, ground:[[0,30],[34,58],[63,92],[97,127]], hi:[[14,19,8],[20,24,6],[44,50,8],[70,78,7],[79,84,8],[104,108,8]],
    big:[[5,7,3,3,"white"],[40,6,3,4,"pink"],[55,7,3,3,"green"],[86,6,3,4,"blue"],[110,7,3,3,"pink"]],
    haz:[[9,9],[27,9],[38,9],[53,9],[66,9],[88,9],[100,9],[114,9],[115,9],[47,7]],
    pipes:[[80,6,"5b"],[104,6,null]], hooks:[[43,3]],
    blocks:[[11,6,"?"],[12,6,"?"],[28,6,"B"],[29,6,"R"],[36,6,"?"],[46,4,"?"],[64,6,"?"],[100,6,"I"],[65,6,"B"],[72,3,"?"],[90,6,"?"],[98,6,"?"],[99,6,"B"],[106,4,"?"]],
    logs:[],
    orbs:[[6,5],[7,5],[15,6],[16,6],[21,4],[22,4],[23,4],[31,6],[32,5],[33,6],[41,4],[42,4],[45,6],[49,6],[56,5],[57,5],[59,6],[60,5],[61,5],[62,6],[73,5],[74,5],[75,5],[87,4],[88,4],[93,6],[94,5],[95,5],[96,6],[107,6],[111,5],[112,5]],
    pegs:[],
    en:[["s",7],["q",16],["g",22],["s",26],["f",36],["q",41,6],["s",49],["g",56],["b",60,5],["q",67],["s",74],["f",83],["b",94,5],["g",99],["q",106],["s",117]],
    bush:[["D",1],["D",35],["D",64],["D",98],["D",120]], cloud:[[2,8,1],[3,30,2],[2,52,1],[3,76,2],[2,100,1]],
    goal:120 },
  "6":{ th:"ice", w:132, ground:[[0,26],[31,52],[58,60],[66,95],[101,131]], hi:[[10,15,8],[38,44,8],[45,48,6],[72,76,8],[84,90,7],[110,116,8]],
    big:[[20,7,3,3,"blue"],[33,6,3,4,"white"],[67,7,3,3,"blue"],[104,6,3,4,"white"]],
    blocks:[[5,6,"?"],[6,6,"?"],[22,3,"?"],[40,4,"?"],[50,6,"?"],[69,3,"?"],[80,6,"?"],[81,6,"B"],[82,6,"?"],[92,6,"?"],[112,4,"?"],[119,6,"R"],[90,3,"B"],[91,3,"B"],[92,3,"B"],[93,3,"B"],[94,3,"B"],[95,3,"B"],[96,3,"B"],[59,9,"N"]], sws:[[93,9]], hooks:[[47,2]],
    logs:[],
    orbs:[[11,6],[12,6],[13,6],[21,5],[27,6],[28,5],[29,5],[30,6],[34,4],[35,4],[46,4],[47,4],[53,6],[54,5],[55,5],[56,5],[57,6],[59,7],[61,6],[62,5],[63,5],[64,5],[65,6],[73,6],[74,6],[85,5],[86,5],[87,5],[96,6],[97,5],[98.5,4],[100,5],[105,4],[106,4],[111,6],[113,6]],
    pegs:[[98.5,1.8]],
    en:[["s",8],["g",13],["q",21,7],["f",24],["s",36],["q",46],["b",55,5],["b",63,5],["s",70],["f",74],["q",86],["b",98,6],["s",107],["g",113],["f",120]],
    bush:[["N",1],["N",32],["N",67],["N",102],["N",124]], cloud:[[3,6,1],[2,26,2],[3,50,1],[2,62,3],[3,78,1],[2,96,2],[3,118,1]],
    goal:124 },
  "F":{ th:"fort", w:150, arenas:[[118,135,"bb"]], ground:[[0,16],[21,34],[40,47],[56,72],[78,90],[96,149]], hi:[[26,30,8],[60,64,7],[65,68,8],[82,86,8],[100,104,8],[105,108,6]],
    ceil:[[0,149,0],[42,46,3],[66,71,3],[97,99,4]], big:[],
    mv:[[50.5,9.5,28,0,3.2]],
    haz:[[12,9],[13,9],[32,9],[44,9],[58,9],[70,9],[88,9],[110,9],[111,9]],
    blocks:[[6,6,"?"],[23,6,"?"],[28,4,"?"],[62,3,"?"],[80,6,"?"],[84,4,"?"],[102,4,"?"],[113,6,"?"]],
    logs:[],
    orbs:[[3,8],[4,8],[17,6],[18,5],[19,5],[20,6],[27,6],[29,6],[35,6],[36,5],[38,5],[39,6],[49,7],[51,7],[53,7],[55,7],[61,5],[63,5],[73,6],[74,5],[76,5],[77,6],[83,6],[85,6],[91,6],[92,5],[94,5],[95,6],[101,6],[103,6],[106,4],[107,4]],
    pegs:[],
    en:[["g",8],["t",10,1],["e",18,6],["s",24],["t",31,1],["e",37,5],["g",42],["e",52,6],["t",58,1],["s",62],["g",67],["e",75,5],["t",80,1],["s",84],["e",93,5],["g",98],["t",106,1],["s",112]],
    bush:[], cloud:[],
    goal:144 },
  "K":{ th:"fort", w:200, arenas:[[132,149,"nk"],[162,179,"rb"]], ground:[[0,12],[18,26],[34,38],[48,60],[70,76],[86,100],[106,199]], hi:[[52,56,8],[112,116,8],[117,120,6],[121,124,8]],
    ceil:[[0,199,0],[20,25,3],[50,58,3],[88,94,3]],
    big:[[6,6,3,5,"gray"],[72,6,3,5,"gray"],[108,7,3,4,"gray"]],
    mv:[[29,9.5,24,0,3],[42,9.5,32,0,3.6],[62,8.5,0,24,3],[66,8.5,0,24,3.4],[80,9.5,40,0,4]],
    haz:[[24,9],[57,9],[126,9]],   /* (v1160, Eric: "The castle is just too hard. Remove some of the spikes. And add another heart.") 7 spikes -> 3; a second heart block before the bosses */
    blocks:[[3,6,"?"],[20,6,"?"],[36,6,"?"],[53,5,"R"],[74,2,"?"],[97,6,"?"],[110,3,"?"],[122,5,"Q"]],
    logs:[],
    orbs:[[7,4],[8,4],[13,6],[14,5],[16,5],[17,6],[28,7],[30,7],[32,7],[35,8],[37,8],[41,7],[43,5],[43,7],[45,7],[49,8],[54,6],[63,6],[67,6],[73,4],[78,7],[81,5],[81,7],[84,7],[89,8],[91,8],[101,6],[102,5],[104,5],[105,6],[113,6],[115,6],[118,4],[119,4]],
    pegs:[[43.5,2.2],[81.5,2.2]],
    en:[["q",7,6],["t",9,1],["e",15,5],["g",22],["f",36],["t",37,1],["s",50],["g",54],["t",59,1],["e",65,4],["q",73,6],["f",75],["s",88],["g",96],["t",98,1],["e",103,5],["t",110,1],["g",114],["t",126,1]],
    bush:[], cloud:[],
    goal:194 },
  /* (v1130) the bonus rooms under the pipes, as Mario 3 had: one screen, dark, full of orbs; a pipe at the far end goes back up, further on
     in the level (ret = the column of the pipe he comes out of) */
  "1b":{ th:"bonus", w:19, room:1, ret:83, ground:[[0,18]], hi:[[0,0,0],[18,18,0]], ceil:[[0,18,0]], big:[],
    pipes:[[14,8,"<"]],
    blocks:[[4,5,"?"],[5,5,"B"],[6,5,"B"],[7,5,"R"],[8,5,"B"],[9,5,"B"],[10,5,"?"]],
    logs:[], orbs:[[3,8],[4,8],[5,8],[6,8],[7,8],[8,8],[9,8],[10,8],[11,8],[4,3],[5,3],[6,3],[7,3],[8,3],[9,3],[10,3],[3,2],[11,2],[5,7],[7,7],[9,7]],
    pegs:[], en:[], bush:[], cloud:[], goal:999 },
  "5b":{ th:"bonus", w:19, room:1, ret:104, ground:[[0,18]], hi:[[0,0,0],[18,18,0],[6,10,8]], ceil:[[0,18,0]], big:[],
    pipes:[[14,8,"<"]],
    blocks:[[2,5,"B"],[3,5,"B"],[4,5,"?"],[12,5,"?"],[13,5,"B"],[14,4,"B"]],
    logs:[], orbs:[[6,6],[7,6],[8,6],[9,6],[10,6],[6,5],[7,4],[8,3],[9,4],[10,5],[2,8],[3,8],[4,8],[12,8],[13,8],[2,3],[3,3],[4,3],[12,3],[13,3],[8,1.5]],
    pegs:[], en:[], bush:[], cloud:[], goal:999 } };
function fwBuild(id){ const D=FW_LV[id], Wd=D.w, Hh=12, G=[]; for(let r=0;r<Hh;r++) G.push(new Array(Wd).fill("."));
  for(const s of D.ground) for(let c=s[0];c<=s[1];c++){ G[10][c]="#"; G[11][c]="#"; }
  for(const s of (D.hi||[])) for(let c=s[0];c<=s[1];c++) for(let r=s[2];r<12;r++) G[r][c]="#";
  for(const s of (D.ceil||[])) for(let c=s[0];c<=s[1];c++) for(let r=0;r<=s[2];r++) G[r][c]="#";
  for(const b of D.blocks) G[b[1]][b[0]]=b[2];
  for(const z of (D.haz||[])) G[z[1]][z[0]]="X";
  /* (v1130) pipes: two tiles wide, from their top row down to whatever they stand on */
  const pipes=[]; for(const p of (D.pipes||[])){ let b=p[1]; while(b<11 && G[b][p[0]]!=="#") b++; for(let r=p[1];r<b;r++){ G[r][p[0]]="P"; G[r][p[0]+1]="P"; } pipes.push({ c:p[0], top:p[1], bot:b, to:p[2] }); }
  const top=(c)=>{ let r=11; if(G[11][c]!=="#") return 10; while(r>0 && G[r-1][c]==="#") r--; return r; };
  for(const l of D.logs){ const t=top(l[0]); for(let r=t-l[1];r<t;r++){ G[r][l[0]]="L"; G[r][l[0]+1]="L"; } }
  const L={ id, D, th:FW_TH[D.th], W:Wd, H:Hh, G, top, big:D.big.map(b=>({ x:b[0]*16, y:b[1]*16, w:b[2]*16, h:b[3]*16, c:b[4] })), logs:D.logs.map(l=>({ c:l[0], h:l[1], t:top(l[0]) })),
    orbs:D.orbs.map(o=>({ x:o[0]*16+8, y:o[1]*16+8, got:false })), pegs:D.pegs.map(p=>({ x:p[0]*16, y:p[1]*16 })), en:[], shots:[], pops:[], bits:[], bump:{}, t:0, time:300, goal:D.goal, cardT:0, items:[], tp:[], hb:{}, ltr:[], lgot:0, pipes, swT:0, swB:[], puffs:[], back:[], hooks:(D.hooks||[]).map(q=>({ x:q[0]*16+8, y:q[1]*16+8 })) };
  /* (v1031, Eric: "add heart items to random blocks in levels") two of the level's orb blocks (picked the same way each time from the level's
     name) hold a heart instead: it rises out and sits on the block until he takes it (one more heart, five at most) */
  { const qs=[]; for(const b of D.blocks) if(b[2]==="?") qs.push(b); let sd=0; for(const ch of String(id)) sd=sd*31+ch.charCodeAt(0); const rnd=()=>{ sd=(sd*1103515245+12345)%2147483648; return sd/2147483648; };
    for(let k=0;k<Math.min(2,qs.length);k++){ const b=qs.splice(Math.floor(rnd()*qs.length),1)[0]; L.hb[b[0]+","+b[1]]=1; } }
  /* (v1031, Eric: "add FUNGO letter to each level. getting all letter gives you a 1up") five orbs spread along the level (the first near the
     start, the last near the end; all places he can already reach) become F U N G O */
  { const sorted=L.orbs.slice().sort((a,b)=>a.x-b.x), n=sorted.length; if(n>=5 && !D.room){ for(let k=0;k<5;k++){ const o=sorted[Math.round(1+k*(n-3)/4)]; L.ltr.push({ x:o.x, y:o.y, ch:"FUNGO"[k], got:false }); o.got=true; o.gone=true; } } }
  for(const c of (D.cl||[])) L.big.push({ x:c[0]*16, y:c[1]*16+2, w:c[2]*16, h:14, c:"cloud" });
  for(const w of (D.sws||[])) L.big.push({ x:w[0]*16, y:w[1]*16, w:16, h:16, c:"switch", pr:false });   /* (v1130) a spore switch to stand on */
  for(const m of (D.mv||[])) L.big.push({ x:m[0]*16, y:m[1]*16, w:48, h:8, c:"plank", mv:{ x0:m[0]*16, y0:m[1]*16, ax:m[2], ay:m[3], per:m[4] } });
  const SZ={ s:[14,12], f:[14,11], q:[14,20], g:[14,13], b:[14,10], t:[14,10], e:[12,12] };
  for(const e of D.en){ const k=e[0], c=e[1], z=SZ[k], o={ k, w:z[0], h:z[1], x:c*16+1, y:0, vx:0, vy:0, t:c*0.37, cd:1+(c%3)*0.5 };
    if(k==="b"){ o.y0=e[2]*16; o.y=o.y0; o.home=o.x; } else if(k==="t"){ o.y0=e[2]*16; o.y=o.y0; o.st=0; o.cd=0; o.dep=96; } else if(k==="e"){ o.pk=e[2]*16; o.y=400; o.ph=c*0.7; }
    else { const r=(e[2]!=null ? e[2] : top(c)); o.y=r*16-o.h; if(k==="s") o.vx=-22; if(k==="g") o.vx=-30; }
    L.en.push(o); }
  /* (v1047, Eric: "castles need a mini boss and then big boss") boss rooms: the door behind him shuts when he walks in, the door ahead
     stays shut until the boss is beaten */
  L.ar=(D.arenas||[]).map(a=>({ c0:a[0], c1:a[1], k:a[2], st:0 }));
  for(const a of L.ar){ for(let c=a.c0;c<=a.c1;c++) for(let r=1;r<10;r++) G[r][c]="."; for(let r=1;r<10;r++) G[r][a.c1]="G"; }
  return L; }
function fwNew(){ return { intro:0, mode:"map", t:0, lives:3, hp:2, orbs:0, score:0, done:{}, cards:[], mc:1, mr:1, prev:null, mv:null, L:null, P:null, cam:0, px:undefined }; }
function fwStart(){ fwLoad(); R8.fw=fwNew(); try{ soundWorldStop(0.3); }catch(e){} try{ sfx("portalEnter"); }catch(e){} }
function fwRetry(){ const S=R8.fw; if(!S) return; S.intro=0; S.lives=3; S.hp=2; S.score=0; S.mode="map"; S.L=null; S.P=null; S.t=0; }
function fwIn(){ const pd=(typeof R8P!=="undefined" && R8P.pad)||{}, GP=window.__padR||{}, kb=(typeof KB!=="undefined") ? KB.down : null, S=R8.fw, p=S.in||{};
  const c={ l:!!(keys.left||pd.left||GP.left), r:!!(keys.right||pd.right||GP.right), u:!!(keys.up||pd.up||GP.up), d:!!(keys.down||pd.down||GP.down), a:!!(keys.jump||pd.jump||GP.jump), b:!!(pd.run||GP.run||keys.run||keys.shift||(kb && (kb.has("x")||kb.has("c")))), st:!!GP.start||!!(kb && kb.has("enter")) };
  c.aE=c.a && !p.a; c.bE=c.b && !p.b; c.lE=c.l && !p.l; c.rE=c.r && !p.r; c.uE=c.u && !p.u; c.dE=c.d && !p.d; c.stE=c.st && !p.st; S.in=c; return c; }
/* ----- the map ----- */
function fwNode(c,r){ const ch=(FW_MAP[r]||"")[c]; return ch && "S123456FKHLN+".includes(ch) ? ch : null; }
function fwPathCh(c,r){ const ch=(FW_MAP[r]||"")[c]; return ch && "S123456FKHLN+-|=".includes(ch); }
function fwOpen(S,c,r){ const ch=fwNode(c,r); return ch==="S" || ch==="+" || ch==="H" || ch==="N" || (ch==="L" ? !!S.done[FW_FKEY] : !!S.done[c+","+r]); }
function fwMapTick(S,I,dt){ if(S.rbSay && S.intro==null){ const R=S.rbSay; R.t+=dt; if(!R.q.length){ S.rbSay=null; } else if((R.t>0.35 && (I.aE || I.stE || I.bE)) || R.t>3.4){ R.q.shift(); R.t=0; } return; }
  if(S.intro!=null){ S.intro+=dt; if(S.intro>0.7 && S.intro<2.3 && (I.aE || I.stE)) S.intro=2.3; if(S.intro>=2.9) S.intro=null; return; }
  if(S.mv){ const M=S.mv; M.t+=dt*7; if(M.t>=M.path.length-1){ const e=M.path[M.path.length-1]; S.prev=[S.mc,S.mr]; S.mc=e[0]; S.mr=e[1]; S.mv=null; } return; }
  const dx=I.rE ? 1 : I.lE ? -1 : 0, dy=dx ? 0 : (I.dE ? 1 : I.uE ? -1 : 0);
  if(dx||dy){ let c=S.mc, r=S.mr, shut=false; const path=[[c,r]]; while(true){ c+=dx; r+=dy; if(!fwPathCh(c,r)) break; if(FW_MAP[r][c]==="L" && !S.done[FW_FKEY]){ shut=true; break; } path.push([c,r]); if(fwNode(c,r)) break; }
    const e=path[path.length-1]; if(!shut && path.length>1 && fwNode(e[0],e[1])){ const back=S.prev && S.prev[0]===e[0] && S.prev[1]===e[1];
      if(fwOpen(S,S.mc,S.mr) || back){ S.mv={ path, t:0 }; try{ sfx("step",0,0.05); }catch(e){} } else { try{ sfx("bounce"); }catch(e){} } }
    else if(shut){ try{ sfx("bounce"); }catch(e){} } }
  if(I.aE || I.stE){ const ch=fwNode(S.mc,S.mr), key=S.mc+","+S.mr;
    if(ch && FW_LV[ch]){ S.lvKey=key; S.lvCh=ch; S.L=fwBuild(ch); S.P={ x:24, y:10*16-26, w:12, h:26, vx:0, vy:0, ground:false, dir:1, coyote:0, buf:0, inv:0, sw:null, wd:0, on:null }; S.cam=0; S.camT=null; S.mode="play"; S.t=0; if(!(S.hp>0)) S.hp=2; try{ sfx("portalEnter"); }catch(e){} }
    else if(ch==="N" && !S.done[key]){ S.cg=fwCardsNew(key); S.mode="cards"; S.t=0; try{ sfx("portalEnter"); }catch(e){} }
    else if(ch==="H" && !S.done[key]){ S.done[key]=1; S.hp=Math.min(5,(S.hp||2)+1); S.msgT=1.6; S.msgTx=null; try{ sfx("heart"); }catch(e){} } } }   /* (v1031, Eric: "mushroom huts need to give you a heart ... should also change to completed when used up") one more heart, carried into the next level */
/* ----- a level ----- */
function fwSolid(L,c,r){ if(c<0||c>=L.W) return true; if(r<0||r>=L.H) return false; const ch=L.G[r][c]; return ch!=="." && ch!=="X" && ch!=="I"; }
function fwHurt(S){ const P=S.P; if(P.inv>0 || S.mode!=="play" || S.pipe) return; P.zip=null; if(S.pw==="rb"){ S.pw=null; P.inv=1.6; P.vy=-160; P.sw=null; P.on=null; try{ sfx("hurt"); }catch(e){} return; } S.hp--; P.inv=1.6; P.vy=-200; P.vx=-P.dir*90; P.sw=null; P.on=null; try{ sfx("hurt"); }catch(e){} if(S.hp<=0) fwDie(S); }
function fwDie(S){ if(S.mode!=="play") return; S.pw=null; S.pipe=null; S.mode="dead"; S.t=0; S.P.vy=-330; S.P.vx=0; S.P.sw=null; }
function fwOrb(S,n){ const o0=S.orbs; S.orbs+=n; S.score+=10*n; if(Math.floor(S.orbs/100)>Math.floor(o0/100)){ S.lives++; if(S.L && S.P) S.L.tp.push({ x:S.P.x-4, y:S.P.y-10, t:0, s:"1UP" }); try{ sfx("heart"); }catch(e){} }   /* (v1130) every 100 orbs, a life */ try{ collected+=n; syncHUD(); }catch(e){} try{ sfx("spore",0); }catch(e){} }
function fwBump(S,c,r){ const L=S.L, ch=L.G[r][c]; L.bump[c+","+r]=0.18;
  if(ch==="Q"){ L.G[r][c]="U"; L.items.push({ k:"heart", x:c*16+2, y:r*16, y1:r*16-12, t:0 }); try{ sfx("bounce"); }catch(e){} }   /* (v1160) a block that always holds a heart */
  else if(ch==="R" || ch==="I"){ L.G[r][c]="U"; const k=ch==="I" ? "up" : (S.hp>=3 ? "rb" : "heart"); L.items.push({ k, x:c*16+2, y:r*16, y1:r*16-12, t:0 }); try{ sfx("bounce"); }catch(e){} }   /* (v1130) the sneakers block (a heart if he's small), the hidden 1UP */
  else if(ch==="?" && L.hb[c+","+r]){ L.G[r][c]="U"; delete L.hb[c+","+r]; L.items.push({ x:c*16+1, y:r*16, y1:r*16-12, t:0 }); try{ sfx("bounce"); }catch(e){} }
  else if(ch==="?"){ L.G[r][c]="U"; L.pops.push({ x:c*16+2, y:r*16-14, t:0 }); fwOrb(S,1); S.score+=40; }
  else if(ch==="B" && S.hp<3){ try{ sfx("bounce"); }catch(e){} }
  else if(ch==="B"){ L.G[r][c]="."; for(let i=0;i<4;i++) L.bits.push({ x:c*16+4+(i%2)*8, y:r*16+4+(i>>1)*8, vx:(i%2 ? 60 : -60), vy:-180-(i>>1)*60, t:0 }); S.score+=50; try{ sfx("stomp"); }catch(e){} }
  else { try{ sfx("bounce"); }catch(e){} }
  for(const e of L.en){ if(!e.dead && ["s","f","q","g","sh"].includes(e.k) && e.x+e.w>c*16 && e.x<c*16+16 && Math.abs(e.y+e.h-r*16)<4){ e.dead=0.001; e.vy=-160; S.score+=100; } } }
/* (v1130) Mario 3's stomp chain: each stomp before he lands is worth more, 100 200 400 800 1000 2000 4000 8000, then a life each time;
   a kicked shell keeps its own chain the same way */
const FW_CHAIN=[100,200,400,800,1000,2000,4000,8000];
function fwChain(S,n,x,y){ const L=S.L; if(n>=FW_CHAIN.length){ S.lives++; L.tp.push({ x:x-8, y:y-8, t:0, s:"1UP" }); try{ sfx("heart"); }catch(e){} return; } const v=FW_CHAIN[n]; S.score+=v; L.tp.push({ x:x-String(v).length*3, y:y-8, t:0, s:String(v) }); }
/* (v1130) warp pipes: stand on one and hold Down to go in; he sinks out of sight into a bonus room; the pipe at its far end brings him
   back up out of a pipe further on in the level */
function fwPipeAt(L,P){ if(!P.ground) return null; const fy=P.y+P.h, cx=P.x+P.w/2; for(const p of L.pipes){ if(Math.abs(fy-p.top*16)<2 && Math.abs(cx-(p.c*16+16))<9 && p.to) return p; } return null; }
function fwPipeTick(S,dt){ const Q=S.pipe, P=S.P; Q.t+=dt;
  if(Q.st==="in"){ P.y+=42*dt; if(Q.t>=0.75){ const p=Q.p;
      if(p.to==="<"){ const M=S.main, room=S.L; S.main=null; M.L.time=room.time; S.L=M.L; const ep=S.L.pipes.find(q=>q.c===room.D.ret)||{ c:room.D.ret, top:8 };
        P.x=ep.c*16+16-P.w/2; P.y=ep.top*16; S.pipe={ st:"out", t:0, p:ep }; }
      else { const room=fwBuild(p.to); room.time=S.L.time; S.main={ L:S.L }; S.L=room; P.x=2*16+2; P.y=16; P.vx=0; P.vy=0; P.ground=false; S.pipe=null; S.cam=0; S.camT=null; try{ sfx("portalEnter"); }catch(e){} return; }
      const VW=S.vw||256; S.cam=Math.max(0,Math.min(S.L.W*16-VW,Math.round(P.x+P.w/2-VW/2))); S.camT=null; try{ sfx("portalEnter"); }catch(e){} } }
  else if(Q.st==="out"){ P.y-=42*dt; if(P.y<=Q.p.top*16-P.h){ P.y=Q.p.top*16-P.h; P.vy=0; P.ground=true; S.pipe=null; } } }
/* (v1130) the card game on the map, as Mario 3's: eighteen cards face down, turn two at a time; a pair wins what's on them; two misses
   and the game is over. Prizes: a heart, his rainbow sneakers, a golden acorn (a life), 10 orbs, 20 orbs, a star (1000) */
const FW_CG_KIND=["h","h","s","s","a","a","o","o","o","o","O","O","O","O","c","c","h","h"];
function fwCardsNew(key){ const d=FW_CG_KIND.slice(); for(let i=d.length-1;i>0;i--){ const j=Math.floor(Math.random()*(i+1)); const t=d[i]; d[i]=d[j]; d[j]=t; } return { key, d, up:d.map(()=>false), sel:0, a:-1, b:-1, show:0, miss:0, end:0, prize:null, pT:0 }; }
function fwCardsTick(S,I,dt){ const C=S.cg; if(!C){ S.mode="map"; return; } if(C.pT>0) C.pT-=dt;
  if(C.end){ C.end+=dt; if(C.end>1.6){ S.done[C.key]=1; S.cg=null; S.mode="map"; S.t=0; } return; }
  if(C.show>0){ C.show-=dt; if(C.show<=0){ if(C.d[C.a]!==C.d[C.b]){ C.up[C.a]=false; C.up[C.b]=false; C.miss++; if(C.miss>=2) C.end=0.001; } C.a=-1; C.b=-1; if(C.up.every(u=>u)) C.end=0.001; } return; }
  let s=C.sel; if(I.lE) s=(s+17)%18; if(I.rE) s=(s+1)%18; if(I.uE) s=(s+12)%18; if(I.dE) s=(s+6)%18; if(s!==C.sel){ C.sel=s; try{ sfx("step",0,0.05); }catch(e){} }
  if((I.aE || I.stE) && !C.up[C.sel]){ C.up[C.sel]=true; try{ sfx("bounce"); }catch(e){}
    if(C.a<0) C.a=C.sel; else { C.b=C.sel; C.show=0.9; if(C.d[C.a]===C.d[C.b]){ const k=C.d[C.a]; C.prize=k; C.pT=1.4;
        if(k==="h") S.hp=Math.min(5,(S.hp||2)+1); else if(k==="s") S.pw="rb"; else if(k==="a") S.lives++; else if(k==="o") fwOrb(S,10); else if(k==="O") fwOrb(S,20); else S.score+=1000; try{ sfx("heart"); }catch(e){} } } } }
function fwCardFace(g,k,x,y,t){ const n=k==="h" ? "heartBig" : k==="s" ? "cShoe" : k==="a" ? "cAcorn" : k==="c" ? "dzStar" : "orb0";
  g.fillStyle="#000"; g.fillRect(x,y,20,27); g.fillStyle="#fcfcfc"; g.fillRect(x+1,y+1,18,25); g.fillStyle="#b0f0f8"; g.fillRect(x+2,y+2,16,23);
  if(k==="O"){ fwT(g,"orb0",x+1,y+4); fwT(g,"orb0",x+7,y+10); } else { const a=FW_AT[n]; fwT(g,n,x+10-Math.floor(a[2]/2),y+13-Math.floor(a[3]/2)); }
  if(k==="o" || k==="O") fwTxt(g,k==="o" ? "10" : "20",x+4,y+19,"#000"); }
function fwDrawCards(g,S,VW,t){ const C=S.cg, ox=Math.floor((VW-6*26)/2)+3, oy=44;
  g.fillStyle="#181848"; g.fillRect(0,0,VW,192); g.fillStyle="#fcf4dc"; g.fillRect(ox-9,oy-10,6*26+12,3*34+14); g.fillStyle="#181848"; g.fillRect(ox-7,oy-8,6*26+8,3*34+10);
  for(let i=0;i<18;i++){ const x=ox+(i%6)*26, y=oy+Math.floor(i/6)*34; if(C.up[i]) fwCardFace(g,C.d[i],x,y,t); else fwT(g,"cardBk",x,y);
    if(i===C.sel && !C.end && Math.floor(t*4)%2===0){ g.fillStyle="#f8c428"; g.fillRect(x-2,y-2,24,1); g.fillRect(x-2,y+27,24,1); g.fillRect(x-2,y-2,1,30); g.fillRect(x+21,y-2,1,30); } }
  for(let i=0;i<2;i++){ const x=VW-22-i*12, y=12; g.fillStyle=i<C.miss ? "#586070" : "#f83828"; g.fillRect(x,y,8,8); g.fillStyle="#000"; g.fillRect(x,y+8,8,1); }
  if(C.pT>0 && C.prize){ const x=VW/2-10, y=oy+3*34+2; if(Math.floor(t*10)%2===0 || C.pT>0.8) fwCardFace(g,C.prize,x,y,t); } }
/* (v1131) lasso knobs: a stub of branch with a ring. B near one throws the rope to it and he zips up to it, then hops off the top */
function fwHookTry(S,L,P,cxp,cyp){ const d=P.dir||1; let best=null, bd=150, pb=null;
  for(const q of (L.hooks||[])){ const dx=q.x-cxp, dy=q.y-cyp, dd=Math.hypot(dx,dy); if(dd<bd && dy<-10 && dx*d>-24){ bd=dd; best=q; } }
  /* (v1132, Eric picked "Lasso a moving plank to hitch a ride or pull it toward you") a moving plank in reach: the rope catches its
     middle and pulls him onto it, wherever it's going */
  if(!best) for(const b of L.big){ if(!b.mv || b===P.on) continue; const mx=b.x+b.w/2, dx=mx-cxp, dy=b.y-cyp, dd=Math.hypot(dx,dy); if(dd<140 && dd<bd && dx*d>-20 && dy<80){ bd=dd; pb=b; } }
  if(!best && !pb) return false; P.zip={ q:best, b:pb, t:0 }; P.ground=false; P.on=null; P.vx=0; P.vy=0; try{ sfx("lasso"); }catch(e){} return true; }
function fwZip(S,L,P,dt){ const Z=P.zip, T=16, w=P.w, h=P.h; Z.t+=dt; const B=Z.b, tx=B ? B.x+B.w/2-w/2 : Z.q.x-w/2, ty=B ? B.y-h : Z.q.y+4, dx=tx-P.x, dy=ty-P.y, dd=Math.hypot(dx,dy), sp=(B ? 330 : 400)*dt;
  if(B && (dd<=sp+2 || Z.t>1.4)){ if(dd<=sp+2){ P.x=tx; P.y=ty; P.on=B; P.ground=true; P.vy=0; P.vx=0; } P.zip=null; return; }   /* (v1132) on the plank: it carries him */
  if(!B && (dd<=sp+1 || Z.t>1.2)){ P.x=tx; P.y=Math.min(P.y,ty); P.zip=null; P.vy=-245; P.vx=(P.dir||1)*70; return; }
  const nx=P.x+dx/dd*sp, ny=P.y+dy/dd*sp; const hit=fwSolid(L,Math.floor((nx+w/2)/T),Math.floor(ny/T)) || fwSolid(L,Math.floor((nx+w/2)/T),Math.floor((ny+h-2)/T));
  if(hit && Z.t>0.05){ P.zip=null; P.vy=0; return; } P.x=nx; P.y=ny; if(Math.abs(dx)>4) P.dir=dx>0 ? 1 : -1; }
/* (v1032, Eric: "add a big and small Fungo. at 2 hearts you're small. 3+ youre big. start the game as small with 2 hearts") small is
   21 px tall (v1038, Eric: "add the feet and clean it up": his own frames with rows 19-24 (neck and chest) taken out, so legs and both shoes stay in every frame; the seam closed by hand, his throw arm put back on the standing throw; every pixel his; v1039: the whole sheet replaced by the one Eric cleaned and sent back; cells 6-11 of fw_hero.png), big 26 (his own); a heart out of a block at 2 makes him big,
   a hit at 3 makes him small; he flickers between the two for a moment. Small cannot break bricks, only bump them. */
function fwSize(S){ const P=S.P; if(!P) return; const big=S.hp>=3; if(P.big===big) return; const was=P.big; P.big=big;
  if(big){ P.y-=5; P.h=26; } else { P.y+=5; P.h=21; } if(was!==undefined){ P.grow=0.6; try{ sfx(big ? "heart" : "hurt"); }catch(e){} } }
function fwPlay(S,I,dt){ fwSize(S); if(S.P.grow>0) S.P.grow-=dt; if(S.pipe){ fwPipeTick(S,dt); return; } const L=S.L, P=S.P, T=16, w=P.w, h=P.h, F=Math.min(3,Math.max(0.2,dt*60)); L.t+=dt; L.time-=dt; if(L.time<=0){ L.time=0; fwDie(S); return; }
  if(P.ground && !P.sw) S.chain=0; if(P.kick>0) P.kick-=dt;
  /* (v1130) into a pipe: on top of one, Down */
  if(I.d && !P.sw){ const pp=fwPipeAt(L,P); if(pp){ S.pipe={ st:"in", t:0, p:pp }; P.vx=0; P.crouch=false; try{ sfx("hurt"); }catch(e){} return; } }
  /* (v1130) the spore switch: while it runs, every brick is an orb; what's left turns back to brick when it ends */
  if(L.swT>0){ L.swT-=dt; if(L.swT<=0){ for(const o of L.swB){ if(o.got) continue; const pc=Math.floor((P.x+w/2)/T), pr=Math.floor((P.y+h/2)/T); if(!(o.c===pc && Math.abs(o.r-pr)<=1)) L.G[o.r][o.c]="B"; o.got=true; } L.swB=[]; } }
  if(P.inv>0) P.inv-=dt; if(P.throwT>0) P.throwT-=dt; if(P.relT>0) P.relT-=dt; if(P.ground) P.noPeg=null;
  /* the planks move, and carry him */
  for(const b of L.big) if(b.mv){ const M=b.mv, u=L.t*6.2832/M.per, nx=M.x0+M.ax*Math.sin(u), ny=M.y0+M.ay*Math.sin(u); b.dx=nx-b.x; b.dy=ny-b.y; b.x=nx; b.y=ny; if(P.on===b && !P.sw){ P.x+=b.dx; P.y=b.y-h; } }
  const dir0=(I.r?1:0)-(I.l?1:0), cast=I.b, cHit=I.bE, jump=I.a, jHit=I.aE, cxp=P.x+w/2, cyp=P.y+h*0.3;
  /* the lasso: B held in the air catches a ring that comes in reach; a press catches one from the ground; with none, it flicks ahead */
  const auto=cast && !cHit && !P.ground && !(P.relT>0);
  if((cHit || auto) && !P.sw && !P.zip){ let best=null, bd=112; for(const q of L.pegs){ if(auto && q===P.noPeg) continue; const d=Math.hypot(q.x-cxp,q.y-cyp); if(d<bd && q.y<cyp-8){ bd=d; best=q; } }
    if(best){ const dx=cxp-best.x, dy=cyp-best.y, len=Math.hypot(dx,dy), ang=Math.atan2(dx,dy), d=P.dir||1; let av=(P.vx*Math.cos(ang)-P.vy*Math.sin(ang))/len; if(av*d<2.6) av=d*2.6; P.sw={ g:best, len, ang, av, stuck:0 }; P.ground=false; P.on=null; try{ sfx("lasso"); }catch(e){} }
    else if(cHit && fwHookTry(S,L,P,cxp,cyp)){ }
    else if(cHit){ P.throwT=0.28; const d=P.dir||1, yy=P.y+h/2;
      /* (v1131, Eric: "Maybe there's more with the lasso we can do?") the flick now also: knocks acorns out of the air, pulls in hearts,
         sneakers, golden acorns and letters it reaches, and cracks open the first block it meets (orb blocks, sneaker blocks, bricks) */
      /* (v1132, Eric picked "Lasso the Nut King's acorns back at him") an acorn the rope catches is flung back the way he faces: it knocks
         out the creature it meets, and hits the Nut King (Bramble only while he sits dizzy) */
      for(let i=L.shots.length-1;i>=0;i--){ const a=L.shots[i], ax=(a.x+4-cxp)*d; if(ax>-6 && ax<78 && Math.abs(a.y+4-yy)<26){ L.shots.splice(i,1); L.back.push({ x:a.x, y:a.y, vx:d*270, vy:-70, t:0, n:0 }); S.score+=100; try{ sfx("lasso"); }catch(_){} } }
      for(let i=L.items.length-1;i>=0;i--){ const it=L.items[i], ix=(it.x+6-cxp)*d, iy=(it.cy==null ? it.y : it.cy)+6; if(it.t>0.3 && ix>-6 && ix<78 && Math.abs(iy-yy)<28){ it.x=P.x; it.y1=P.y+4; it.cy=P.y+4; if(it.k==="up"){ it.xx=P.x; it.yy=P.y+4; } } }
      for(const o of L.ltr){ const lx=(o.x-cxp)*d; if(!o.got && lx>-6 && lx<78 && Math.abs(o.y-yy)<24){ o.x=P.x+w/2; o.y=P.y+h/2; } }
      { const ry=Math.floor(yy/T); for(let dx=6;dx<=74;dx+=4){ const c=Math.floor((cxp+d*dx)/T); if(c<0 || c>=L.W) break; const ch=L.G[ry] && L.G[ry][c]; if(ch && ch!=="." && ch!=="X" && ch!=="I"){ if("?RB".includes(ch)){ const hp0=S.hp; if(ch==="B") S.hp=Math.max(3,S.hp); fwBump(S,c,ry); S.hp=hp0; } break; } } }
      for(const e of L.en){ if(e.dead || e.k==="e") continue; const ex=(e.x+e.w/2-cxp)*d; if(ex>0 && ex<74 && Math.abs(e.y+e.h/2-yy)<24){ e.dead=0.001; e.vy=-140; S.score+=100; try{ sfx("stomp"); }catch(_){} } }
      let n=0; for(const o of L.orbs){ if(o.got) continue; const sx=(o.x-cxp)*d; if(sx>0 && sx<74 && Math.abs(o.y-yy)<20){ o.got=true; n++; } } if(n) fwOrb(S,n); } }
  if(P.zip){ fwZip(S,L,P,dt); if(P.zip) P.ground=false; }
  else if(P.sw){ const Q=P.sw; if(Q.len>50) Q.len=Math.max(50,Q.len-210*dt); Q.av+=(-(1250/Q.len)*Math.sin(Q.ang)+dir0*2.4)*dt; Q.av*=(1-0.12*dt); Q.ang+=Q.av*dt;
    const nx=Q.g.x+Q.len*Math.sin(Q.ang)-w/2, ny=Q.g.y+Q.len*Math.cos(Q.ang)-h*0.3, vx=Q.len*Q.av*Math.cos(Q.ang), vy=-Q.len*Q.av*Math.sin(Q.ang);
    const hit=fwSolid(L,Math.floor((nx+w/2)/T),Math.floor((ny+h*0.5)/T)) || fwSolid(L,Math.floor((nx+w/2)/T),Math.floor((ny+h-2)/T));
    if(hit){ Q.stuck+=dt; Q.ang-=Q.av*dt; Q.av*=-0.4; if(Q.stuck>0.5){ P.sw=null; P.vx=0; P.vy=0; } }
    else { P.x=nx; P.y=ny; P.vx=vx; P.vy=vy; P.crouch=false; if(Math.abs(vx)>10) P.dir=vx>0 ? 1 : -1;
      if(!cast || jHit){ P.sw=null; P.noPeg=Q.g; P.relT=0.25; P.vx=vx*1.4; P.vy=vy*1.15-(jHit ? 150 : 75); const d=P.dir||1; if(Q.av*d>0 && Q.ang*d>0.15){ P.vx=d*Math.max(Math.abs(P.vx),170); P.vy=Math.min(P.vy,-260); } P.coyote=0; } }
    P.ground=false; }
  else {
    /* (v1017, Eric: "Match Mario 3 jumping physics") Mario 3's numbers, 60 frames a second: walk 1.5 / run 2.5 px a frame; A jumps at once at 3.5 px a frame (+1/8, +1/4, +1/2 at 1, 2, 3 px a frame across); gravity 1/16 px a frame while A is held and he rises faster than 2, else 5/16; falls at 4 at most. (v1018: the high jump and its meter are gone.) On ice the ground lets go slowly */
    const rb=S.pw==="rb", ice=L.th.ice && P.ground;
    /* (v1130) his rainbow sneakers (Mario 3's leaf, his way): faster at a run; run flat out a moment and he's at full speed: the jump goes
       higher; and holding A while he comes down floats him down slowly */
    if(rb && P.ground){ if(I.b && Math.abs(P.vx)>=158) P.pT=(P.pT||0)+dt; else if(Math.abs(P.vx)<120) P.pT=0; }
    const full=rb && (P.pT||0)>=0.9, maxV=(I.b ? (rb ? (full ? 190 : 170) : 150) : 90), acc=(P.ground ? (ice ? 210 : 650) : 430);
    if(jHit) P.buf=5;
    /* (v1022, Eric: "Add back ducking with down") Down on the ground ducks: he stops walking (he can still turn and jump) and is 10 px lower to creatures and acorns */
    P.crouch=P.ground && I.d; const dirW=P.crouch ? 0 : dir0; if(P.crouch && dir0) P.dir=dir0;
    if(dirW){ P.vx+=dirW*acc*(Math.sign(P.vx)===-dirW ? 1.8 : 1)*dt; P.dir=dirW; } else if(P.ground) P.vx-=Math.sign(P.vx)*Math.min(Math.abs(P.vx),(ice ? 150 : 940)*dt);
    P.vx=Math.max(-maxV,Math.min(maxV,P.vx));
    if(P.ground) P.coyote=5; else if(P.coyote>0) P.coyote-=F;
    if(P.buf>0){ P.buf-=F; if(P.coyote>0){ const sp=Math.abs(P.vx); P.vy=-(210+(sp>=180 ? 30 : sp>=120 ? 15 : sp>=60 ? 7.5 : 0))-(full ? 45 : 0); P.coyote=0; P.buf=0; P.ground=false; P.on=null; try{ sfx("jump"); }catch(e){} } }
    P.vy+=((jump && P.vy<-120) ? 225 : 1125)*dt; if(P.vy>240) P.vy=240;
    if(rb && !P.ground && jump && P.vy>55){ P.vy=55; P.flut=(P.flut||0)+dt; } else P.flut=0;
    /* sideways, then up and down */
    let nx=P.x+P.vx*dt; const r0=Math.floor((P.y+2)/T), r1=Math.floor((P.y+h-1)/T);
    if(P.vx>0){ const c=Math.floor((nx+w)/T); for(let r=r0;r<=r1;r++) if(fwSolid(L,c,r)){ nx=c*T-w-0.01; P.vx=0; break; } }
    else if(P.vx<0){ const c=Math.floor(nx/T); for(let r=r0;r<=r1;r++) if(fwSolid(L,c,r)){ nx=(c+1)*T+0.01; P.vx=0; break; } }
    P.x=Math.max(S.cam, nx);
    let ny=P.y+P.vy*dt; const c0=Math.floor((P.x+1)/T), c1=Math.floor((P.x+w-1)/T), was=P.y+h, on0=P.on; P.ground=false; P.on=null;
    if(P.vy>=0){ const rB=Math.floor((ny+h)/T); for(let c=c0;c<=c1;c++) if(fwSolid(L,c,rB) && rB>=0){ ny=rB*T-h; P.vy=0; P.ground=true;
        if(L.G[rB][c]==="N"){ P.vy=jump ? -330 : -250; P.ground=false; L.bump[c+","+rB]=0.18; try{ sfx("bounce"); }catch(e){} }   /* (v1130) a bounce block: higher with A held */
        break; }
      if(!P.ground) for(const b of L.big){ if(P.x+w>b.x+1 && P.x<b.x+b.w-1 && (b===on0 || was<=b.y+3+Math.abs(b.dy||0)) && ny+h>=b.y){ ny=b.y-h; P.vy=0; P.ground=true; P.on=b;
          if(b.c==="switch" && !b.pr){ b.pr=true; b.y+=10; b.h=6; ny=b.y-h; L.swT=9; for(let i=0;i<12;i++){ const a=-Math.PI*(0.08+0.84*i/11); L.puffs.push({ x:b.x+8, y:b.y, vx:Math.cos(a)*(50+(i%3)*25), vy:Math.sin(a)*(70+(i%2)*40), t:0 }); } L.bump.sw=0.3; for(let r=0;r<L.H;r++) for(let c=0;c<L.W;c++) if(L.G[r][c]==="B"){ L.G[r][c]="."; L.swB.push({ c, r, got:false }); } P.vy=-120; P.ground=false; P.on=null; try{ sfx("stomp"); }catch(e){} }   /* (v1130) the spore switch */
          break; } } }
    else { const rT=Math.floor(ny/T); let hitC=-1, best=1e9; for(let c=c0;c<=c1;c++) if(rT>=0 && (fwSolid(L,c,rT) || (L.G[rT] && L.G[rT][c]==="I" && P.y>=(rT+1)*T-2))){ const d=Math.abs(c*T+8-(P.x+w/2)); if(d<best){ best=d; hitC=c; } }
      if(hitC>=0){ ny=(rT+1)*T; P.vy=0; fwBump(S,hitC,rT); } }
    P.y=ny; }
  if(P.y>L.H*T+24 || (L.th.lava && P.y+h>11*T+8)){ fwDie(S); return; }
  P.wd=P.ground && Math.abs(P.vx)>8 ? (P.wd||0)+Math.abs(P.vx)*dt : 0;
  /* cactus and spikes */
  { const a0=Math.floor((P.x+3)/T), a1=Math.floor((P.x+w-3)/T), b0=Math.max(0,Math.floor((P.y+6)/T)), b1=Math.min(L.H-1,Math.floor((P.y+h-3)/T)); for(let r=b0;r<=b1;r++) for(let c=a0;c<=a1;c++) if(c>=0 && c<L.W && L.G[r][c]==="X") fwHurt(S); if(S.mode!=="play") return; }
  /* (v1031) the hearts out of blocks, and the letters */
  for(let i=L.items.length-1;i>=0;i--){ const it=L.items[i]; it.t+=dt; let y;
    if(it.k==="up" && it.t>=0.45){ /* (v1130) the golden acorn runs off along the ground, like Mario 3's 1UP */ if(it.vx==null){ it.vx=52; it.vy=0; it.yy=it.y1; it.xx=it.x; }
      it.vy=Math.min(260,it.vy+900*dt); let nx=it.xx+it.vx*dt, ny=it.yy+it.vy*dt; const rr=Math.floor((ny+6)/T); if(fwSolid(L,Math.floor((it.vx>0 ? nx+12 : nx)/T),rr)){ it.vx=-it.vx; nx=it.xx; }
      const rB=Math.floor((ny+12)/T); if(fwSolid(L,Math.floor((nx+2)/T),rB) || fwSolid(L,Math.floor((nx+10)/T),rB)){ ny=rB*T-12; it.vy=0; }
      it.xx=nx; it.yy=ny; it.x=nx; y=ny; if(ny>L.H*T+20){ L.items.splice(i,1); continue; } }
    else y=it.t<0.45 ? it.y+(it.y1-it.y)*(it.t/0.45) : it.y1+Math.sin((it.t-0.45)*4)*1.5;
    it.cy=y;
    if(it.t>0.3 && P.x+w>it.x+1 && P.x<it.x+12 && P.y+h>y && P.y<y+12){ L.items.splice(i,1); S.score+=1000;
      if(it.k==="up"){ S.lives++; L.tp.push({ x:it.x-4, y:y-4, t:0, s:"1UP" }); }
      else if(it.k==="rb"){ S.pw="rb"; L.tp.push({ x:it.x-6, y:y-4, t:0, s:"1000" }); }
      else { S.hp=Math.min(5,S.hp+1); L.tp.push({ x:it.x-2, y:y-4, t:0, s:"+1" }); } try{ sfx("heart"); }catch(e){} } }
  for(const o of L.ltr){ if(!o.got && Math.abs(o.x-(P.x+w/2))<12 && Math.abs(o.y-(P.y+h/2))<17){ o.got=true; L.lgot++; S.score+=200; try{ sfx("spore",0); }catch(e){}
      if(L.lgot===5){ S.lives++; L.tp.push({ x:o.x-10, y:o.y-16, t:0, s:"1UP" }); try{ sfx("heart"); }catch(e){} } } }
  for(let i=L.tp.length-1;i>=0;i--){ L.tp[i].t+=dt; if(L.tp[i].t>1.1) L.tp.splice(i,1); }
  if(L.swT>0){ const pc0=Math.floor((P.x+2)/T), pc1=Math.floor((P.x+w-2)/T), pr0=Math.floor((P.y+2)/T), pr1=Math.floor((P.y+h-2)/T); for(const o of L.swB){ if(!o.got && o.c>=pc0 && o.c<=pc1 && o.r>=pr0 && o.r<=pr1){ o.got=true; fwOrb(S,1); } } }
  /* orbs */
  { let n=0; for(const o of L.orbs){ if(!o.got && Math.abs(o.x-(P.x+w/2))<11 && Math.abs(o.y-(P.y+h/2))<16){ o.got=true; n++; } } if(n) fwOrb(S,n); }
  /* creatures */
  for(const e of L.en){ if(e.dead){ e.dead+=dt; e.vy+=900*dt; e.y+=e.vy*dt; continue; } if(Math.abs(e.x-P.x)>(e.k==="sh" && e.st ? 420 : 280)) continue; e.t+=dt; const k=e.k;
    if(k==="b"){ const u=e.t*1.3; e.x=e.home+Math.sin(u)*40; e.y=e.y0+Math.sin(e.t*3.1)*6; e.fl=Math.cos(u)>0; }
    else if(k==="t"){ if(!e.st){ if(e.cd>0) e.cd-=dt; else if(Math.abs(P.x-e.x)<92 && P.y>e.y){ e.st=1; e.u=0; e.d=P.x>e.x ? 1 : -1; e.x0=e.x; } }
      else { e.u+=dt/2.1; e.x=e.x0+e.d*e.u*150; e.y=e.y0+Math.sin(Math.min(1,e.u)*Math.PI)*e.dep; e.fl=e.d>0; if(e.u>=1){ e.st=0; e.y=e.y0; e.cd=0.8; } } }
    else if(k==="e"){ const u=(L.t+e.ph)%2.8; e.y=u<1.4 ? 200-(200-e.pk)*Math.sin(u/1.4*Math.PI) : 400; }
    else { e.vy+=1400*dt; if(e.vy>380) e.vy=380;
      if(k==="f"){ if(e.gr && (e.t%1.7)<dt*1.5){ e.vy=-300; e.vx=Math.sign(P.x-e.x)*34; e.gr=false; } if(e.gr) e.vx=0; e.fl=P.x>e.x; }
      else if(k==="q"){ e.vx=0; e.fl=P.x>e.x; if(e.thr>0) e.thr-=dt; e.cd-=dt; const dist=Math.abs(P.x-e.x);
        if(e.cd<=0 && dist<170 && Math.abs(P.y-e.y)<96){ const d=e.fl ? 1 : -1; L.shots.push({ x:e.x+(d>0 ? e.w-2 : -6), y:e.y+2, vx:d*Math.min(150,dist*1.25), vy:-215, t:0 }); e.thr=0.4; e.cd=2.3; } }
      else if(k==="sh"){ if(!e.st) e.vx=0; e.fl=e.vx>0; }
      else if(k==="s"){ /* (v1026, Eric: "The snails move to constant. Make them slide stop slide stop") a push of 0.7 s that eases in and out, then 0.5 s still */
        if(e.vx) e.sd=Math.sign(e.vx); else if(!e.sd) e.sd=-1; const ph=e.t%1.2; e.vx=ph<0.7 ? e.sd*46*Math.sin(ph/0.7*Math.PI) : 0; e.fl=e.sd>0; }
      else e.fl=e.vx>0;
      let nx=e.x+e.vx*dt; const rr=Math.floor((e.y+e.h-2)/T), wc=e.vx<0 ? Math.floor(nx/T) : Math.floor((nx+e.w)/T);
      if(e.vx && fwSolid(L,wc,rr)){ if(k==="sh" && e.st && "?BR".includes(L.G[rr][wc])){ const hp0=S.hp; S.hp=Math.max(3,S.hp); fwBump(S,wc,rr); S.hp=hp0; }   /* (v1130) a kicked shell opens blocks and breaks bricks it hits */
        e.vx=-e.vx; nx=e.x; if(k==="sh"){ try{ sfx("bounce",0,0.4); }catch(_){} } }
      let ny=e.y+e.vy*dt; e.gr=false; const rB=Math.floor((ny+e.h)/T); if(e.vy>=0){ for(const c of [Math.floor((nx+3)/T),Math.floor((nx+e.w-3)/T)]) if(fwSolid(L,c,rB)){ ny=rB*T-e.h; e.vy=0; e.gr=true; break; }
        if(!e.gr) for(const b of L.big){ if(!b.mv && nx+e.w>b.x+2 && nx<b.x+b.w-2 && e.y+e.h<=b.y+3 && ny+e.h>=b.y){ ny=b.y-e.h; e.vy=0; e.gr=true; break; } } }
      if((k==="s" || k==="g") && e.gr){ const ax=e.vx<0 ? nx+2 : nx+e.w-2, rb=Math.floor((ny+e.h+2)/T), cb=Math.floor(ax/T), below=fwSolid(L,cb,rb) || L.big.some(b=>ax>b.x && ax<b.x+b.w && Math.abs(ny+e.h-b.y)<3), spike=rb>0 && cb>=0 && cb<L.W && L.G[rb-1][cb]==="X"; if(!below || spike){ e.vx=-e.vx; nx=e.x; } }
      e.x=nx; e.y=ny; if(e.y>L.H*T+40) e.dead=9; }
    /* (v1130) a kicked shell knocks out whatever it meets, each one worth more */
    if(k==="sh" && e.st){ for(const o of L.en){ if(o===e || o.dead || o.k==="e" || Math.abs(o.x-e.x)>40) continue; if(o.x+o.w>e.x && o.x<e.x+e.w && o.y+o.h>e.y && o.y<e.y+e.h){ o.dead=0.001; o.vy=-160; fwChain(S,e.chain||0,o.x+o.w/2,o.y); e.chain=(e.chain||0)+1; try{ sfx("stomp"); }catch(_){} if(o.k==="sh"){ e.dead=0.001; e.vy=-160; } } } }
    if(S.mode==="play" && P.x+w>e.x+3 && P.x<e.x+e.w-3 && P.y+h>e.y+2 && P.y+(P.crouch ? (P.big ? 10 : 6) : 0)<e.y+e.h-2){
      const stomp=k!=="g" && k!=="e" && P.vy>40 && P.y+h-e.y<12;
      if(k==="sh"){ /* (v1130) the snail's shell: touch it or land on it to kick it away; land on a moving one to stop it */
        if(stomp && e.st){ e.st=0; e.vx=0; P.vy=-240; fwChain(S,S.chain||0,e.x+e.w/2,e.y); S.chain=(S.chain||0)+1; P.kick=0.2; try{ sfx("stomp"); }catch(_){} }
        else if(!e.st){ const d=(P.x+w/2<e.x+e.w/2) ? 1 : -1; e.st=1; e.vx=d*230; e.chain=0; P.kick=0.3; S.score+=100; if(stomp) P.vy=-200; try{ sfx("stomp"); }catch(_){} }
        else if(!(P.kick>0)) fwHurt(S); }
      else if(stomp){ P.vy=-240; fwChain(S,S.chain||0,e.x+e.w/2,e.y); S.chain=(S.chain||0)+1; try{ sfx("stomp"); }catch(_){}
        e.dead=0.001; e.sq=1; e.vy=0; }   /* (v1131, Eric: "No shells or holding at this time") */
      else fwHurt(S); } }
  if(L.burst){ for(const o of L.burst){ o.t+=dt; o.vy+=420*dt; o.x+=o.vx*dt; o.y+=o.vy*dt; if(o.y>10*T-14){ o.y=10*T-14; o.vy*=-0.5; o.vx*=0.7; } } if(L.burst.length && L.burst[0].t>3.2) L.burst=null; }
  /* (v1132) acorns flung back */
  for(let i=L.back.length-1;i>=0;i--){ const a=L.back[i]; a.t+=dt; a.vy+=320*dt; a.x+=a.vx*dt; a.y+=a.vy*dt; let gone=a.t>2.5 || a.y>210 || fwSolid(L,Math.floor((a.x+4)/T),Math.floor((a.y+4)/T));
    if(!gone) for(const e of L.en){ if(e.dead || e.k==="e") continue; if(a.x+7>e.x && a.x<e.x+e.w && a.y+7>e.y && a.y<e.y+e.h){ e.dead=0.001; e.vy=-160; fwChain(S,a.n,e.x+e.w/2,e.y); a.n++; try{ sfx("stomp"); }catch(_){} } }
    const B=L.boss; if(!gone && B && B.st!=="die" && B.inv<=0 && a.x+7>B.x && a.x<B.x+B.w && a.y+7>B.y && a.y<B.y+B.h){ gone=true; if(B.k==="nk" || B.st==="dizzy" || (B.k==="rb" && B.st==="stun")) fwBossHit(S,B); else { try{ sfx("bounce"); }catch(_){} } }
    if(gone){ L.back.splice(i,1); L.pops.push({ x:a.x-2, y:a.y-4, t:0.25 }); } }
  /* acorns in the air */
  for(let i=L.shots.length-1;i>=0;i--){ const a=L.shots[i]; a.t+=dt; a.vy+=600*dt; a.x+=a.vx*dt; a.y+=a.vy*dt;
    if(a.y>210 || a.t>4 || fwSolid(L,Math.floor((a.x+4)/T),Math.floor((a.y+6)/T))){ L.shots.splice(i,1); continue; }
    if(S.mode==="play" && P.x+w>a.x+1 && P.x<a.x+7 && P.y+h>a.y+1 && P.y+(P.crouch ? (P.big ? 10 : 6) : 0)<a.y+7){ L.shots.splice(i,1); fwHurt(S); } }
  for(let i=L.pops.length-1;i>=0;i--){ L.pops[i].t+=dt; if(L.pops[i].t>0.5) L.pops.splice(i,1); }
  for(let i=L.puffs.length-1;i>=0;i--){ const q=L.puffs[i]; q.t+=dt; q.vx*=(1-2.2*dt); q.vy=q.vy*(1-2.2*dt)+30*dt; q.x+=q.vx*dt; q.y+=q.vy*dt; if(q.t>0.9) L.puffs.splice(i,1); }
  for(let i=L.bits.length-1;i>=0;i--){ const b=L.bits[i]; b.t+=dt; b.vy+=1200*dt; b.x+=b.vx*dt; b.y+=b.vy*dt; if(b.t>1.2) L.bits.splice(i,1); }
  for(const k in L.bump){ L.bump[k]-=dt; if(L.bump[k]<=0) delete L.bump[k]; }
  fwBoss(S,dt); if(S.mode!=="play") return;
  /* the card at the end */
  L.cardT+=dt; if(S.mode==="play" && !L.D.room && P.x+w>L.goal*16+4){ S.card=FW_CARDS[Math.floor(L.cardT/0.12)%FW_CARDS.length]; S.mode="clear"; S.t=0; P.vx=0; P.sw=null; }
  /* the view follows, a little ahead of the way he faces; it never goes back (as the old games) */
  { const VW=S.vw||256, tx=P.x+w/2-VW/2+P.dir*20; S.camT=S.camT==null ? tx : S.camT+(tx-S.camT)*Math.min(1,dt*5); S.cam=Math.max(0,Math.min(L.W*16-VW,Math.max(S.cam-0,Math.round(S.camT))));
    const A=L.ar && L.ar.find(a=>a.st===1); if(A){ const ac=Math.round(A.c0*16+((A.c1-A.c0+1)*16-VW)/2); S.cam=S.cam<ac ? Math.min(ac,S.cam+Math.ceil(dt*240)) : ac; } } }
function fwTick(dt){ const S=R8.fw; if(!S) return; fwLoad(); const I=fwIn(); S.t+=dt; if(S.msgT>0) S.msgT-=dt;
  if(S.mode==="map"){ fwMapTick(S,I,dt); return; }
  if(S.mode==="play"){ fwPlay(S,I,dt); return; }
  if(S.mode==="cards"){ fwCardsTick(S,I,dt); return; }
  if(S.mode==="dead"){ const P=S.P; P.vy+=900*dt; P.y+=P.vy*dt; if(S.t>2.6){ S.lives--; S.hp=2; S.L=null; S.P=null; S.main=null; S.pipe=null; if(S.lives<0){ S.lives=0; try{ rgmOpen("over"); }catch(e){} S.mode="map"; } else S.mode="map"; S.t=0; } return; }
  if(S.mode==="clear"){ const L=S.L, P=S.P; if(S.t>0.6 && L.time>0){ const n=Math.min(L.time, 220*dt); L.time-=n; S.score+=Math.round(n*5)*10; }
    if(S.t>0.4){ P.vy+=1125*dt; let ny=P.y+P.vy*dt; const rB=Math.floor((ny+P.h)/16); if(fwSolid(L,Math.floor((P.x+6)/16),rB)){ ny=rB*16-P.h; P.vy=0; P.ground=true; } P.y=ny; if(P.ground){ P.x+=70*dt; P.dir=1; P.wd=(P.wd||0)+70*dt; } }
    if(S.t>3.6){ S.main=null; S.done[S.lvKey]=1; if(S.lvCh==="K"){ S.won=true; S.end=1; } if(S.card) S.cards.push(S.card); if(S.cards.length>=3){ const C=S.cards, same=C[0]===C[1] && C[1]===C[2], n=same ? FW_CARDUP[C[0]] : 1; S.cards=[]; S.lives+=n; S.msgT=2.2; S.msgTx=n+"UP"; S.msgSame=same; try{ sfx("heart"); }catch(e){} } S.card=null; S.L=null; S.P=null; S.mode=S.end===1 ? "end" : "map";
      { const TA={ "1":[["r","LUCKY JUMP MUSHROOM."],["f","..."]], "2":[["r","MY ORBS ARE STAYING WITH ME!"],["f","!!"]], "3":[["r","HEHEHE... KEEP TRYING."],["f","...?"]],
          "4":[["r","YOU WILL NEVER REACH MY CASTLE."],["f","GRRR..."]], "5":[["r","STILL HERE? HOW ANNOYING."],["f","..."]], "F":[["r","BRAMBLE WAS USELESS!"],["r","I WILL DO IT MYSELF."],["f","!!"]], "6":[["r","COME AND GET ME!"],["f","...!"]] }[S.lvCh];
        if(TA && S.mode==="map" && !fwFree()) S.rbSay={ q:TA.slice(), t:0 }; } if(S.end===1){ S.end=2; S.et=0; } S.t=0; } }
  if(S.mode==="end"){ S.et+=dt; if(S.et>12.5 && (I.aE || I.stE || I.bE)){ R8.fw=null; R8.title={ sel:0, t0:performance.now() }; } } }

/* (v1047, Eric: "castles need a mini boss and then big boss") the bosses. The fortress ends in the Nut King's room; the castle has the Nut
   King again and then Bramble, the hedgehog king. Three hits each. Beating one opens the door ahead and drops a heart.
   Nut King (the squirrel, crowned): hops at him twice, then throws three acorns in a spread; stomp him. A little quicker after each hit.
   Bramble (the hedgehog, crowned): walks at him (his spines hurt from above too), curls into a ball and rolls wall to wall, bouncing,
   then sits dizzy under spinning stars: stomp him then. Quicker after each hit. */
/* (v1201, Eric: "Free play mode shouldn't show the robotdude in retro level ... or in nes") in free play Robo isn't in the game:
   not over the map, no taunts, and Bramble (as before v1159) is the castle's last boss */
function fwFree(){ try{ return typeof RSTORY!=="undefined" && RSTORY.mode==="free"; }catch(e){ return false; } }
function fwBoss(S,dt){ const L=S.L, P=S.P, T=16; if(!L.ar || !L.ar.length) return;
  for(const A of L.ar){ if(A.st===0 && P.x>A.c0*T+40){ A.st=1; for(let r=1;r<10;r++) L.G[r][A.c0]="G";
      const k=(A.k==="rb" && fwFree()) ? "bb" : A.k, B={ k, A, hp:3, inv:0, sp:1, t:0, st:"wait", stT:0.9, x:(A.c1-4)*T, y:0, vx:0, vy:0, fl:false, gr:false, hops:0, thrown:false };
      if(k==="nk"){ B.w=30; B.h=38; } else if(k==="rb"){ B.w=40; B.h=48; B.st="enter"; B.stT=1.2; B.x=(A.c1-3)*T; B.ey=-70; B.bt=1.0; } else { B.w=40; B.h=40; } B.y=k==="rb" ? -70 : 10*T-B.h; L.boss=B; try{ sfx("stomp"); }catch(e){} } }
  const B=L.boss; if(!B) return; const A=B.A, xl=(A.c0+1)*T, xr=A.c1*T;
  B.t+=dt; if(B.inv>0) B.inv-=dt; B.stT-=dt;
  if(B.st==="die"){ B.vy+=900*dt; B.y+=B.vy*dt; B.x+=B.vx*dt; if(B.stT<=0){ L.boss=null; A.st=2; for(let r=1;r<10;r++){ L.G[r][A.c1]="."; } for(let i=0;i<4;i++) L.bits.push({ x:A.c1*T+4+(i%2)*8, y:8*T+(i>>1)*8, vx:(i%2 ? 60 : -60), vy:-200-(i>>1)*60, t:0 });
      const mx=Math.round((A.c0+A.c1)/2)*T; L.items.push({ x:mx+1, y:9*T-12, y1:9*T-30, t:0 }); try{ sfx("heart"); }catch(e){} } return; }
  const face=()=>{ B.fl=P.x+P.w/2>B.x+B.w/2; }, dirP=()=>P.x+P.w/2>B.x+B.w/2 ? 1 : -1;
  /* (v1159, Eric: Robo replaces Bramble as the castle's last boss) Robo: hovers over the room dropping green bolts, winds up, dives at
     him, crashes into the floor and sits dazed: stomp him then (or fling a bolt back with the rope). Three hits; quicker each time.
     Beating him bursts the orbs he stole out of him. */
  if(B.k==="rb"){ const hy=2.0*T+Math.sin(B.t*3)*5, cx=P.x+P.w/2-B.w/2, ease=(a,b,k)=>a+(b-a)*Math.min(1,k);
    if(B.st==="enter"){ B.y=ease(B.y,hy,dt*3); face(); if(B.stT<=0){ B.st="hover"; B.stT=2.8/B.sp; } }
    else if(B.st==="hover"){ face(); B.y=ease(B.y,hy,dt*4); B.x+=Math.max(-1,Math.min(1,(cx-B.x)/30))*62*B.sp*dt; B.bt-=dt;
      if(B.bt<=0){ B.bt=0.85/B.sp; L.shots.push({ x:B.x+B.w/2-4, y:B.y+B.h-10, vx:0, vy:30, t:0, bolt:1 }); try{ sfx("lasso"); }catch(e){} }
      if(B.stT<=0){ B.st="wind"; B.stT=0.55; } }
    else if(B.st==="wind"){ face(); B.y-=26*dt; B.x+=Math.sin(B.t*60)*0.8; if(B.stT<=0){ B.st="dive"; const tx=cx, ty=10*T-B.h, d=Math.hypot(tx-B.x,ty-B.y)||1; B.vx=(tx-B.x)/d*300*B.sp; B.vy=(ty-B.y)/d*300*B.sp; } }
    else if(B.st==="dive"){ B.x+=B.vx*dt; B.y+=B.vy*dt; if(B.y+B.h>=10*T){ B.y=10*T-B.h; B.vx=0; B.vy=0; B.st="stun"; B.stT=1.7; try{ sfx("stomp"); }catch(e){} for(let i=0;i<4;i++) L.bits.push({ x:B.x+B.w/2+(i%2 ? 6 : -10), y:10*T-6, vx:(i%2 ? 70 : -70), vy:-160-(i>>1)*50, t:0 }); } }
    else if(B.st==="stun"){ if(B.stT<=0){ B.st="rise"; B.stT=0.8; } }
    else if(B.st==="hurt"){ if(B.stT<=0){ B.st="rise"; B.stT=0.8; } }
    else if(B.st==="rise"){ B.y=ease(B.y,hy,dt*3.5); face(); if(B.stT<=0){ B.st="hover"; B.stT=2.8/B.sp; B.bt=0.5; } }
    B.x=Math.max(xl,Math.min(xr-B.w,B.x)); }
  else if(B.k==="nk"){
    if(B.st==="wait" || B.st==="stand" || B.st==="hurt"){ if(B.gr) B.vx=0; face(); if(B.stT<=0){ if(B.hops>=2){ B.st="throw"; B.stT=0.75; B.thrown=false; B.hops=0; } else { B.st="hop"; B.vy=-360; B.vx=dirP()*105*B.sp; B.gr=false; B.hops++; } } }
    else if(B.st==="throw"){ face(); if(!B.thrown && B.stT<0.45){ B.thrown=true; const d=B.fl ? 1 : -1; for(const v of [[70,-250],[115,-300],[165,-240]]) L.shots.push({ x:B.x+B.w/2+d*8, y:B.y+4, vx:d*v[0]*B.sp, vy:v[1], t:0 }); try{ sfx("lasso"); }catch(e){} } if(B.stT<=0){ B.st="stand"; B.stT=0.6/B.sp; } }
    else if(B.st==="hop"){ if(B.gr){ B.st="stand"; B.stT=0.45/B.sp; } }
  } else {
    if(B.st==="wait" || B.st==="walk" || B.st==="hurt"){ face(); B.vx=B.st==="walk" ? dirP()*42*B.sp : 0; if(B.stT<=0){ if(B.st==="walk"){ B.st="curl"; B.stT=0.4; B.vx=0; } else { B.st="walk"; B.stT=2.0; } } }
    else if(B.st==="curl"){ if(B.stT<=0){ B.st="roll"; B.stT=3.6; B.vx=dirP()*190*B.sp; } }
    else if(B.st==="roll"){ if(B.stT<=0 && B.gr){ B.st="dizzy"; B.stT=2.4; B.vx=0; } }
    else if(B.st==="dizzy"){ B.vx=0; if(B.stT<=0){ B.st="walk"; B.stT=1.6; } }
  }
  /* move: gravity, the room's walls */
  if(B.k!=="rb"){ B.vy+=1300*dt; if(B.vy>420) B.vy=420; B.x+=B.vx*dt; B.y+=B.vy*dt;
  if(B.x<xl){ B.x=xl; if(B.st==="roll"){ B.vx=Math.abs(B.vx); B.vy=-230; try{ sfx("bounce"); }catch(e){} } else B.vx=0; }
  if(B.x+B.w>xr){ B.x=xr-B.w; if(B.st==="roll"){ B.vx=-Math.abs(B.vx); B.vy=-230; try{ sfx("bounce"); }catch(e){} } else B.vx=0; }
  B.gr=false; if(B.y+B.h>=10*T){ B.y=10*T-B.h; B.vy=0; B.gr=true; } }
  /* touching him */
  const w=P.w, h=P.h; if(S.mode==="play" && B.inv<=0 && P.x+w>B.x+2 && P.x<B.x+B.w-2 && P.y+h>B.y+2 && P.y<B.y+B.h){
    const fromAbove=P.vy>40 && P.y+h-B.y<18, soft=B.k==="nk" ? true : B.k==="rb" ? (B.st==="stun" || B.st==="hurt") : B.st==="dizzy";
    if(fromAbove && soft){ P.vy=-300; fwBossHit(S,B); }
    else if(!(B.k==="bb" && B.st==="dizzy") && !(B.k==="rb" && (B.st==="stun" || B.st==="hurt"))) fwHurt(S); } }
/* a hit on a boss: from a stomp, or (v1132) an acorn flung back with the rope */
function fwBossHit(S,B){ const L=S.L, P=S.P; B.hp--; B.inv=1.1; S.score+=1000; try{ sfx("stomp"); }catch(e){}
  if(B.hp<=0 && B.k==="rb"){ S.rbBeat=1; try{ localStorage.setItem("fungoRoboNes","1"); }catch(e){} L.burst=[]; for(let i=0;i<30;i++){ const an=Math.random()*Math.PI*2, v=90+Math.random()*170; L.burst.push({ x:B.x+B.w/2-6, y:B.y+B.h/2-7, vx:Math.cos(an)*v, vy:Math.sin(an)*v-120, t:0 }); } try{ sfx("heart"); }catch(e){} }
  if(B.hp<=0){ B.st="die"; B.stT=1.6; B.vy=-320; B.vx=(P.x+P.w/2>B.x+B.w/2 ? -1 : 1)*40; S.score+=5000; L.tp.push({ x:B.x+B.w/2-12, y:B.y-8, t:0, s:"5000" }); }
  else { B.st="hurt"; B.stT=0.6; B.sp*=1.2; B.vx=0; if(B.k==="nk") B.hops=0; } }
function fwDrawBoss(g,S,cam,t){ const B=S.L.boss; if(!B) return; if(B.inv>0 && B.st!=="die" && Math.floor(t*20)%2) return;
  if(B.k==="rb"){ fwDrawRobo(g, B.x+B.w/2-cam, B.y+B.h, (B.st==="stun"||B.st==="hurt") ? 4 : Math.floor(t*(B.st==="dive" ? 16 : 10))%4, B.fl, 2, B.st==="die", t);
    if(B.st==="stun"){ for(let i=0;i<3;i++){ const u=t*4+i*2.09; fwT(g,"dzStar",B.x+B.w/2-cam-2+Math.cos(u)*14,B.y+2+Math.sin(u)*4); } } return; }
  /* (v1048) Eric's own drawings, one each; rolling = his drawing turned in quarter turns (pixels kept), throwing = a little lift */
  const n=B.k==="nk" ? "knk" : "kbb", a0=FW_AT[n], a=[a0[0],a0[1],a0[2]*2,a0[3]*2], x=B.x+B.w/2-cam-a[2]/2, y=B.y+B.h-a[3]-(B.k==="nk" && B.st==="throw" && !B.thrown ? 2 : 0)-(B.k==="bb" && B.st==="walk" && Math.floor(t*6)%2 ? 1 : 0);
  if(B.st==="roll" || B.st==="curl"){ const q=Math.floor(t*(B.st==="roll" ? 14 : 6))%4*(B.vx<0 ? -1 : 1); g.save(); g.translate(Math.round(x+a[2]/2),Math.round(y+a[3]/2)); g.rotate(q*Math.PI/2); g.drawImage(FW.t,a0[0],a0[1],a0[2],a0[3],-Math.floor(a[2]/2),-Math.floor(a[3]/2),a[2],a[3]); g.restore(); return; }
  if(B.st==="die"){ g.save(); g.translate(Math.round(x+a[2]/2),Math.round(y+a[3]/2)); g.scale(B.fl ? -1 : 1,-1); g.drawImage(FW.t,a0[0],a0[1],a0[2],a0[3],-a[2]/2,-a[3]/2,a[2],a[3]); g.restore(); return; }
  fwT2(g,n,x,y,B.fl);
  if(B.st==="dizzy"){ for(let i=0;i<3;i++){ const u=t*4+i*2.09; fwT(g,"dzStar",B.x+B.w/2-cam-2+Math.cos(u)*14,B.y-10+Math.sin(u)*4); } } }
/* (v1159) Robo's pixel sprite (models/fw_robo.png, made from his Blender rig: moth/pix/pix2.py): boss frames 31 x 30 (fly 0-3, sit 4)
   drawn at 2x like the kings, map frames 18 x 18 at 1x. (cx, by) = the middle of his feet */
function fwDrawRobo(g,cx,by,f,flip,sc,dead,t){ const R=FW.robo; if(!R || !R.naturalWidth) return; const big=sc>1, w=big ? 31 : 18, h=big ? 30 : 18, sy=big ? 0 : 30;
  const X=Math.round(cx), Y=Math.round(by); g.save(); g.translate(X,Y); g.scale((flip ? -1 : 1)*sc, (dead ? -1 : 1)*sc); g.drawImage(R,f*w,sy,w,h,-Math.floor(w/2),dead ? 0 : -h,w,h); g.restore(); }
/* ----- drawing ----- */
function fwBig(g,b,cam){ const x=Math.round(b.x-cam), y=Math.round(b.y), w=b.w, h=b.h;
  if(b.c==="cloud"){ for(let i=0;i<w;i+=16) fwT(g, i===0 ? "cloud_l" : (i===w-16 ? "cloud_r" : "cloud_m"), x+i, y-2); return; }
  if(b.c==="plank"){ g.fillStyle="#000"; g.fillRect(x+3,y+8,w,3); fwT(g,"plank",x,y); return; }
  if(b.c==="switch"){ fwT(g, b.pr ? "sw1" : "sw0", x, y); return; }
  const a=FW_AT["big_"+b.c]; g.fillStyle="#000"; g.fillRect(x+w,y+8,8,h-8); g.fillRect(x+w,y+6,6,2);
  for(let j=0;j<h;j+=16) for(let i=0;i<w;i+=16){ const sx=i===0 ? 0 : (i===w-16 ? 32 : 16), sy=j===0 ? 0 : (j===h-16 ? 32 : 16); g.drawImage(FW.t,a[0]+sx,a[1]+sy,16,16,x+i,y+j,16,16); } }
function fwHud(g,S,x,y,VW){ const CY="#b0f0f8", GR="#586070", L=S.L; g.fillStyle="#000"; g.fillRect(x,y,VW,48);
  const x0=x+Math.floor((VW-256)/2)+8, y0=y+8, x1=x0+151, y1=y0+27; g.fillStyle=CY; g.fillRect(x0+2,y0,148,1); g.fillRect(x0+2,y1,148,1); g.fillRect(x0,y0+2,1,24); g.fillRect(x1,y0+2,1,24); g.fillRect(x0+1,y0+1,1,1); g.fillRect(x1-1,y0+1,1,1); g.fillRect(x0+1,y1-1,1,1); g.fillRect(x1-1,y1-1,1,1);
  fwTxt(g,"WORLD 1",x0+6,y0+4);
  const HP=S.hp;   /* (v1047, Eric: "when i said you start little that was only on the first world. you should keep your heart level all the way") his hearts carry from level to level; a house adds one at once; only losing a life (or a new game) puts him back to 2 */
  if(S.pw==="rb") fwT(g,"cShoe",x0+48,y0+1);
  for(let i=0;i<Math.max(3,Math.min(5,HP));i++){ if(i<HP) fwT(g,"heart",x0+62+i*9,y0+3); else { g.fillStyle=GR; g.fillRect(x0+64+i*9,y0+6,3,2); } }
  fwT(g,"orbS",x0+110,y0+3); fwTxt(g,String(S.orbs%100).padStart(2,"0"),x0+120,y0+4);
  { const c="#fcfcfc"; g.fillStyle=c; g.fillRect(x0+6,y0+15,9,1); g.fillRect(x0+6,y0+23,9,1); g.fillRect(x0+5,y0+16,1,7); g.fillRect(x0+15,y0+16,1,7); fwTxt(g,"F",x0+8,y0+16,c); }
  fwTxt(g,"X"+S.lives,x0+19,y0+16); fwTxt(g,String(S.score%10000000).padStart(7,"0"),x0+46,y0+16); fwT(g,"clock",x0+102,y0+15); fwTxt(g,String(L ? Math.ceil(L.time) : 0).padStart(3,"0"),x0+112,y0+16);
  for(let i=0;i<3;i++){ const cx=x0+160+i*26; g.fillStyle=CY; g.fillRect(cx,y0-2,24,1); g.fillRect(cx,y0+29,24,1); g.fillRect(cx,y0-2,1,32); g.fillRect(cx+23,y0-2,1,32); const cd=S.cards[i]; if(cd) fwCard(g,cd,cx+12,y0+14); } }
/* (v1031, Eric: "come up with what flashing cards fungo can get at the end of the level") three cards flash at the end of every level,
   his things: a spore orb, a golden acorn, his rainbow sneaker. Three cards fill the row; three alike pay more lives: orbs 2, acorns 3,
   sneakers 5; any three 1. x, y = the middle of the card */
const FW_CARDS=["o","a","s"], FW_CARDUP={ o:2, a:3, s:5 };
function fwCard(g,cd,x,y){ const n=cd==="o" ? "orb0" : cd==="a" ? "cAcorn" : "cShoe", a=FW_AT[n]; g.drawImage(FW.t,a[0],a[1],a[2],a[3],Math.round(x-a[2]/2),Math.round(y-a[3]/2),a[2],a[3]); }
function fwRender(g,ow,oh,t,tv){ const S=R8.fw; fwLoad(); try{ fwmTick(); }catch(e){ window.__fwmErr=String(e&&e.stack||e); }
  const VW=Math.min(ow,304), fx=Math.floor((ow-VW)/2), fy=tv ? 0 : Math.max(0,Math.round((oh-240)*0.3)); S.vw=VW;
  g.fillStyle="#000"; g.fillRect(0,0,ow,oh); if((FW.ok&3)!==3){ return; }
  g.save(); g.beginPath(); g.rect(fx,fy,VW,240); g.clip(); g.translate(fx,fy);
  if(S.mode==="end"){ fwDrawEnd(g,S,VW,t); g.restore(); return; }
  if(S.mode==="map") fwDrawMap(g,S,VW,t); else if(S.mode==="cards" && S.cg) fwDrawCards(g,S,VW,t); else fwDrawLevel(g,S,VW,t);
  fwHud(g,S,0,192,VW);
  if(S.mode==="map" && S.intro!=null && S.intro<0.5){ g.fillStyle="#000"; g.globalAlpha=[0.8,0.6,0.4,0.2][Math.floor(S.intro/0.125)]||0; g.fillRect(0,0,VW,240); g.globalAlpha=1; }   /* the map comes up out of the dark in four steps */
  g.restore(); }
/* (v1047, Eric: "and then what happens when you beat the final castle?") The ending, on the title's stage: the curtain rises on a day
   stage; he walks out; the creatures of the world come on from the right and line up beside him, the two crowned kings last; orbs burst
   overhead; WORLD 1 CLEAR / THE END with his score; the curtain comes down. A press after that goes back to the title. */
function fwDrawEnd(g,S,VW,t){ const e=S.et||0, cx=VW>>1, FL=196, lerp=(a,b,k)=>a+(b-a)*Math.max(0,Math.min(1,k));
  g.fillStyle="#f4cc90"; g.fillRect(0,0,VW,FL); fwT(g,"cloud3",18,44); fwT(g,"cloud2",VW-70,58); fwT(g,"cloud2",cx-20,30);
  { const a=FW_AT.bushBig; fwT(g,"bushBig",-30,FL-a[3]); fwT(g,"bushBig",VW-72,FL-a[3]); }
  const foot=(n,x,flip,up)=>{ const a=FW_AT[n]; fwTF(g,n,x-a[2]/2,FL-a[3]-(up||0),flip); };
  /* the cast, right of him, each walking on in turn */
  const cast=[["snail",0],["frog",0],["squirrel",0],["hedge",0],["bee",1],["nk",0],["bb",0]], hx=Math.round(VW*0.2);
  const slot=[hx+30,hx+48,hx+68,hx+88,hx+106,hx+136,hx+186].map(x=>Math.min(x,VW-22));
  for(let i=cast.length-1;i>=0;i--){ const k=cast[i][0], st=2.4+i*0.45, q=(e-st)/1.6; if(q<=0) continue; const x=lerp(VW+30,slot[i],q), mv=q<1, cheer=e>6.4 && Math.floor((e-6.4)*2.5+i)%3===0;
    if(k==="snail") foot("snail"+(mv ? Math.floor(t*6)%2 : 0),x,false);
    else if(k==="frog") foot(mv || cheer ? "frog1" : "frog0",x,false,mv ? Math.abs(Math.sin(t*7))*8 : cheer ? 6 : 0);
    else if(k==="squirrel") foot(cheer ? "squirrel1" : "squirrel0",x,false,mv ? Math.abs(Math.sin(t*8))*4 : 0);
    else if(k==="hedge") foot("hedge"+(mv ? Math.floor(t*6)%2 : 0),x,false);
    else if(k==="bee") fwTF(g,"bee"+(Math.floor(t*14)%2),x-8,FL-46+Math.sin(t*3)*5,false);
    else if(k==="nk"){ const a=FW_AT.knk; fwT2(g,"knk",x-a[2],FL-a[3]*2-(mv ? Math.abs(Math.sin(t*6))*5 : cheer ? 4 : 0),false); }
    else { const a=FW_AT.kbb; fwT2(g,"kbb",x-a[2],FL-a[3]*2-(mv ? Math.floor(t*6)%2 : 0),false); } }
  /* him */
  { let f=0, x=hx, up=0; if(e<1.6) x=-20; else if(e<3.2){ x=lerp(-20,hx,(e-1.6)/1.6); f=1+Math.floor(e*9)%2; }
    else if(e>6.2){ const j=(e-6.2)%2.2; if(j<0.7){ up=Math.sin(j/0.7*Math.PI)*34; f=3; } }
    if(e>=1.6) fwHero(g,f,x,FL-up,false); }
  /* orbs burst overhead */
  for(const [bt,bx,by] of [[6.4,0.3,50],[7.1,0.7,40],[7.8,0.5,60],[8.6,0.2,36],[9.3,0.8,52]]){ const q=e-bt; if(q<0 || q>1.4) continue;
    for(let i=0;i<10;i++){ const a=i/10*6.2832, r=q*46, x=VW*bx+Math.cos(a)*r, y=by+Math.sin(a)*r+q*q*18; if(q<1.1 || Math.floor(t*16)%2) fwT(g,"orb"+(Math.floor(t*8+i)%4),x-6,y-7); } }
  /* the words */
  const txt=(s,y,sc,c)=>{ const x=cx-Math.floor(s.length*3*sc)+sc; for(const o of [[-1,0],[1,0],[0,-1],[0,1],[1,1]]) rgmText8(g,s,x+o[0]*sc,y+o[1]*sc,sc,"#000"); rgmText8(g,s,x,y,sc,c); };
  if(e>5.4) txt("WORLD 1 CLEAR",30,1,"#fcfcfc");
  if(e>6.2) txt("THE END",44,2,"#f8c428");
  if(e>7.0) txt("SCORE "+String(S.score%10000000).padStart(7,"0"),66,1,"#fcfcfc");
  /* the floor and the curtain (up from 0.3 s, down again from 10.5 s) */
  { const NV="#181848", CR="#fcf4dc"; g.fillStyle=NV; g.fillRect(0,FL,VW,48); g.fillStyle=CR; g.fillRect(0,FL+1,VW,2);
    const rowsY=[[5,7],[12,11],[23,21]], off=(VW-256)/2; for(let r=0;r<3;r++){ const y=FL+rowsY[r][0], h=rowsY[r][1]; for(let c=-1;c<VW/16+1;c++){ if(((c+r)&1)===0){ g.fillStyle=CR; g.fillRect(Math.round(off%32)+c*16,y,16,h); } } } }
  { const yb=Math.round(e<10.5 ? lerp(FL,22,(e-0.3)/1.8) : lerp(22,FL,(e-10.5)/1.6)), off=Math.floor((VW-256)/2)%16; for(let x=off-16;x<VW;x+=16){ for(let y=yb-16;y>-8;y-=8) fwT(g,"curt",x,y); fwT(g,"curtHem",x,yb-8); } } }
/* ----- the title (v1023, Eric, with his SUPER FUNGO logo, a mock and a clip of Mario 3's opening: "Remake the title screen to use this
   logo make the rest resemble what's in this game, fungi running around. The frog and squirrels etc. Use the curtain but make it slightly
   different color same with checkerboard. Match the transition moments for intro and into the map." / "Replace and remove the old game
   for nes"). The moments, in order, as that opening has them: the curtain down over a checker floor; it rises on a dark stage; he runs
   in from one side and a squirrel from the other, it throws, he jumps; the logo drops in and lands with a jolt; the stage turns to day
   (hills, clouds) and the creatures of this game wander it; the start line appears. A press before that skips to it; a press then
   starts. The map then comes up out of the dark behind a WORLD 1 panel, the panel goes, he appears in a burst of stars.
   Curtain and floor are drawn here in other colours (crimson, navy and cream); the logo is his. ----- */
const FWT_MENU=9.4;
function fwTitleGo(T){ const e=(performance.now()-(T.f0||performance.now()))/1000+(T.skip||0); if(e<FWT_MENU){ T.skip=(T.skip||0)+(FWT_MENU-e); return false; } return true; }
function fwTitleRender(g,ow,oh,T,tv,quiet){ fwLoad(); const now=performance.now(); if(!T.f0) T.f0=now; if(!quiet){ try{ fwmTick(); }catch(e){ window.__fwmErr=String(e&&e.stack||e); } }
  const VW=Math.min(ow,304), fx=Math.floor((ow-VW)/2), fy=tv ? 0 : Math.max(0,Math.round((oh-240)*0.3)), e=(now-T.f0)/1000+(T.skip||0), cx=VW>>1, FL=196, day=e>=6.2, u=e-6.2, t=now/1000;
  g.fillStyle="#000"; g.fillRect(0,0,ow,oh); if((FW.ok&7)!==7) return;
  const lerp=(a,b,k)=>a+(b-a)*Math.max(0,Math.min(1,k)), jolt=(e>=5.7 && e<5.95) ? [3,-2,1][Math.floor((e-5.7)/0.084)]||0 : 0;
  g.save(); g.beginPath(); g.rect(fx,fy,VW,240); g.clip(); g.translate(fx,fy+jolt);
  g.fillStyle=(e>=6.2 && e<6.28) ? "#fcfcfc" : day ? "#f4cc90" : "#000"; g.fillRect(0,-4,VW,FL+4);
  if(day){ fwT(g,"cloud3",18,44); fwT(g,"cloud2",VW-70,58); fwT(g,"cloud2",cx-20,30);
    { const a=FW_AT.bushBig; fwT(g,"bushBig",-30,FL-a[3]); fwT(g,"bushBig",VW-72,FL-a[3]); const m=FW_AT.bushMed; fwT(g,"bushMed",VW-104,FL-m[3]); } }
  /* the logo: drops from 5.0, lands at 5.7 */
  if(e>=5.0){ const ly=Math.round(lerp(-100,30,(e-5.0)/0.7)); g.drawImage(FW.l,cx-Math.floor(FW.l.width/2),ly); }
  /* who is on the stage */
  const foot=(n,x,flip,up)=>{ const a=FW_AT[n]; fwTF(g,n,x-a[2]/2,FL-a[3]-(up||0),flip); }, hx0=cx-44;
  if(!day){ /* he runs in from the left, a squirrel hops in from the right; it throws, he jumps */
    if(e>=2.2){ const x=lerp(-16,hx0,(e-2.2)/1.1), run=e<3.3, j=(e>=4.4 && e<5.4) ? Math.sin((e-4.4)*Math.PI)*58 : 0; fwHero(g, j ? 3 : run ? 1+Math.floor(e*9)%2 : 0, x, FL-j, false); }
    if(e>=2.6){ const k=Math.min(1,(e-2.6)/1.0), x=lerp(VW+12,cx+52,k), hop=k<1 ? Math.abs(Math.sin(k*Math.PI*4))*8 : 0; foot((e>=4.1 && e<4.5) ? "squirrel1" : "squirrel0",x,false,hop);
      if(e>=4.1 && e<4.95){ const q=(e-4.1)/0.85; fwTF(g,"acorn",lerp(cx+40,hx0-40,q),FL-22-Math.sin(q*Math.PI)*18,Math.floor(e*8)%2===1); } } }
  else { /* day: the creatures of this game wander the stage; he runs out, throws his rope, comes back and waits by the hill */
    const W2=VW+48;
    { const p=u%1.2, d=Math.floor(u/1.2)*16+(p<0.7 ? 8*(1-Math.cos(p/0.7*Math.PI)) : 16), x=VW+20-(d%W2); foot("snail"+(p<0.7 ? Math.floor(t*6)%2 : 0),x,false); }
    { const tt=u+3, n=Math.floor(tt/1.1), p=tt%1.1, air=p<0.6, x=-24+((n+(air ? p/0.6 : 1))*26)%W2; foot(air ? "frog1" : "frog0",x,true,air ? Math.sin(p/0.6*Math.PI)*16 : 0); }
    { const x=-24+((u*30+60)%W2); foot("hedge"+(Math.floor(t*6)%2),x,true); }
    { const x=-24+((u*42+150)%W2); fwTF(g,"bee"+(Math.floor(t*14)%2),x-8,96+Math.sin(u*3)*10,true); }
    { const sx=VW-34, th=(u%3.6); foot(th<0.4 ? "squirrel1" : "squirrel0",sx,false); if(th<0.9){ const q=th/0.9; fwTF(g,"acorn",sx-12-q*84,FL-24-Math.sin(q*Math.PI)*26+q*18,Math.floor(t*8)%2===1); } }
    let f=0, x=44, flip=false, up=0;
    if(u<1.3){ x=lerp(hx0,cx+40,u/1.3); f=1+Math.floor(e*9)%2; }
    else if(u<1.9){ x=cx+40; f=4; const len=Math.round(58*Math.sin((u-1.3)/0.6*Math.PI)), C=["#f83828","#f89818","#f8e048","#48c848","#48b8f8","#a060f8"], x0=x+14, y0=FL-15; g.fillStyle="#000"; g.fillRect(x0-1,y0-1,len+2,3); for(let i=0;i<len;i++){ g.fillStyle=C[Math.floor(i/3+t*10)%6]; g.fillRect(x0+i,y0,1,1); } }
    else if(u<3.1){ x=lerp(cx+40,44,(u-1.9)/1.2); f=1+Math.floor(e*9)%2; flip=true; }
    else { const jt=(u-3.1)%5.5; if(jt>4.6){ up=Math.sin((jt-4.6)/0.9*Math.PI)*40; f=3; } }
    fwHero(g,f,x,FL-up,flip); }
  /* the floor: a line, then checkers that grow toward the front (navy and cream) */
  { const NV="#181848", CR="#fcf4dc"; g.fillStyle=NV; g.fillRect(0,FL,VW,44+4); g.fillStyle=CR; g.fillRect(0,FL+1,VW,2);
    const rowsY=[[5,7],[12,11],[23,21]], off=(VW-256)/2; for(let r=0;r<3;r++){ const y=FL+rowsY[r][0], h=rowsY[r][1]; for(let c=-1;c<VW/16+1;c++){ if(((c+r)&1)===0){ g.fillStyle=CR; g.fillRect(Math.round(off%32)+c*16,y,16,h); } } } }
  /* the curtain: down, then up to a valance */
  { const yb=Math.round(e<0.8 ? FL : lerp(FL,22,(e-0.8)/2.4)), off=Math.floor((VW-256)/2)%16; for(let x=off-16;x<VW;x+=16){ for(let y=yb-16;y>-8;y-=8) fwT(g,"curt",x,y); fwT(g,"curtHem",x,yb-8); } }
  /* the start line */
  if(e>=FWT_MENU){ const s="1 PLAYER GAME", x=cx-Math.floor(s.length*3)+4, y=150; for(const o of [[-1,-1],[0,-1],[1,-1],[-1,0],[1,0],[-1,1],[0,1],[1,1],[1,2],[0,2],[2,1]]) rgmText8(g,s,x+o[0],y+o[1],1,"#000"); rgmText8(g,s,x,y,1,"#fcfcfc"); if(Math.floor(t*3)%2===0){ g.fillStyle="#000"; for(let i=-1;i<5;i++) g.fillRect(x-12+i,y-1+Math.max(0,i),2,9-Math.max(0,i)*2); g.fillStyle="#d82800"; for(let i=0;i<4;i++) g.fillRect(x-11+i,y+i,1,7-i*2); } }
  g.restore(); }
function fwDrawMap(g,S,VW,t){ const CY="#b0f0f8", mx=Math.floor((VW-256)/2), bx=mx+8, oy=36, fr=Math.floor(t*2)%2, open=!!S.done[FW_FKEY], NC=15, NR=9, title=S.won ? "WORLD 1 CLEAR" : "WORLD 1", tw=title.length*6+30, tx=mx+128-Math.floor(tw/2);
  /* the plaque, centred over the board */
  g.fillStyle="#fcfcfc"; g.fillRect(tx-1,7,tw+2,20); g.fillStyle=CY; g.fillRect(tx,8,tw,18); g.fillStyle="#000"; g.fillRect(tx+1,9,tw-2,1); g.fillRect(tx+1,24,tw-2,1); g.fillRect(tx+1,9,1,16); g.fillRect(tx+tw-2,9,1,16); fwTxt(g,title,tx+8,14,"#000"); fwT(g,"orbS",tx+tw-16,13);
  /* the board: a salmon rim, a black line, flat ground */
  g.fillStyle="#f0bc98"; g.fillRect(bx-5,oy-5,NC*16+10,NR*16+10); g.fillStyle="#000"; g.fillRect(bx-2,oy-2,NC*16+4,NR*16+4);
  const Wt=(c,r)=>r<0 || r>=NR || c<0 || c>=NC || FW_DECO[r][c]==="w", SH="#80d010";
  for(let r=0;r<NR;r++) for(let c=0;c<NC;c++){ const ch=FW_MAP[r][c], dc=FW_DECO[r][c], x=bx+c*16, y=oy+r*16;
    if(dc==="w"){ fwT(g,"mWater"+fr,x,y);   /* the bank: grass along every side that meets land, a dark edge under the top and left banks */
      if(!Wt(c,r-1)) for(let i=0;i<16;i++){ const k=((i+c*5)>>1)&1; g.fillStyle=SH; g.fillRect(x+i,y,1,2+k); g.fillStyle="#000"; g.fillRect(x+i,y+2+k,1,2); }
      if(!Wt(c-1,r)) for(let i=0;i<16;i++){ const k=((i+r*5)>>1)&1; g.fillStyle=SH; g.fillRect(x,y+i,2+k,1); g.fillStyle="#000"; g.fillRect(x+2+k,y+i,1,1); }
      if(!Wt(c,r+1)) for(let i=0;i<16;i++){ const k=((i+c*3)>>1)&1; g.fillStyle=SH; g.fillRect(x+i,y+14-k,1,2+k); }
      if(!Wt(c+1,r)) for(let i=0;i<16;i++){ const k=((i+r*3)>>1)&1; g.fillStyle=SH; g.fillRect(x+14-k,y+i,2+k,1); } }
    else fwT(g,"mGround",x,y);
    const dn=dc==="t" ? "mTree"+fr : dc==="r" ? "mRock" : dc==="h" ? "mHill" : dc==="f" ? "mFlower"+fr : dc==="b" ? "mBush"+fr : null; if(dn && ch===".") fwT(g,dn,x,y);
    if(ch==="-") fwT(g,"mPathH",x,y); else if(ch==="|") fwT(g,"mPathV",x,y); else if(ch==="=") fwT(g,"mBridge",x,y);
    else if(ch!=="."){ fwT(g,"mPathX",x,y); const G=FW_AT.mGround; g.fillStyle="#000";   /* a turn or a stop shows only the arms that lead somewhere */
      if(!fwPathCh(c,r-1)){ g.drawImage(FW.t,G[0],G[1],16,4,x,y,16,4); g.fillRect(x+5,y+4,6,1); } if(!fwPathCh(c,r+1)){ g.drawImage(FW.t,G[0],G[1]+12,16,4,x,y+12,16,4); g.fillRect(x+5,y+11,6,1); }
      if(!fwPathCh(c-1,r)){ g.drawImage(FW.t,G[0],G[1],4,16,x,y,4,16); g.fillRect(x+4,y+5,1,6); } if(!fwPathCh(c+1,r)){ g.drawImage(FW.t,G[0]+12,G[1],4,16,x+12,y,4,16); g.fillRect(x+11,y+5,1,6); }
      const key=c+","+r, n=ch==="S" ? "mStart" : ch==="H" ? (S.done[key] ? "mDone" : "mHouse") : ch==="N" ? (S.done[key] ? "mDone" : "mCard") : ch==="L" ? (open ? null : "mLock") : ch==="F" ? (S.done[key] ? "mDone" : "mFort") : ch==="K" ? "mCastle" : (FW_LV[ch] ? (S.done[key] ? "mDone" : "mLv"+ch) : null);
      if(n) fwT(g,n,x,y); else fwT(g,"mDot",x+4,y+4); if(ch==="S") fwTxt(g,"GO",x+3,y+5,"#000"); } }
  let hx=S.mc, hy=S.mr, walking=false; if(S.mv){ const M=S.mv, i=Math.min(M.path.length-2,Math.floor(M.t)), u=Math.min(1,M.t-i), a=M.path[i], b=M.path[i+1]; hx=a[0]+(b[0]-a[0])*u; hy=a[1]+(b[1]-a[1])*u; walking=true; if(b[0]!==a[0]) S.mdir=b[0]>a[0] ? 1 : -1; }
  /* (v1159, Eric: Robo "flies over the map") Robo hovers over the next stop still to beat, flapping, facing Fungo; gone once the castle falls */
  if(!S.won && !fwFree()){ const nx=["1","2","3","4","5","F","6","K"].find(k=>{ for(let r=0;r<NR;r++){ const c=FW_MAP[r].indexOf(k); if(c>=0) return !S.done[c+","+r]; } return false; });
    if(nx){ let tc=0, tr=0; for(let r=0;r<NR;r++){ const c=FW_MAP[r].indexOf(nx); if(c>=0){ tc=c; tr=r; } }
      const tx=bx+tc*16+8+Math.sin(t*1.3)*10, ty=oy+tr*16-4+Math.sin(t*2.6)*3; if(S.rbx==null){ S.rbx=tx; S.rby=ty; } S.rbx+=(tx-S.rbx)*0.06; S.rby+=(ty-S.rby)*0.06;
      fwDrawRobo(g,S.rbx,S.rby,Math.floor(t*9)%4,(bx+hx*16+8)>S.rbx,1,false,t); } }
  /* (v1021) on the map he is Eric's small front-on Fungo, with its wiggle frame: slow standing, quick and with a step when he walks */
  const it=S.intro;
  if(it==null || it>=2.5) fwT(g, "mHero"+(Math.floor(t*(walking ? 7 : 2.5))%2), bx+hx*16+8-10, oy+hy*16+14-26-(walking ? Math.floor(t*7)%2 : 0));
  if(it!=null && it<2.3){ const pw=116, ph=42, px=bx+NC*8-pw/2, py=oy+NR*8-ph/2; g.fillStyle="#000"; g.fillRect(px-2,py-2,pw+4,ph+4); g.fillStyle="#fcfcfc"; g.fillRect(px-1,py-1,pw+2,ph+2); g.fillStyle=CY; g.fillRect(px,py,pw,ph); g.fillStyle="#000"; g.fillRect(px+2,py+2,pw-4,1); g.fillRect(px+2,py+ph-3,pw-4,1); g.fillRect(px+2,py+2,1,ph-4); g.fillRect(px+pw-3,py+2,1,ph-4);
    fwTxt(g,"WORLD 1",px+37,py+9,"#000"); fwTxt(g,"FUNGO",px+22,py+25,"#000"); fwT(g,"heart",px+58,py+24); fwTxt(g,"X "+S.lives,px+72,py+25,"#000"); }
  if(it!=null && it>=2.3 && it<2.85){ const q=(it-2.3)/0.55, cxh=bx+hx*16+8, cyh=oy+hy*16; for(let i=0;i<8;i++){ const an=i*Math.PI/4, rr=4+q*26; if(q<0.8 || i%2===0) fwT(g,"mStar",cxh+Math.cos(an)*rr-2,cyh+Math.sin(an)*rr-2); } }
  if(S.rbSay && S.rbSay.q.length){ const q=S.rbSay.q[0], pw=240, ph=36, px=mx+8, py=oy+NR*16-ph-4, robo=q[0]==="r";
    g.fillStyle="#000"; g.fillRect(px-2,py-2,pw+4,ph+4); g.fillStyle="#fcfcfc"; g.fillRect(px-1,py-1,pw+2,ph+2); g.fillStyle="#1828a0"; g.fillRect(px,py,pw,ph); g.fillStyle="#0c1460"; g.fillRect(px,py+ph-10,pw,10);
    g.fillStyle="#000"; g.fillRect(px+4,py+4,28,28); g.fillStyle="#3858d8"; g.fillRect(px+5,py+5,26,26);
    if(robo) fwDrawRobo(g,px+18,py+30,Math.floor(t*6)%4,false,1,false,t); else { const a=FW_AT.mHero0; g.drawImage(FW.t,a[0],a[1],a[2],Math.min(a[3],24),px+18-Math.floor(a[2]/2),py+6,a[2],Math.min(a[3],24)); }
    const n=Math.min(q[1].length, Math.floor(S.rbSay.t*30)); fwTxt(g,robo ? "ROBO" : "FUNGO",px+38,py+6,"#a8c8fc"); fwTxt(g,q[1].slice(0,n),px+38,py+18,"#fcfcfc"); }
  if(S.msgT>0){ const yy=oy+hy*16-28-Math.round((1.6-Math.min(1.6,S.msgT))*8); if(S.msgTx){ const tx=bx+hx*16+8-S.msgTx.length*3; for(const o of [[-1,0],[1,0],[0,-1],[0,1]]) fwTxt(g,S.msgTx,tx+o[0],yy+o[1],"#000"); fwTxt(g,S.msgTx,tx,yy,"#fcfcfc"); } else fwT(g,"heart",bx+hx*16+4,yy); } }
function fwDrawLevel(g,S,VW,t){ const L=S.L, P=S.P, TH=L.th, cam=S.cam||0, T=16, c0=Math.max(0,Math.floor(cam/T)), c1=Math.min(L.W-1,Math.floor((cam+VW)/T)), fr3=Math.floor(t*3)%2;
  g.fillStyle=TH.sky; g.fillRect(0,0,VW,192);
  /* the end of the level: the stage goes dark */
  { const ex=(L.goal-4)*16-cam; if(ex<VW){ g.fillStyle="#000"; g.fillRect(Math.max(0,ex),0,VW,192); } }
  for(const c of L.D.cloud){ const x=c[1]*16-cam; if(x>-60 && x<VW && c[1]<L.goal-6) fwT(g,"cloud"+c[0],x,c[2]*16); }
  for(const b of L.D.bush){ const n=b[0]==="B" ? "bushBig" : b[0]==="M" ? "bushMed" : b[0]==="D" ? "dune" : b[0]==="N" ? "snowhill" : "bushS", a=FW_AT[n], x=b[1]*16-cam; if(x>-100 && x<VW && b[1]<L.goal-5) fwT(g,n,x,L.top(b[1])*16-a[3]); }
  for(const s of (L.D.stal||[])){ const x=s[0]*16-cam; if(x>-16 && x<VW) fwT(g,"stal",x+4,s[1]*16); }
  for(const b of L.big){ if(!b.mv && b.c!=="cloud" && b.x-cam<VW && b.x+b.w+8-cam>0) fwBig(g,b,cam); }
  for(const l of L.logs){ const x=l.c*16-cam; if(x>-32 && x<VW){ for(let r=l.t-l.h+1;r<l.t;r++) fwT(g,"logBody",x,r*16); fwT(g,"logTop",x,(l.t-l.h)*16); } }
  const gt="gtop"+TH.g, gf="gfill"+TH.g;
  for(let r=0;r<L.H;r++) for(let c=c0;c<=c1;c++){ const ch=L.G[r][c]; if(ch==="." || ch==="L") continue; const x=c*T-cam, bo=L.bump[c+","+r], y=r*T-(bo ? Math.round(Math.sin(bo/0.18*Math.PI)*4) : 0);
    if(ch==="#"){ const cei=r<L.top(c); fwT(g, (cei || (r>0 && L.G[r-1][c]==="#")) ? gf : gt, x, y); if(c>0 && L.G[r][c-1]!=="#"){ g.fillStyle="#000"; g.fillRect(x,y,1,16); } if(c<L.W-1 && L.G[r][c+1]!=="#"){ g.fillStyle="#000"; g.fillRect(x+15,y,1,16); } if(cei && r<11 && L.G[r+1][c]!=="#"){ g.fillStyle="#000"; g.fillRect(x,y+15,16,1); } }
    else if(ch==="X") fwT(g, TH.g==="_sand" ? "cactus"+(Math.floor(t*2.5+c*0.7)%2) : "spikes", x, y);
    else if(ch==="P" || ch==="I") continue;
    else fwT(g, (ch==="?" || ch==="R" || ch==="Q") ? "qb"+[0,0,0,1,2,1][Math.floor(t*8)%6] : ch==="B" ? "brick" : ch==="U" ? "used" : ch==="N" ? "nb" : "wood", x, y); }
  /* (v1130) bricks turned to orbs by the switch */
  if(L.swT>0) for(const o of L.swB){ if(!o.got){ const x=o.c*T-cam; if(x>-16 && x<VW) fwT(g,"orb"+(Math.floor(t*8)%4),x+2,o.r*T+1); } }
  /* (v1131, Eric: "We need to reskin stuff so it's fungo and not Mario. So what can pipes be simply swapped to?") the way down is one of
     his standing hollow logs: the same log as the ones already in his levels */
  for(const p of L.pipes){ const x=p.c*T-cam; if(x<-32 || x>VW) continue; for(let r=p.top+1;r<p.bot;r++) fwT(g,"logBody",x,r*T); fwT(g,"logTop",x,p.top*T); }
  if(TH.lava) for(let c=c0;c<=c1;c++) if(L.G[11][c]!=="#") fwT(g,"lava"+fr3,c*T-cam,11*T);
  for(const b of L.big){ if((b.mv || b.c==="cloud") && b.x-cam<VW && b.x+b.w+8-cam>0) fwBig(g,b,cam); }
  for(const o of L.orbs){ if(o.got) continue; const x=o.x-cam; if(x>-10 && x<VW+10) fwT(g,"orb"+(Math.floor(t*8)%4),x-6,o.y-7); }
  for(const o of L.ltr){ if(o.got) continue; const x=o.x-cam, yb=Math.round(Math.sin(t*3+o.x)*1.5); if(x>-10 && x<VW+10){ fwT(g,"ltr",x-7,o.y-7+yb); fwTxt(g,o.ch,x-2,o.y-3+yb,"#000"); } }
  for(const it of L.items){ const x=it.x-cam; if(x>-14 && x<VW+14){ const n=it.k==="up" ? "cAcorn" : it.k==="rb" ? "cShoe" : "heartBig", yy=(it.cy==null ? it.y : it.cy);
      if(it.t<0.45){ const bt=Math.round(it.y); g.save(); g.beginPath(); g.rect(x-2,bt-20,18,20); g.clip(); fwT(g,n,x,yy); g.restore(); } else fwT(g,n,x,yy); } }
  for(const q of L.hooks){ const x=q.x-cam; if(x<-40 || x>VW+40) continue;   /* hung like the swing rings: from a cloud (or a stalactite in the dark), a knob of branch, its ring */
    if(TH.dark) fwT(g,"stal",x-4,q.y-30); else fwT(g,"cloud2",x-21,q.y-42); g.fillStyle="#000"; g.fillRect(x-1,q.y-22,3,9); g.fillStyle="#fcfcfc"; g.fillRect(x,q.y-22,1,9); fwT(g,"knob",x-8,q.y-14); fwT(g,"ring",x-7,q.y-6); }
  for(const q of L.pegs){ const x=q.x-cam; if(x<-60 || x>VW+60) continue; if(TH.dark){ fwT(g,"stal",x-4,q.y-22); } else fwT(g,"cloud2",x-21,q.y-34); g.fillStyle="#000"; g.fillRect(x-1,q.y-14,3,9); g.fillStyle="#fcfcfc"; g.fillRect(x,q.y-14,1,9); fwT(g,"ring",x-7,q.y-7); }
  for(const e of L.en){ const x=e.x-cam; if(x<-40 || x>VW+40 || e.dead>0.7) continue; const f=Math.floor(e.t*6)%2, k=e.k, cx=x+e.w/2, by=e.y+e.h;
    if(e.dead && e.sq){ const n=k==="s" || k==="sh" ? "snail0" : k==="f" ? "frog0" : k==="q" ? "squirrel1" : k==="b" ? "bee0" : "bat1", a=FW_AT[n]; g.drawImage(FW.t,a[0],a[1],a[2],a[3],Math.round(cx-a[2]/2),Math.round(by-6),a[2],6); continue; }
    if(k==="sh"){ if(e.st){ const q=Math.floor(e.t*16)%4*(e.vx<0 ? -1 : 1); g.save(); g.translate(Math.round(cx),Math.round(by-5)); g.rotate(q*Math.PI/2); const a=FW_AT.shell; g.drawImage(FW.t,a[0],a[1],a[2],a[3],-5,-5,10,10); g.restore(); } else fwT(g,"shell",cx-5,by-10); }
    else if(k==="s") fwTF(g,"snail"+(e.vx ? f : 0),cx-8,by-16,e.fl); else if(k==="g") fwTF(g,"hedge"+f,cx-8,by-16,e.fl);
    else if(k==="f") fwTF(g,e.gr ? "frog0" : "frog1",cx-8,by-16,e.fl);
    else if(k==="q") fwTF(g,e.thr>0 ? "squirrel1" : "squirrel0",e.fl ? x-6 : x,by-22,e.fl);
    else if(k==="b") fwTF(g,"bee"+(Math.floor(e.t*14)%2),cx-8,e.y-5,e.fl);
    else if(k==="t") fwTF(g,e.st ? "bat"+(1+Math.floor(e.t*10)%2) : "bat0",cx-8,e.y-(e.st ? 3 : 0),e.fl);
    else if(k==="e"){ if(e.y<196) fwTF(g,"ember",cx-8,e.y-2,Math.floor(t*10)%2===1); } }
  fwDrawBoss(g,S,cam,t);
  for(const a of L.shots){ if(a.bolt){ const x=Math.round(a.x-cam), y=Math.round(a.y), k=Math.floor(a.t*12)%2; g.fillStyle="#183018"; g.fillRect(x-1,y-1,10,10); g.fillStyle=k ? "#48f060" : "#30c048"; g.fillRect(x,y,8,8); g.fillStyle="#d8ffe0"; g.fillRect(x+2,y+2,3,3); } else fwTF(g,"acorn",a.x-cam,a.y,Math.floor(a.t*8)%2===1); }
  if(L.burst){ for(const o of L.burst){ fwT(g,"orb"+(Math.floor(o.t*10+o.vx)%4+4)%4,o.x-cam,o.y); } }
  for(const a of L.back){ fwTF(g,"acorn",a.x-cam,a.y,Math.floor(a.t*12)%2===1); }
  for(const q of L.puffs){ if(q.t<0.6 || Math.floor(q.t*16)%2) fwT(g,"spore4",q.x-cam-2,q.y-2); }
  for(const p of L.pops){ fwT(g,"orb"+(Math.floor(p.t*20)%4),p.x-cam,p.y-Math.sin(p.t/0.5*Math.PI)*22); }
  for(const q of L.tp){ const x=Math.round(q.x-cam), y=Math.round(q.y-q.t*18); if(Math.floor(q.t*12)%2===0 || q.t<0.5){ for(const o of [[-1,0],[1,0],[0,-1],[0,1]]) fwTxt(g,q.s,x+o[0],y+o[1],"#000"); fwTxt(g,q.s,x,y,"#fcfcfc"); } }
  /* the letters he has, top left */
  if(L.ltr.length){ for(let k=0;k<5;k++){ const got=L.ltr[k] && L.ltr[k].got, x=6+k*8, y=6; for(const o of [[-1,0],[1,0],[0,-1],[0,1]]) fwTxt(g,"FUNGO"[k],x+o[0],y+o[1],"#000"); fwTxt(g,"FUNGO"[k],x,y,got ? "#f8c428" : "#586070"); } }
  for(const b of L.bits){ g.fillStyle="#000"; g.fillRect(Math.round(b.x-cam)-1,Math.round(b.y)-1,7,7); g.fillStyle="#f09840"; g.fillRect(Math.round(b.x-cam),Math.round(b.y),5,5); }
  /* the card frame, its card flipping */
  { const x=L.goal*16+4-cam, y=7*16; if(x>-30 && x<VW){ fwT(g,"cardFrame",x,y); const cd=(S.mode==="clear" && S.card) ? S.card : FW_CARDS[Math.floor(L.cardT/0.12)%FW_CARDS.length]; if(!(S.mode==="clear" && S.t>0.5)) fwCard(g,cd,x+13,y+14); } }
  /* him, and his rope: it leaves from his fist (frame 4 standing, frame 5 in the air) */
  if(P){ const hx=P.x+P.w/2-cam, feet=P.y+P.h+1, d=P.dir<0 ? -1 : 1, C=["#f83828","#f89818","#f8e048","#48c848","#48b8f8","#a060f8"]; let f=0;
    if(S.mode==="dead") f=3; else if(P.sw || P.zip) f=5; else if(P.throwT>0) f=P.ground ? 4 : 5; else if(!P.ground) f=3; else if(P.wd>0) f=1+Math.floor(P.wd/8)%2;   /* (v1043) his two walk frames only, swapped every 8 px (the idle in between made the body jump) */
    if(P.zip){ const Q=P.zip, ax=(Q.b ? Q.b.x+Q.b.w/2 : Q.q.x)-cam, ay=Q.b ? Q.b.y+3 : Q.q.y, bx=hx+d*(P.big ? 14 : 10), by=feet-(P.big ? 25 : 17), n=Math.max(2,Math.floor(Math.hypot(ax-bx,ay-by)/3));
      for(let i=0;i<=n;i++){ const u=i/n, x=Math.round(bx+(ax-bx)*u), y=Math.round(by+(ay-by)*u); g.fillStyle="#000"; g.fillRect(x-1,y-1,3,3); } for(let i=0;i<=n;i++){ const u=i/n, x=Math.round(bx+(ax-bx)*u), y=Math.round(by+(ay-by)*u); g.fillStyle=C[(i+Math.floor(t*10))%6]; g.fillRect(x,y,1,1); } }
    if(P.sw){ const Q=P.sw, ax=Q.g.x-cam, ay=Q.g.y, bx=hx+d*(P.big ? 14 : 10), by=feet-(P.big ? 25 : 17), n=Math.max(2,Math.floor(Math.hypot(ax-bx,ay-by)/3));
      for(let i=0;i<=n;i++){ const u=i/n, x=Math.round(bx+(ax-bx)*u), y=Math.round(by+(ay-by)*u); g.fillStyle="#000"; g.fillRect(x-1,y-1,3,3); } for(let i=0;i<=n;i++){ const u=i/n, x=Math.round(bx+(ax-bx)*u), y=Math.round(by+(ay-by)*u); g.fillStyle=C[(i+Math.floor(t*10))%6]; g.fillRect(x,y,1,1); } }
    else if(P.throwT>0){ const kz=P.big ? 1 : 0.66, x0=hx+d*Math.round((P.ground ? 14 : 15)*kz), y0=feet-Math.round((P.ground ? 15 : 25)*kz), len=Math.round(62*Math.sin(Math.min(1,(0.28-P.throwT)/0.28)*Math.PI)); g.fillStyle="#000"; g.fillRect(Math.min(x0,x0+d*len)-1,y0-1,len+2,3); for(let i=0;i<len;i++){ g.fillStyle=C[Math.floor(i/3+t*10)%6]; g.fillRect(x0+d*i,y0,1,1); } }
    const blink=P.inv>0 && Math.floor(t*20)%2;
    if(S.pipe){ g.save(); g.beginPath(); g.rect(0,-40,VW,S.pipe.p.top*16+40); g.clip(); }
    FW.sheet=S.pw==="rb" ? fwRbSheet(Math.floor(t*((P.pT||0)>=0.9 ? 24 : 10))%6) : null;
    const sm_=!P.big !== (P.grow>0 && Math.floor(P.grow*12)%2===1), o6=sm_ ? 6 : 0;   /* small: his shrunk frames; while changing size he flickers between the two */
    if(!blink){ if(P.crouch && S.mode==="play" && !(P.throwT>0)) fwHero(g,o6,hx,feet,P.dir<0,28); else fwHero(g,f+o6,hx,feet,P.dir<0); }
    FW.sheet=null; if(S.pipe) g.restore(); } }
/* ----- the tunes. (v1022, Eric, sending fungo.mp3 again: "all the level music is good but has to be based on the fungo song")
   Every tune here IS the Fungo song (FUNGO_SONG, his recording as notes: 64 eighths, two lines on D, two on G): its tune (lead), its
   high tune (lead2), its riff (mid), its bass. What changes from place to place is how it is played, in the Mario 3 manner the v1018
   tunes had: speed, shuffle, the bass figure, the drums, major or minor, which voice carries what. Played on what that console had:
   two pulse voices (a, b), a triangle, noise.
   th: a / b = which of his lines each pulse plays, per time round; hold = how long a tune note may ring (eighths); minor = his F sharps
   come down to F; tr = moved up or down; bass "song" = his own bass, else a figure over D D G G (8 steps: R root, 5 fifth, 8 octave);
   drum = 16 steps of k s h t. The two short ones (clear, lose) are written out from the start of his tunes. ----- */
const FWM={ cur:null, g:null, last:0, comp:{} }, FWM_VOL=1.0;
/* (v1025, Eric: "The music is not upbeat ... Kondo blends upbeat ragtime/stride rhythms, Latin and bossa nova flavors, reggae-ish bass
   lines, and tense, heavy-hitting action tracks. Fuller songs, not just short loops ... tracks feel like complete mini-songs with distinct
   sections and payoffs.") Each level tune is now a whole song with parts, still made only of his song:
     I  intro (2 bars): his high tune's first phrase over a turnaround, drums building
     A  his tune, filled out: the long gaps in it get a bounce (the note again) and a two-note run up into the next note
     A2 his high tune, with a second voice a third under it
     B  the bridge: new chords; the melody is his high tune's rhythm with each note moved to the nearest note of the new chord
     C  the break: his riff on the lead, bass and drums only, stabs
     T  the tag (2 bars): a run up and a hit, then round again
   Feels (bass, the second pulse's chords, drums): rag = stride (bass on 1 and 3 with a walk into the next chord, chords on 2 and 4,
   shuffle); bossa = dotted bass, chords off the beat, a clave click; reggae = a syncopated bass, short chords on the off-beats, the
   one-drop; march = a bouncing root-fifth bass, off-beat chords, rolls; action = minor, a driving eighth bass, toms. Every part ends on a fill. */
const FWM_PROG={ maj:{ I:"Em A7", A:"D D Bm A G G Em A7", B:"G A F#m Bm Em A7 D B7", T:"G A7" }, min:{ I:"Bb A7", A:"Dm Dm Bb A7 Gm Gm Bb A7", B:"Gm A7 Dm Dm Bb C A7 A7", T:"Bb A7" } };
const FWM_SONGS={
  title:{ bpm:168, sw:0.28, feel:"rag", form:["I","A","A2","B","A","T"] },
  map:{ bpm:126, sw:0, feel:"bossa", form:["A","B"], calm:1 },
  plains:{ bpm:176, sw:0.3, feel:"rag", form:["I","A","A2","B","A2","C","T"] },
  dunes:{ bpm:152, sw:0, feel:"bossa", tr:-2, form:["I","A","B","A2","C","T"] },
  ice:{ bpm:144, sw:0.18, feel:"reggae", tr:-5, form:["I","A","A2","B","A","T"] },
  sky:{ bpm:204, sw:0, feel:"march", tr:3, form:["I","A2","A","B","A2","T"] },
  cave:{ bpm:132, sw:0.12, feel:"bossa", minor:1, form:["I","A","B","C","A2"] },
  fort:{ bpm:150, sw:0, feel:"action", minor:1, form:["I","A","C","B","A2","T"] },
  boss:{ bpm:178, sw:0, feel:"action", minor:1, form:["C","A","C","A2"] },   /* (v1047) the boss rooms: the fort song driven harder, his riff first */
  end:{ bpm:160, sw:0.28, feel:"rag", form:["I","A","A2","B","A","T"] },   /* (v1047) the ending: the title song again */
  clear:{ bpm:300, sw:0, loop:false, bass:"R...R...", comp:"", drum:"", L:[
    ["A5 F#5 . D6 F#5 A5 A5 A5 . . D5 . F#5 A5 . F#5","D D"],
    ["D6 - - - F#6 - A6 - D7 - - - - - . .","D D"]] },
  lose:{ bpm:200, sw:0, loop:false, bass:"R...R...", comp:"", drum:"", L:[
    ["D5 D5 . F5 . D5 . A4 . F4 . D4 - - . .","Dm Dm"]] } };
function fwmM(s){ const N={C:0,D:2,E:4,F:5,G:7,A:9,B:11}; let n=N[s[0]], i=1; if(s[i]==="#"){ n++; i++; } else if(s[i]==="b"){ n--; i++; } return 12*(parseInt(s.slice(i),10)+1)+n; }
function fwmChord(s){ const N={C:0,D:2,E:4,F:5,G:7,A:9,B:11}; let n=N[s[0]], i=1; if(s[i]==="#"){ n++; i++; } else if(s[i]==="b"){ n--; i++; } const q=s.slice(i); return { r:(n+12)%12, t:q==="m" ? [0,3,7,12] : q==="7" ? [0,4,7,10] : q==="m7" ? [0,3,7,10] : [0,4,7,12] }; }
function fwmCompile(name){ if(FWM.comp[name]) return FWM.comp[name]; const S=FWM_SONGS[name], steps=[]; let n=0;
  const put=(i,e)=>{ (steps[i]=steps[i]||[]).push(e); };
  if(S.form){ const F=FUNGO_SONG, tr=S.tr||0, mi=!!S.minor, PR=FWM_PROG[mi ? "min" : "maj"], pm=m=>((mi && ((m-2)%12+12)%12===4) ? m-1 : m)+tr;
    const SC=mi ? [2,4,5,7,9,10,0] : [2,4,6,7,9,11,1], inSc=m=>SC.includes(((m-tr)%12+12)%12), stp=(m,k)=>{ let x=m, d=k>0 ? 1 : -1, n=Math.abs(k); while(n>0){ x+=d; if(inSc(x)) n--; } return x; };
    const chd=(nm)=>{ const C=fwmChord(nm); C.r=(C.r+tr+12)%12; C.pc=C.t.map(i=>(C.r+i)%12); if(!nm.endsWith("7")) C.pc.push((C.r+(nm.includes("m") ? 10 : 11))%12); return C; };
    const snap=(m,C)=>{ for(let d=0;d<7;d++){ if(C.pc.slice(0,3).includes(((m+d)%12+12)%12)) return m+d; if(C.pc.slice(0,3).includes(((m-d)%12+12)%12)) return m-d; } return m; };
    const top=(arr,flt)=>{ const by={}; for(const q of arr){ if(flt && !flt(q)) continue; if(!by[q[0]] || q[1]>by[q[0]][1]) by[q[0]]=q; } return Object.keys(by).map(Number).sort((x,y)=>x-y).map(k=>[k,pm(by[k][1])]); };
    const fill=(v,len)=>{ const o=[]; v=v.filter(q=>q[0]<len); v.forEach((q,i)=>{ const nx=v[i+1] ? v[i+1][0] : len, gap=nx-q[0]; o.push([q[0],q[1],Math.min(gap,2)]);
        if(gap>=6) o.push([q[0]+2,q[1],1]);
        if(gap>=4 && v[i+1]){ const up=v[i+1][1]>=q[1] ? -1 : 1; o.push([nx-2,stp(v[i+1][1],2*up),1]); o.push([nx-1,stp(v[i+1][1],up),1]); } }); return o; };
    const BAR=8, feel=S.feel;
    const lay=(s0,len,prog,lead,opt)=>{ opt=opt||{}; const P=prog.split(" ").map(chd), nb=len/BAR;
      for(const q of lead) put(s0+q[0],["a",q[1],q[2]]);
      if(opt.harm) for(const q of lead){ const C=P[Math.min(nb-1,Math.floor(q[0]/BAR))]; for(const d of [3,4,5,2]){ if(C.pc.includes(((q[1]-d)%12+12)%12)){ put(s0+q[0],["b",q[1]-d,q[2]]); break; } } }
      for(let b=0;b<nb;b++){ const C=P[b], N=P[b+1]||P[0], r=48+C.r>55 ? 36+C.r : 48+C.r, f5=r+7, o8=r+12, at=s0+b*BAR, last=b===nb-1;
        const bass=(i,m,l)=>put(at+i,["t",m,l||1]), cmp=(i,l)=>{ if(opt.harm) return; const t3=60+((C.pc[1]-C.r+12)%12)+C.r, t5=60+((C.pc[2]-C.r+12)%12)+C.r, t7=60+((C.pc[3]-C.r+12)%12)+C.r; let x=t3>72 ? t3-12 : t3, y=(opt.calm ? t7 : t5); y=y>74 ? y-12 : y; put(at+i,["b",x,l||1]); put(at+i,["b",y,l||1]); };
        const nr=48+N.r>55 ? 36+N.r : 48+N.r;
        if(feel==="rag"){ bass(0,r); bass(2,f5-12<r ? f5 : f5-12); bass(4,o8-12>=r ? r+12-12 : r); bass(6,f5); bass(7,nr+(nr>r ? -1 : 1)); cmp(2); cmp(6); }
        else if(feel==="bossa"){ bass(0,r,2); bass(3,f5); bass(4,f5,2); bass(7,nr); cmp(1); cmp(3); cmp(6); }
        else if(feel==="reggae"){ bass(0,r,2); bass(3,r); bass(5,f5); bass(6,o8-12+12>60 ? r : o8); cmp(2); cmp(6); }
        else if(feel==="march"){ bass(0,r); bass(2,f5); bass(4,r); bass(6,f5); cmp(1); cmp(3); cmp(5); cmp(7); }
        else { for(let i=0;i<8;i++) bass(i,(i===3 || i===7) ? o8 : r); if(!opt.harm){ put(at+1,["b",r+24,1]); put(at+5,["b",r+24+(C.pc[1]-C.r+12)%12,1]); } }
        const D={ rag:["k...k...","..s...s.","h.hhh.hh"], bossa:["k..k.k..","c..c..c.","hhhhhhhh"], reggae:["....k...","....s...","h.h.h.h."], march:["k.k.k.k.","..s...ss","hhhhhhhh"], action:["k.kk.kk.","..s...s.","t......t"] }[feel];
        for(const line of D) for(let i=0;i<8;i++){ const ch=line[i]; if(ch!==".") put(at+i,["n",ch,1]); }
        if(last){ for(const i of [4,5,6,7]) put(at+i,["n",feel==="action" ? "t" : "s",1]); }
        if(b===0 && opt.crash) put(at,["n","x",1]); } };
    let n0=0;
    for(const part of S.form){
      if(part==="I"){ const v=top(F.lead2).filter(q=>q[0]<14).map(q=>[q[0],q[1],1]); lay(n0,16,PR.I,v,{}); n0+=16; }
      else if(part==="A"){ lay(n0,64,PR.A,fill(top(F.lead),64),{crash:1, calm:S.calm}); n0+=64; }
      else if(part==="A2"){ lay(n0,64,PR.A,fill(top(F.lead2),64),{crash:1, harm:!S.calm}); n0+=64; }
      else if(part==="B"){ const P=PR.B.split(" ").map(chd); const v=fill(top(F.lead2).map(q=>[q[0],snap(q[1],P[Math.floor(q[0]/8)])]),64); lay(n0,64,PR.B,v,{crash:1}); n0+=64; }
      else if(part==="C"){ const v=top(F.mid,q=>!q[4]).map(q=>[q[0],q[1]+12,1]); lay(n0,64,PR.A,v,{crash:1}); n0+=64; }
      else if(part==="T"){ const r=62+tr+(mi ? 0 : 0); const v=[[0,r,1],[1,stp(r,2),1],[2,stp(r,4),1],[3,r+12,1],[4,stp(r+12,2),1],[5,stp(r+12,4),1],[8,stp(r+12,1),2],[10,r+12,2],[12,stp(r+12,-3),1],[13,stp(r+12,-1),1],[14,stp(r+12,1),2]]; lay(n0,16,PR.T,v,{}); n0+=16; } }
    return (FWM.comp[name]={ steps, N:n0, sd:60/S.bpm/2, sw:S.sw||0, loop:S.loop!==false }); }
  if(S.th){ const F=FUNGO_SONG, T=S.th, R=T.rounds||1, pm=m=>((T.minor && ((m-2)%12+12)%12===4) ? m-1 : m)+(T.tr||0);
    const voice=(names)=>{ const by={}; for(const nm of names) for(const q of F[nm]){ if(!by[q[0]] || q[1]>by[q[0]][1]) by[q[0]]=q; } return Object.keys(by).map(Number).sort((x,y)=>x-y).map(k=>by[k]); };
    for(let r=0;r<R;r++){ const s0=r*64, pick=(arr)=>arr ? arr[Math.min(r,arr.length-1)] : null, A=pick(T.a), B=pick(T.b);
      if(A){ const v=voice(A); v.forEach((q,i)=>{ const nx=v[i+1] ? v[i+1][0] : 64; put(s0+q[0],["a",pm(q[1])+(T.aOct||0),Math.max(1,Math.min(nx-q[0],T.hold||2))]); }); }
      if(B){ const v=voice(B); v.forEach((q,i)=>{ const nx=v[i+1] ? v[i+1][0] : 64; put(s0+q[0],["b",pm(q[1])+(T.bOct||0),Math.max(1,Math.min(nx-q[0],B[0]==="mid" ? 1 : 2))]); }); }
      if(S.bass==="song"){ for(const q of F.bass) put(s0+q[0],["t",pm(q[1])+12,q[2]]); }
      for(let i=0;i<64;i++){ const root=(i<32 ? 2 : 7)+(T.tr||0), j=i%8, bt=(S.bass && S.bass!=="song") ? S.bass[j] : ".";
        if(bt && bt!=="."){ let m=48+((root%12)+12)%12+(bt==="5" ? 7 : bt==="8" ? 12 : 0); if(m>64) m-=12; put(s0+i,["t",m,1]); }
        const dr=S.drum ? S.drum[i%S.drum.length] : "."; if(dr && dr!==".") put(s0+i,["n",dr,1]); } }
    return (FWM.comp[name]={ steps, N:R*64, sd:60/S.bpm/2, sw:S.sw||0, loop:S.loop!==false }); }
  const line=(str,ch,sh)=>{ const tk=str.trim().split(/\s+/); for(let i=0;i<tk.length;i++){ const x=tk[i]; if(x==="." || x==="-") continue; let len=1; while(tk[i+len]==="-") len++; put(n+i,[ch,fwmM(x)+(sh||0),len]); } };
  for(const Ln of S.L){ line(Ln[0],"a"); if(Ln[2]) line(Ln[2],"b"); if(S.bass==="mel") line(Ln[0],"t",0);
    const cs=Ln[1].split(" "), per=16/cs.length;
    for(let i=0;i<16;i++){ const C=fwmChord(cs[Math.floor(i/per)]), j=i%8;
      const bt=S.bass && S.bass!=="mel" ? S.bass[j] : "."; if(bt && bt!=="."){ let m=48+C.r+(bt==="5" ? 7 : bt==="8" ? 12 : bt==="3" ? C.t[1] : 0); if(m>62) m-=12; put(n+i,["t",m,1]); }
      const ct=(!Ln[2] && S.comp) ? S.comp[j] : "."; if(ct && ct!=="."){ let m=60+C.r+(ct==="3" ? C.t[1] : ct==="5" ? C.t[2] : ct==="7" ? C.t[3] : 0); if(m>72) m-=12; put(n+i,["b",m,1]); }
      const dr=S.drum ? S.drum[i%S.drum.length] : "."; if(dr && dr!==".") put(n+i,["n",dr,1]); }
    n+=16; }
  return (FWM.comp[name]={ steps, N:n, sd:60/S.bpm/2, sw:S.sw||0, loop:S.loop!==false }); }
function fwmGraph(c,dest,vol){ const G={ c }, o=c.createGain(), lp=c.createBiquadFilter(), hp=c.createBiquadFilter(); o.gain.value=vol; lp.type="lowpass"; lp.frequency.value=9500; hp.type="highpass"; hp.frequency.value=70; o.connect(lp); lp.connect(hp); hp.connect(dest); G.out=o;
  const pw=(d)=>{ const N=40, re=new Float32Array(N), im=new Float32Array(N); for(let k=1;k<N;k++) re[k]=2/(k*Math.PI)*Math.sin(k*Math.PI*d); return c.createPeriodicWave(re,im); };
  G.pw={ a:pw(0.25), b:pw(0.125) };
  const nb=c.createBuffer(1,Math.floor(c.sampleRate*0.5),c.sampleRate), dd=nb.getChannelData(0); let s=13579; for(let i=0;i<dd.length;i++){ s=(s*1664525+1013904223)>>>0; dd[i]=s/2147483648-1; } G.nz=nb; return G; }
function fwmHz(m){ return 440*Math.pow(2,(m-69)/12); }
function fwmVoice(G,d,e,t,dur){ const c=G.c, ch=e[0];
  if(ch==="n"){ const k=e[1];
    if(k==="k" || k==="t"){ const o=c.createOscillator(), g=c.createGain(), f0=k==="k" ? 150 : 210, f1=k==="k" ? 48 : 120, len=k==="k" ? 0.09 : 0.2; o.type="triangle"; o.frequency.setValueAtTime(f0,t); o.frequency.exponentialRampToValueAtTime(f1,t+len); g.gain.setValueAtTime(0.5,t); g.gain.linearRampToValueAtTime(0,t+len); o.connect(g); g.connect(d); o.start(t); o.stop(t+len+0.02); if(k==="k") return; }
    const s=c.createBufferSource(), f=c.createBiquadFilter(), g=c.createGain(), len=k==="s" ? 0.1 : k==="t" ? 0.03 : k==="x" ? 0.5 : k==="c" ? 0.018 : 0.028; s.buffer=G.nz; s.loop=true; f.type=(k==="h" || k==="x") ? "highpass" : "bandpass"; f.frequency.value=k==="h" ? 7000 : k==="x" ? 5000 : k==="s" ? 2100 : k==="c" ? 3400 : 900; f.Q.value=k==="c" ? 5 : 0.7; g.gain.setValueAtTime(k==="s" ? 0.3 : k==="t" ? 0.12 : k==="x" ? 0.16 : k==="c" ? 0.22 : 0.13,t); g.gain.linearRampToValueAtTime(0,t+len); s.connect(f); f.connect(g); g.connect(d); s.start(t); s.stop(t+len+0.02); return; }
  const o=c.createOscillator(), g=c.createGain(), f=fwmHz(e[1]); o.frequency.value=f;
  if(ch==="t"){ o.type="triangle"; g.gain.setValueAtTime(0.34,t); g.gain.setValueAtTime(0.34,t+Math.max(0.02,dur-0.01)); g.gain.linearRampToValueAtTime(0,t+dur); }
  else { o.setPeriodicWave(G.pw[ch]); const pk=ch==="a" ? 0.2 : 0.085; g.gain.setValueAtTime(pk,t); g.gain.setTargetAtTime(pk*0.5,t+0.012,0.08); g.gain.setTargetAtTime(0,t+dur,0.012); }
  o.connect(g); g.connect(d); o.start(t); o.stop(t+dur+0.08); }
function fwmStep(G,I,t){ const C=I.C, ev=C.steps[I.step], sd=C.sd, odd=I.step%2===1, tt=t+(odd ? C.sw*sd : 0);
  if(ev) for(const e of ev){ const len=e[2]*sd; fwmVoice(G,I.sg,e,tt,Math.max(0.04,len*(e[0]==="t" ? 0.9 : e[0]==="b" ? 0.6 : 0.84))); }
  I.step++; if(I.step>=C.N){ if(C.loop) I.step=0; else I.done=true; } return sd; }
/* which tune, from where the game is */
function fwmWant(){ if(typeof R8!=="undefined" && R8.title) return (R8.title.f0 && performance.now()-R8.title.f0+(R8.title.skip||0)*1000>800) ? "title" : null;
  const S=(typeof R8!=="undefined") ? R8.fw : null; if(!S) return null; if(typeof RGM!=="undefined" && RGM.kind==="over") return null;
  if(S.mode==="map") return "map"; if(S.mode==="play") return S.L ? (S.L.boss ? "boss" : S.L.th.song) : null; if(S.mode==="end") return "end"; if(S.mode==="dead") return "lose"; if(S.mode==="clear") return "clear"; return null; }
function fwmStop(fade){ const I=FWM.cur; FWM.cur=null; if(!I) return; try{ const c=I.sg.context, t=c.currentTime; I.sg.gain.cancelScheduledValues(t); I.sg.gain.setValueAtTime(I.sg.gain.value,t); I.sg.gain.linearRampToValueAtTime(0,t+(fade||0.08)); setTimeout(()=>{ try{ I.sg.disconnect(); }catch(e){} }, 1500); }catch(e){} }
function fwmTick(){ FWM.last=performance.now(); let c=null; try{ c=(typeof sfxCtx==="function") ? sfxCtx() : null; }catch(e){} if(!c || typeof SOUND==="undefined" || !SOUND.master){ fwmStop(); return; }
  try{ if(SOUND.cur) soundWorldStop(0.3); }catch(e){}
  const W=fwmWant(); if(!W){ fwmStop(0.2); return; } if(!FWM.g || FWM.g.c!==c) FWM.g=fwmGraph(c, SOUND.master, (SOUND.music||0.26)*FWM_VOL); const G=FWM.g, now=c.currentTime; let I=FWM.cur;
  if(!I || I.name!==W || I.sg.context!==c){ fwmStop(0.06); const sg=c.createGain(); sg.gain.value=1; sg.connect(G.out); I=FWM.cur={ name:W, C:fwmCompile(W), sg, step:0, next:now+0.1, done:false }; }
  if(typeof RGM!=="undefined" && RGM.kind==="pause"){ I.held=true; return; }
  if(I.held || I.next<now-0.12){ I.held=false; I.next=now+0.05; }
  let n=0; while(!I.done && I.next<now+0.3 && n++<64) I.next+=fwmStep(G,I,I.next); }
setInterval(()=>{ if(FWM.cur && performance.now()-FWM.last>350) fwmStop(0.15); },150);
/*FW-END*/
