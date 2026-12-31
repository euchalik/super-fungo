"""the kitchen, straight on, for what the quartz, the silver and the glass see"""
from lit import *; import kitchen as K
fresh(); [ob(k,p,k) for k,p in K.build().items()]; evening(); sc=bpy.context.scene; c=bpy.data.cameras.new('C'); c.type='ORTHO'; c.ortho_scale=375; c.clip_end=500; o=bpy.data.objects.new('C',c); o.location=(127.5,72,46.875); o.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(o); sc.camera=o; sc.render.resolution_x=1024; sc.render.resolution_y=256; shot('/home/claude/work/fe/reflect.png',48,0.)
