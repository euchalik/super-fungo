# (v1284) the turtle's mask glass: clearer than Fungo's, for his eyes sit right behind it
R("uLens:{value:/_glass$/.test(m.name)?1:0}","uLens:{value:/_clear_glass$/.test(m.name)?2:/_glass$/.test(m.name)?1:0}")
R("a=clamp(0.58+0.38*fr+band*0.40+sp*1.5+sp2*0.3+streak*0.25, 0.0, 0.96); }","a=clamp(0.58+0.38*fr+band*0.40+sp*1.5+sp2*0.3+streak*0.25, 0.0, 0.96); if(uLens>1.5) a=clamp(0.09+0.42*fr+band*0.20+sp*0.8+streak*0.05, 0.0, 0.8); }")
s=s.replace('v1283 · coral reef','v1284 · turtle mask')
