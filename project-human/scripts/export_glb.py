import bpy,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# remove studio-only
for o in list(bpy.data.objects):
    if o.type in ('CAMERA','LIGHT') or o.name.startswith("Ground"):
        bpy.data.objects.remove(o,do_unlink=True)
# decimate strand meshes for web
for o in bpy.data.objects:
    if o.type=='MESH' and any(k in o.name for k in ("Hair_scalp","Beard_strands","Moustache","Eyebrow_strands")):
        m=o.modifiers.new("dec",'DECIMATE'); m.ratio=0.12
        bpy.context.view_layer.objects.active=o
        try: bpy.ops.object.modifier_apply(modifier=m.name)
        except Exception as e: print("decimate fail",o.name,e)
tris=0
for o in bpy.data.objects:
    if o.type=='MESH':
        o.data.calc_loop_triangles(); tris+=len(o.data.loop_triangles)
print("TRIANGLES",tris,"objects",len(bpy.data.objects))
out=os.path.join(ROOT,"output","exports","human_game.glb"); os.makedirs(os.path.dirname(out),exist_ok=True)
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_morph=True,export_yup=True,export_apply=False)
print("GLB",out,os.path.getsize(out))
