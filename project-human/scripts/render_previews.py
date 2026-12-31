import bpy,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.cycles.device='CPU'
s.render.resolution_x=432; s.render.resolution_y=540; s.render.resolution_percentage=100
arm=bpy.data.objects["RIG_Human"]
for cam,fn,act,frame in [("CAMERA_FRONT_PORTRAIT","preview_front.png","IDLE",1),("CAMERA_THREE_QUARTER","preview_three_quarter.png","IDLE",1),("CAMERA_FULL_BODY","preview_full_body.png","IDLE",1),("CAMERA_FULL_BODY","preview_walk.png","WALK",9),("CAMERA_BACK_FULL","preview_back.png","WALK",9)]:
    arm.animation_data.action=bpy.data.actions[act]; s.camera=bpy.data.objects[cam]; s.frame_set(frame)
    s.render.filepath=os.path.join(ROOT,"output","renders",fn)
    bpy.ops.render.render(write_still=True); print("RENDERED",fn,flush=True)
