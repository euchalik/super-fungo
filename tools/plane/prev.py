# prev.py file.blend out.jpg cx cz lens [ev] : a look at a scene from the aisle
exec(open('/home/claude/super-fungo/tools/plane/plib.py').read())
a=sys.argv; bpy.ops.wm.open_mainfile(filepath=W+a[1]); x,z,l=map(float,a[3:6]); ev=float(a[6]) if len(a)>6 else .5
tx=float(a[7]) if len(a)>7 else x
preview(W+a[2],(x,-37,z+2),(tx,2,z),(960,860),32,l,ev)
