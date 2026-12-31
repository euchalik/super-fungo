# where the food sits while he has it: from his palms, by the moment (t of the clip); None = not in his hands. The game's duoHold (duo_draw.js) says the same
PALM={'.L':(.440,-.004,.505),'.R':(-.440,-.004,.505)}; REL=dict(heave=.768,shot=.785,side=.795); GET=dict(heave=.17,shot=.17,side=.17)
def hold(k,t,pl,r):
    if k not in REL or t<GET[k] or t>REL[k]: return None
    e=lambda a,b:(lambda q:q*q*(3-2*q))(min(1,max(0,(t-a)/(b-a))))
    if k=='heave': m=(pl[0]+pl[1])/2; u=e(.22,.36); f=e(.70,.768); return m+np.array([0,-r*(.62*(1-u)+.55*f),r*(.10*(1-u)+.80*u-.35*f)])
    u=e(.20,.31); f=e(.72,REL[k]); return pl[0]+np.array([0,-r*.45*f,r*(.80*u*(1-.6*f) if k=='shot' else .35*u*(1-f))])
