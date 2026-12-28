# the sound of the flight (v1238). The passenger call chime is a plain soft tone at D5 (587 Hz) that rings a long time; the crew's is that tone and the
# B a third under it (494 Hz). Eric's theme already sits on D and G, so the whole band is built out of that chime, slow, over the cabin's own hum.
R('const INSTR = {\n','''const INSTR = {
  /* (v1238) the cabin chime: a round, almost pure tone, struck softly, ringing on */
  callChime(c,d,t,m,L,v){ const f=mtof(m); sOsc(c,d,t,"sine",f,0.26*v,0.006,2.6); sOsc(c,d,t,"sine",f*1.0025,0.10*v,0.010,3.0); sOsc(c,d,t,"sine",f*2,0.045*v,0.004,1.1); sOsc(c,d,t,"sine",f*3.01,0.018*v,0.002,0.45); sOsc(c,d,t,"triangle",f,0.03*v,0.003,0.25); },
  cabinKeys(c,d,t,m,L,v){ const f=mtof(m); sOsc(c,d,t,"sine",f,0.17*v,0.02,2.2); sOsc(c,d,t,"sine",f*2,0.03*v,0.012,0.9); },
''')
R('const ARR = {\n','''const ARR = {
  plane:   { bpm:66, tr:0,  lead:{i:"callChime",g:0.95,o:0,ring:9}, mid:{i:"cabinKeys",g:0.62,o:0,ring:7}, bass:{i:"sineBass",g:0.34}, pad:1.5, padCut:760,
             kit:null, rev:0.55, revT:4.6, echo:0.20, lp:3600, ding:"callChime" },
''')
R('const ARR_NORM = { ','const ARR_NORM = { plane:1.75, ')
R('  if(V.feel==="bossa") for(let b=0;','''  /* (v1238) cabin: the tune thinned to its long notes, a few soft keys under it, one low note every two bars; the two-tone chime (D, B) opens each half */
  if(V.feel==="cabin"){ for(let i=0;i<len;i++) slots[i].length=0; const put=(s,v,m,l,vel,o)=>slots[s].push(Object.assign({v, two:false, a:true, m, l, vel}, o||{}));
    for(const [s,m,l,v] of [[0,74,4,1],[3,71,5,0.8],[10,78,3,0.62],[14,74,4,0.7],[22,81,3,0.6],[24,78,4,0.55],[32,74,4,1],[35,71,5,0.8],[41,79,3,0.62],[46,74,4,0.7],[54,81,3,0.58],[59,76,4,0.6]]) put(s,"lead",m,l,v);
    for(const [s,m] of [[6,69],[12,66],[18,62],[20,69],[28,66],[30,64],[38,67],[44,71],[50,62],[52,67],[56,66],[62,69]]) put(s,"mid",m,3,0.6);
    for(const [s,m] of [[8,86],[26,83],[43,86],[57,81]]) put(s,"lead",m,3,0.34,{two:true});
    for(let b=0;b<8;b+=2) put(b*8,"bass",root(b),12,0.85); }
  if(V.feel==="bossa") for(let b=0;''')
R('  const pad = FUNGO_SONG.pad.map(','  const pad = (V.feel==="cabin" ? [[0,[50,57,61,66,69],16],[16,[47,54,57,62,66],16],[32,[43,50,57,59,66],16],[48,[45,52,57,59,64],16]] : FUNGO_SONG.pad).map(')
R('const AMB_EV = {\n','''const AMB_EV = {
  /* (v1238) the flight: things that happen in a cabin */
  callBell(ctx, d, t){ if(PLN.wing) return; INSTR.callChime(ctx, d, t, 74, 1, 0.5); if(R_()<0.45) INSTR.callChime(ctx, d, t+0.62, 71, 1, 0.5); },
  creak(ctx, d, t){ if(PLN.wing) return; const n=1+Math.floor(R_()*3); let tt=t; for(let i=0;i<n;i++){ sNoise(ctx, d, tt, "bandpass", 420+R_()*700, 9, 0.10+0.10*R_(), 0.004, 0.05+R_()*0.05); tt+=0.05+R_()*0.10; } },
  rattle(ctx, d, t){ if(PLN.wing) return; const k=0.35+(PLN.amp||0)*1.6, n=5+Math.floor(R_()*7); for(let i=0;i<n;i++) sNoise(ctx, d, t+i*(0.045+R_()*0.012), "bandpass", 1500+R_()*900, 5, 0.05*k*(1-i/n), 0.001, 0.022); },
  buckle(ctx, d, t){ if(PLN.wing) return; sNoise(ctx, d, t, "bandpass", 3300, 7, 0.10, 0.001, 0.02); sOsc(ctx, d, t, "sine", 2150, 0.020, 0.001, 0.05); sNoise(ctx, d, t+0.07+R_()*0.04, "bandpass", 2300, 6, 0.09, 0.001, 0.03); },
  page(ctx, d, t){ if(PLN.wing) return; sNoise(ctx, d, t, "highpass", 2600, 0.7, 0.022, 0.09, 0.16, {to:5200,tt:0.2}); },
  murmur(ctx, d, t){ if(PLN.wing) return; const o=ctx.createOscillator(), f=ctx.createBiquadFilter(), g=ctx.createGain(), b=(R_()<0.5 ? 105 : 180)*(0.92+R_()*0.16); o.type="sawtooth"; f.type="bandpass"; f.Q.value=2.2; o.connect(f); f.connect(g); g.connect(d); g.gain.value=0; let tt=t; const n=4+Math.floor(R_()*6);
    for(let i=0;i<n;i++){ const L=0.09+R_()*0.12; o.frequency.setValueAtTime(b*(0.92+R_()*0.22), tt); f.frequency.setValueAtTime(320+R_()*480, tt); g.gain.setValueAtTime(0, tt); g.gain.linearRampToValueAtTime(0.026, tt+0.03); g.gain.linearRampToValueAtTime(0, tt+L); tt+=L+0.02+(R_()<0.2 ? 0.18 : 0); } o.start(t); o.stop(tt+0.05); },
''')
R('const AMBIENCE = {\n','''const AMBIENCE = {
  plane:   { beds:[], flight:true, ev:{callBell:[16,34], creak:[3,9], rattle:[5,13], buckle:[14,34], page:[8,22], murmur:[6,16]} },
''')
R('  const stops=[]; for(const b of A.beds) stops.push(...ambBed(ctx, out, b, when));\n','''  const stops=[]; for(const b of A.beds) stops.push(...ambBed(ctx, out, b, when));
  /* (v1238) INSIDE A FLYING PLANE: the low roar through the walls, the wide hush of the air vents, the two engines' notes beating slowly against each other
     and their thin whine; bumpy air swells the roar; out on the wing it opens up into wind and full engine */
  let FL=null;
  if(A.flight){ const nz=(color,type,f,q,g)=>{ const s=ctx.createBufferSource(); s.buffer=sndNoise(ctx, 7, color); s.loop=true; const fl=ctx.createBiquadFilter(); fl.type=type; fl.frequency.value=f; fl.Q.value=q; const gn=ctx.createGain(); gn.gain.value=g; s.connect(fl); fl.connect(gn); gn.connect(out); s.start(when); stops.push(s); return {f:fl.frequency, g:gn.gain}; };
    const tone=(f,g,type)=>{ const o=ctx.createOscillator(), gn=ctx.createGain(); o.type=type||"sine"; o.frequency.value=f; gn.gain.value=g; o.connect(gn); gn.connect(out); o.start(when); stops.push(o); return {f:o.frequency, g:gn.gain}; };
    FL={ roar:nz("brown","lowpass",190,0.5,0.30), body:nz("pink","bandpass",430,0.42,0.24), hush:nz("pink","bandpass",1350,0.40,0.19), hiss:nz("white","highpass",4200,0.5,0.010), wind:nz("pink","bandpass",700,0.7,0.0001),
      e1:tone(97.6,0.020), e2:tone(98.35,0.020), e3:tone(195.6,0.013), e4:tone(391.8,0.0045), e5:tone(393.0,0.0040), wh:tone(1174,0.0010), wh2:tone(1181,0.0009) }; }
  const flight=(t)=>{ const w=!!(PLN.on && PLN.wing), a=PLN.on ? (PLN.amp||0) : 0, gu=PLN.on ? Math.min(1, Math.abs(PLN.push||0)) : 0, set=(p,v,k)=>{ try{ p.setTargetAtTime(v, t, k||0.5); }catch(e){} };
    const br=0.5+0.5*Math.sin(t*0.21)*Math.sin(t*0.083+1);
    /* (v1239, Eric: "Outside should be gentle wind sounds"): a soft breeze that breathes in slow, uneven swells; the engine only far off under it */
    const g1=0.5+0.5*Math.sin(t*0.37+1.3*Math.sin(t*0.11)), g2=0.5+0.5*Math.sin(t*0.23+2.0+0.9*Math.sin(t*0.17));
    set(FL.roar.g, w ? 0.045 : 0.20+0.04*br+0.18*a, a>0.05 ? 0.15 : 0.6); set(FL.roar.f, w ? 220 : 180+70*a); set(FL.body.g, w ? 0.045+0.075*g1 : 0.235+0.03*br+0.10*a, 0.9); set(FL.hush.g, w ? 0.018+0.040*g2 : 0.18+0.025*br+0.04*a, 0.9); set(FL.hiss.g, w ? 0.0015+0.0035*g1*g2 : 0.010, 0.9);
    set(FL.wind.g, w ? 0.05+0.17*g1*g1+0.05*gu : 0.0001, 0.9); set(FL.wind.f, w ? 380+330*g1+120*g2 : 700, 1.1);
    const eg=w ? 0.30 : 1; set(FL.e1.g,0.020*eg); set(FL.e2.g,0.020*eg); set(FL.e3.g,0.013*eg); set(FL.e4.g,0.0045*eg); set(FL.e5.g,0.0040*eg); set(FL.wh.g,0.0010*(w ? 0 : 1)); set(FL.wh2.g,0.0009*(w ? 0 : 1)); };
''')
R('  const tick=(until)=>{ if(dead) return; for(const k in A.ev){ const [a,b]=A.ev[k]; while(next[k]<until){','  const tick=(until)=>{ if(dead) return; if(FL) flight(ctx.currentTime); for(const k in A.ev){ const [a,b]=A.ev[k]; while(next[k]<until){')
R('const STEP_KIND = { ','const STEP_KIND = { plane:"carpet", ')
