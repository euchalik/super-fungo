# (v1279, Eric: "Unify all text pop ups for tutorial messages to match the tutorial level") one card for every message that tells him what to do or what has opened:
# the Practice Path's black one. The level's own name stays a title; the games inside the TV keep their look
import re as _re
R('  #pracHint{ font:400 18px/1.3 var(--uf) !important; }','  #pracHint, #tipCard{ font:400 18px/1.3 var(--uf) !important; }')
R('  #oakHint{ font:400 17px/1.3 var(--uf) !important; }\n','')
R('  #leapNote{ font:400 14px/1.25 var(--uf) !important; }\n','')
i=s.index('function oakHint(txt){'); k=s.index('function oakHow()',i); s=s[:i]+'function oakHint(txt){ tipShow(txt, 4200); }\n'+s[k:]
R('OAK.did={}; if(OAK.el) OAK.el.style.opacity="0"; };','OAK.did={}; tipHide(); };')
i=s.index('/* a small note at the very bottom edge, clear of the play */'); k=s.index('/* ----',i); s=s[:i]+'function leapNote(txt){ tipShow(txt, 3600); }\n\n'+s[k:]
R('''function portalToast(txt){
  const t=''','''function portalToast(txt){
  const L0=LEVELS[levelIdx]; if(L0 && txt!==(L0.label||L0.name) && !/^Fungo (8-Bit|64|Kart)$/.test(L0.name)) return tipShow(txt, 3000);
  const t=''')
i=s.index('  if(!PRAC.el){ const e=document.createElement("div"); e.id="pracHint";'); k=s.index('document.body.appendChild(e); PRAC.el=e; }',i); s=s[:i]+'  if(!PRAC.el){ const e=tipCard("pracHint"); PRAC.el=e; }'+s[k+len('document.body.appendChild(e); PRAC.el=e; }'):]
i=s.index('function pracShow(txt, ok){'); s=s[:i]+'''/* the card itself: the Practice Path's, and every other level's */
function tipCard(id){ const e=document.createElement("div"); e.id=id;
  e.style.cssText="position:fixed;left:50%;bottom:calc(env(safe-area-inset-bottom,0px) + 30px);transform:translate(-50%,8px);opacity:0;transition:opacity .3s, transform .3s;pointer-events:none;z-index:41;"+
    "color:#fff;text-align:center;width:max-content;max-width:min(88vw,360px);box-sizing:border-box;padding:11px 18px;border-radius:3px;background:rgba(0,0,0,.86);text-wrap:balance;";
  document.body.appendChild(e); return e; }
const TIP={ el:null, h:0 };
function tipHide(){ clearTimeout(TIP.h); const e=TIP.el; if(e){ e.style.opacity="0"; e.style.transform="translate(-50%,8px)"; } }
function tipShow(txt, ms){ if(PRAC.on && PRAC.vis) return;      /* the path's own word is up: one card at a time */
  const e=TIP.el || (TIP.el=tipCard("tipCard")); e.textContent=txt; void e.offsetWidth; e.style.opacity="1"; e.style.transform="translate(-50%,0)"; clearTimeout(TIP.h); TIP.h=setTimeout(tipHide, ms||3400); }
setInterval(()=>{ if(TIP.el && TIP.el.style.opacity==="1" && state!=="play") tipHide(); }, 200);
'''+s[i:]
s=s.replace('The Crab Club is open →"','The Crab Club is open"')
