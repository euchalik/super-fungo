from stage import *
def rig():
    """the store's light: soft overhead panels, a run of track spots along his path, warm lamps, cold light in the cases"""
    world((.62,.70,.86),.16); dn=(0,0,0)
    area(162,-13,-12,350,5,30000,(1,.94,.86),(math.radians(38),0,0))                # the long soft key, over our shoulder
    for i in range(41): x=-1+i*8.2; area(x,-7.5,-21,1.8,1.8,900*(1+.25*((i*7)%5-2)/2),(1,.90,.76) if not 186<x<243 else (.86,.94,1),(math.radians(27),0,0),math.radians(62))
    area(162,17,-14,350,4,46000,(1,.92,.82),(math.radians(-28),0,0))                 # behind him: rims the fruit, washes the floor
    for x in (-1,30,67,85,104,140,176,210,245,276,309): 
        for d in (40,62,84): area(x,d,-12,14,3,12000,(1,.93,.84),dn)
    area(162,99,-30,350,3,16000,(.86,.93,1),(math.radians(-50),0,0)); area(215,26,-42,56,28,2600,(.80,.91,1),(math.radians(-90),0,0))          # the cases' cold light
    area(213.5,8.0,-39.5,50,1.0,70,(.78,.90,1),(math.radians(20),0,0)); area(213.5,1.0,-34.5,50,5,110,(.88,.95,1),dn)       # down in the freezer
    area(273,5.2,-24,48,3,3600,(1,.86,.66),(math.radians(18),0,0)); area(81.5,13.6,-19,33,1.2,16000,(1,.95,.86),(math.radians(10),0,0))
