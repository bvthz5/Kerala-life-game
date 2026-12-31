"""PROJECT HUMAN - best-effort PROCEDURAL digital human (NOT photoreal, NOT identity-verified).
Run: blender --background --python scripts/build_all.py
Reference limitation: no usable face photo was available (150x150 hand/bike image).
Traits are from the written spec only. Rigid bone-parented parts (joint spheres hide seams),
strand curves for hair/beard, Principled SSS skin approximation.
"""
import bpy, math, os, random
from mathutils import Vector
random.seed(7)
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# clean
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
for d in (bpy.data.meshes,bpy.data.curves,bpy.data.cameras,bpy.data.lights,bpy.data.armatures):
    pass
scene=bpy.context.scene; scene.unit_settings.system='METRIC'; scene.unit_settings.scale_length=1
scene.render.fps=30; scene.render.engine='CYCLES'
try:
    scene.cycles.samples=32; scene.cycles.use_denoising=True; scene.cycles.device='CPU'
except Exception: pass
scene.render.resolution_x=1080; scene.render.resolution_y=1350
scene.view_settings.view_transform='AgX' if 'AgX' in [i.identifier for i in scene.view_settings.bl_rna.properties['view_transform'].enum_items] else scene.view_settings.view_transform
scene.world=bpy.data.worlds.new("World"); scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.75,0.78,0.82,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=0.28

COLS={}
for n in ["CHARACTER","BODY","HEAD","EYES","TEETH","HAIR","CLOTHING","RIG","LIGHTING","CAMERAS"]:
    c=bpy.data.collections.new(n); scene.collection.children.link(c); COLS[n]=c
def link(o,col="BODY"):
    for c in o.users_collection: c.objects.unlink(o)
    COLS[col].objects.link(o); return o
def mat(name,color,rough=.55,sss=0.0,metal=0.0,alpha=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=color; b.inputs["Roughness"].default_value=rough
    b.inputs["Metallic"].default_value=metal
    if "Subsurface Weight" in b.inputs: b.inputs["Subsurface Weight"].default_value=sss
    elif "Subsurface" in b.inputs: b.inputs["Subsurface"].default_value=sss
    if alpha<1:
        b.inputs["Alpha"].default_value=alpha
        try: m.surface_render_method='BLENDED'
        except Exception: pass
    return m
SKIN=mat("Skin_SSS_procedural",(0.098,0.056,0.036,1),.58,.30)
# pore-ish bump via noise
nt=SKIN.node_tree; noise=nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value=180
bump=nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.12; bump.inputs["Distance"].default_value=.002
nt.links.new(noise.outputs["Fac"],bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"],nt.nodes["Principled BSDF"].inputs["Normal"])
LIP=mat("Lips",(0.065,0.028,0.026,1),.6,.1); HAIRM=mat("Hair_dark",(0.0015,0.0013,0.0012,1),.92)
WHITE=mat("Sclera",(0.72,0.70,0.66,1),.28); IRIS=mat("Iris_dark_brown",(0.018,0.007,0.003,1),.18)
BLACK=mat("Pupil",(0.002,0.002,0.002,1),.12); CORNEA=mat("Cornea",(1,1,1,1),.05,0,0,.18)
TEETHM=mat("Teeth_offwhite",(0.88,0.84,0.74,1),.3); TONGUE=mat("Tongue",(0.45,0.16,0.17,1),.35,.25)
MOUTH=mat("Mouth_cavity",(0.08,0.02,0.02,1),.6)
SHIRT=mat("Shirt_navy_patterned",(0.012,0.025,0.08,1),.78)
# small hash pattern: checker mixed into base color
nt=SHIRT.node_tree; tex=nt.nodes.new("ShaderNodeTexCoord"); chk=nt.nodes.new("ShaderNodeTexChecker")
chk.inputs["Scale"].default_value=95; chk.inputs["Color1"].default_value=(0.0015,0.004,0.018,1); chk.inputs["Color2"].default_value=(0.004,0.008,0.026,1)
nt.links.new(tex.outputs["Generated"],chk.inputs["Vector"]); nt.links.new(chk.outputs["Color"],nt.nodes["Principled BSDF"].inputs["Base Color"])
PANTS=mat("Mundu_cream",(0.72,0.66,0.52,1),.85)
KASAVU=mat("Kasavu_gold",(0.55,0.34,0.05,1),.45,0,.35); SHOE=mat("Sandals_brown",(0.16,0.08,0.035,1),.65)

def smooth(o):
    if o.type=='MESH':
        for p in o.data.polygons: p.use_smooth=True
    return o
def sphere(name,loc,scale,material,col="BODY",seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=max(12,seg//2),location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(scale=True)
    if material: o.data.materials.append(material)
    return link(smooth(o),col)
def box(name,loc,scale,material,col="BODY",rot=(0,0,0),bevel=.01):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; o.rotation_euler=rot
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        m=o.modifiers.new("bev",'BEVEL'); m.width=bevel; m.segments=3
        bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=m.name)
    if material: o.data.materials.append(material)
    return link(smooth(o),col)
def cyl(name,loc,radius,depth,material,col="BODY",rot=(0,0,0),scale_y=1.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=radius,depth=depth,location=loc)
    o=bpy.context.object; o.name=name; o.rotation_euler=rot; o.scale.y=scale_y; bpy.ops.object.transform_apply(scale=True,rotation=True)
    if material: o.data.materials.append(material)
    return link(smooth(o),col)
def lathe(name,profile,material,col="BODY"):
    # profile: (rx,ry,z) bottom->top, elliptical rings, capped
    verts=[]; faces=[]; N=40
    for rx,ry,z in profile:
        for i in range(N):
            a=2*math.pi*i/N; verts.append((rx*math.cos(a),ry*math.sin(a),z))
    for r in range(len(profile)-1):
        for i in range(N):
            a=r*N+i; b=r*N+(i+1)%N; c=(r+1)*N+(i+1)%N; d=(r+1)*N+i; faces.append((a,b,c,d))
    cb=len(verts); verts.append((0,0,profile[0][2])); ct=len(verts); verts.append((0,0,profile[-1][2]))
    for i in range(N): faces.append((cb,(i+1)%N,i))
    base=(len(profile)-1)*N
    for i in range(N): faces.append((ct,base+i,base+(i+1)%N))
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); COLS[col].objects.link(o)
    if material: me.materials.append(material)
    return smooth(o)
def lathe_arc(name,profile,material,col,a0,a1):
    verts=[];faces=[];N=28
    for rx,ry,z in profile:
        for i in range(N+1):
            a=a0+(a1-a0)*i/N; verts.append((rx*math.cos(a),ry*math.sin(a),z))
    for r in range(len(profile)-1):
        for i in range(N):
            a=r*(N+1)+i;b=a+1;c=a+N+2;d=a+N+1;faces.append((a,b,c,d))
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);COLS[col].objects.link(o);me.materials.append(material)
    # solidify for cloth thickness
    m=o.modifiers.new("cloth",'SOLIDIFY');m.thickness=.008
    return smooth(o)
def tube(name,pts,radius,material,col="HAIR"):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=radius; cu.bevel_resolution=2; cu.resolution_u=3
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for bp,p in zip(sp.bezier_points,pts): bp.co=p; bp.handle_left_type=bp.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,cu); COLS[col].objects.link(o)
    if material: cu.materials.append(material)
    return o
def strands(name,gen,count,radius=.0013):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=radius; cu.bevel_resolution=1; cu.resolution_u=2
    made=0; tries=0
    while made<count and tries<count*20:
        tries+=1; pts=gen()
        if not pts: continue
        sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
        for bp,p in zip(sp.bezier_points,pts): bp.co=p; bp.handle_left_type=bp.handle_right_type='AUTO'
        made+=1
    o=bpy.data.objects.new(name,cu); COLS["HAIR"].objects.link(o); cu.materials.append(HAIRM); return o

PARTS={}  # name -> (obj,bone)
def reg(o,bone): PARTS[o.name]=(o,bone); return o
# ---------- BODY (1.75m, facing -Y) ----------
reg(lathe("Torso_skin",[(.145,.095,.92),(.16,.10,1.05),(.175,.105,1.22),(.185,.105,1.36),(.16,.095,1.46),(.07,.06,1.52)],SKIN),"chest")
reg(cyl("Neck",(0,0,1.505),.044,.19,SKIN),"neck")
reg(sphere("Pelvis", (0,0,.95),(.155,.10,.11),PANTS),"hips")
for s,sgn in (("L",1),("R",-1)):
    reg(sphere(f"Shoulder_{s}",(sgn*.178,0,1.43),(.047,.047,.047),SHIRT),"chest")
    reg(sphere(f"UpperArm_{s}",(sgn*.242,0,1.29),(.045,.045,.155),SKIN),f"upper_arm.{s}")
    reg(cyl(f"Sleeve_{s}",(sgn*.232,0,1.355),.056,.16,SHIRT),f"upper_arm.{s}")
    reg(sphere(f"Elbow_{s}",(sgn*.255,0,1.14),(.039,.039,.045),SKIN),f"forearm.{s}")
    reg(sphere(f"Forearm_{s}",(sgn*.265,-.005,1.00),(.037,.037,.135),SKIN),f"forearm.{s}")
    reg(box(f"Hand_{s}",(sgn*.27,-.01,.845),(.075,.028,.11),SKIN,bevel=.018),f"hand.{s}")
    # fingers: 4 + thumb, 2 segments visible
    for fi,fname in enumerate(["index","middle","ring","pinky"]):
        fx=sgn*.27+(fi-1.5)*.017; fl=.075-(abs(fi-1.5)*.008)
        reg(sphere(f"Finger_{fname}.{s}",(fx,-.012,.845-.055-fl/2),(.0085,.0085,fl/2),SKIN,seg=16),f"{fname}_01.{s}")
    reg(sphere(f"Thumb.{s}",(sgn*.232,-.025,.86),(.009,.009,.035),SKIN,seg=16),f"thumb_01.{s}")
    reg(sphere(f"Thigh_{s}",(sgn*.092,0,.72),(.063,.068,.24),SKIN),f"thigh.{s}")
    reg(sphere(f"Knee_{s}",(sgn*.095,-.01,.50),(.047,.047,.052),SKIN),f"shin.{s}")
    reg(sphere(f"Shin_{s}",(sgn*.095,0,.30),(.043,.046,.21),SKIN),f"shin.{s}")
    reg(sphere(f"Ankle_{s}",(sgn*.095,0,.09),(.04,.04,.045),SKIN),f"foot.{s}")
    reg(box(f"Sandal_{s}",(sgn*.095,-.055,.025),(.09,.27,.035),SHOE,bevel=.015),f"foot.{s}")
    reg(box(f"Foot_{s}",(sgn*.095,-.05,.055),(.075,.23,.045),SKIN,bevel=.02),f"foot.{s}")
    reg(box(f"SandalStrap_{s}",(sgn*.095,-.09,.085),(.085,.035,.018),SHOE,bevel=.006),f"foot.{s}")
# clothing shirt over torso
reg(lathe("Shirt_navy",[(.155,.105,.94),(.168,.11,1.06),(.182,.114,1.24),(.188,.114,1.38),(.172,.104,1.455),(.132,.088,1.50),(.068,.058,1.525)],SHIRT,"CLOTHING"),"chest")
reg(cyl("Shirt_collar",(0,0,1.512),.060,.035,SHIRT,"CLOTHING",scale_y=.85),"chest")
for i,z in enumerate([1.44,1.34,1.24,1.14,1.04]):
    reg(sphere(f"Button_{i}",(0,-.116,z),(.008,.004,.008),BLACK,"CLOTHING",seg=16),"chest")
reg(lathe("Mundu_waistband",[(.175,.128,.88),(.165,.118,.97)],PANTS,"CLOTHING"),"hips")
reg(lathe_arc("Mundu_back_side_wrap",[(.225,.185,.58),(.21,.165,.74),(.185,.135,.90)],PANTS,"CLOTHING",-0.55,math.pi+0.55),"hips")
reg(lathe_arc("Mundu_kasavu_back",[(.228,.188,.575),(.224,.184,.625)],KASAVU,"CLOTHING",-0.55,math.pi+0.55),"hips")
for _s,_sgn in (("L",1),("R",-1)):
    reg(box(f"Mundu_front_panel_{_s}",(_sgn*.098,-.132,.78),(.175,.016,.37),PANTS,"CLOTHING",bevel=.006),f"thigh.{_s}")
    reg(box(f"Mundu_kasavu_front_{_s}",(_sgn*.098,-.142,.615),(.175,.018,.045),KASAVU,"CLOTHING",bevel=.004),f"thigh.{_s}")
    reg(box(f"Mundu_back_panel_{_s}",(_sgn*.095,.145,.76),(.185,.018,.40),PANTS,"CLOTHING",bevel=.006),f"thigh.{_s}")
    reg(box(f"Mundu_kasavu_backpanel_{_s}",(_sgn*.095,.156,.585),(.185,.020,.045),KASAVU,"CLOTHING",bevel=.004),f"thigh.{_s}")
reg(box("Mundu_front_fold",(0,-.145,.82),(.05,.014,.28),PANTS,"CLOTHING",bevel=.005),"hips")
reg(box("Shirt_pocket",(.085,-.112,1.32),(.07,.012,.085),SHIRT,"CLOTHING",bevel=.004),"chest")
# ---------- HEAD ----------
HC=Vector((0,0,1.640)); HR=(.078,.095,.125)
head=sphere("Head",tuple(HC),HR,SKIN,"HEAD",seg=48)
# taper jaw/chin, slight cheek, flatten back a touch (neutral, not beautified)
for v in head.data.vertices:
    p=Vector(v.co); t=(p.z/HR[2])  # -1 chin .. 1 crown
    # width profile: crown .90, forehead .94, cheekbones 1.0, jaw .78, chin .58
    prof=0.90+0.10*math.exp(-((t-0.05)**2)/0.08)
    if t<-0.25: prof*=1-0.42*(-t-0.25)
    v.co.x*=prof
    if p.y<0:
        # flatten face plane slightly, recess eye band, keep brow/cheek relief
        v.co.y*=0.96
        if 0.02<t<0.30: v.co.y*=0.97
        if t<-0.55: v.co.y*=1-0.18*(-t-0.55)  # chin recedes under lip
    if p.y>0.05: v.co.y*=0.95
    v.co.x*=1.0+0.006*math.sin(p.z*35)  # subtle asymmetry
head.data.update(); reg(head,"head")
# nose: bridge + tip + nostril wings
reg(sphere("Nose_bridge",(0,-.086,1.638),(.008,.015,.034),SKIN,"HEAD"),"head")
reg(sphere("Nose_tip",(0,-.095,1.602),(.012,.0115,.011),SKIN,"HEAD"),"head")
for s,sgn in (("L",1),("R",-1)):
    reg(sphere(f"NostrilWing_{s}",(sgn*.016,-.093,1.593),(.0095,.009,.008),SKIN,"HEAD",seg=20),"head")
    reg(sphere(f"Nostril_{s}",(sgn*.008,-.098,1.588),(.004,.004,.003),MOUTH,"HEAD",seg=12),"head")
    reg(sphere(f"Ear_{s}",(sgn*.077,.004,1.640),(.010,.020,.030),SKIN,"HEAD"),"head")
    reg(sphere(f"EarInner_{s}",(sgn*.083,.0,1.642),(.004,.009,.015),SKIN,"HEAD",seg=20),"head")
# lips / mouth / teeth / tongue
reg(sphere("Mouth_cavity",(0,-.068,1.556),(.030,.018,.015),MOUTH,"TEETH"),"head")
reg(box("Teeth_upper",(0,-.060,1.562),(.044,.010,.015),TEETHM,"TEETH",bevel=.004),"head")
reg(box("Teeth_lower",(0,-.058,1.546),(.040,.009,.012),TEETHM,"TEETH",bevel=.004),"jaw")
reg(sphere("Tongue",(0,-.062,1.542),(.020,.026,.009),TONGUE,"TEETH"),"jaw")
reg(sphere("Lip_upper",(0,-.076,1.561),(.026,.0065,.005),LIP,"HEAD"),"head")
reg(sphere("Lip_lower",(0,-.073,1.551),(.019,.0055,.0048),LIP,"HEAD"),"jaw")
reg(box("Mouth_line",(0,-.079,1.556),(.048,.003,.0028),MOUTH,"HEAD",bevel=.0012),"head")
reg(sphere("Chin",(0,-.058,1.528),(.030,.026,.022),SKIN,"HEAD"),"jaw")
# eyes
for s,sgn in (("L",1),("R",-1)):
    ex=sgn*.032
    reg(sphere(f"Eyeball_{s}",(ex,-.079,1.664),(.0125,.0125,.0125),WHITE,"EYES",seg=32),f"eye.{s}")
    reg(sphere(f"Iris_{s}",(ex,-.0905,1.663),(.0065,.003,.0065),IRIS,"EYES",seg=24),f"eye.{s}")
    reg(sphere(f"Pupil_{s}",(ex,-.093,1.663),(.0028,.0018,.0028),BLACK,"EYES",seg=16),f"eye.{s}")
    reg(sphere(f"Cornea_{s}",(ex,-.079,1.664),(.0128,.0128,.0128),CORNEA,"EYES",seg=24),f"eye.{s}")
    lid=sphere(f"EyelidUpper_{s}",(ex,-.085,1.674),(.0155,.0075,.005),SKIN,"EYES",seg=24); reg(lid,"head")
    reg(sphere(f"EyelidLower_{s}",(ex,-.084,1.653),(.0145,.0065,.004),SKIN,"EYES",seg=24),"head")
    # brow: thick dark tube, slight arch
    pts=[(sgn*.010,-.089,1.684),(sgn*.032,-.092,1.689),(sgn*.054,-.086,1.683)]
    reg(tube(f"Eyebrow_{s}",pts,.0026,HAIRM,"HAIR"),"head")
    # upper lashes: thin dark arc
    pts=[(ex-.013,-.089,1.668),(ex,-.091,1.670),(ex+.013,-.089,1.668)]
    reg(tube(f"Eyelashes_{s}",pts,.0012,HAIRM,"HAIR"),"head")
# ---------- HAIR / BEARD strands ----------
def scalp_pt():
    # random direction biased top/back/sides, reject face front-low
    for _ in range(30):
        a=random.uniform(0,2*math.pi); u=random.uniform(-.15,1)
        r=math.sqrt(max(0,1-u*u)); d=Vector((r*math.cos(a),r*math.sin(a),u))
        if d.y<-0.08 and d.z<0.72: continue  # raised hairline, no fringe curtain
        if d.z<-0.18 and abs(d.x)<0.80: continue
        p=HC+Vector((d.x*HR[0]*1.02,d.y*HR[1]*1.02,d.z*HR[2]*1.02))
        if p.z<1.64 and d.y<0: continue
        return p,d
    return None,None
def hair_gen():
    p,d=scalp_pt()
    if p is None: return None
    # top volume, sides/back shorter; wavy S-curve droop
    topness=max(0.0,d.z); L=(random.uniform(.025,.045)+.025*topness)*(0.5 if p.z<1.70 else 1.0); w=random.uniform(-.014,.014)
    mid=p+Vector((d.x*.010+w, d.y*.010+.005, .018*topness+.004))
    end=p+Vector((d.x*.016-w, d.y*.014+.010, .020*topness-L))
    return [tuple(p),tuple(mid),tuple(end)]
reg(strands("Hair_scalp_strands",hair_gen,1700,.00085),"head")
def beard_gen():
    a=random.uniform(-1.35,1.35)  # around front jaw (front -Y)
    # jaw boundary: higher at sideburns, lower line under lip at front
    ztop=1.542+0.040*abs(math.sin(a))
    x=math.sin(a)*.066; y=-math.cos(a)*.074; z=random.uniform(1.524,ztop)
    if z>1.540 and abs(x)<.038: return None  # keep lips clear
    p=Vector((x,y,z)); L=random.uniform(.006,.016)
    return [tuple(p),tuple(p+Vector((x*.12,-.008,-L*.6))),tuple(p+Vector((x*.18,-.010,-L)))]
reg(strands("Beard_strands",beard_gen,1300,.00065),"jaw")
def moustache_gen():
    sgn=random.choice([-1,1]); x=sgn*random.uniform(.004,.033); z=1.572-abs(x)*.25; p=Vector((x,-.083,z))
    return [tuple(p),tuple(p+Vector((sgn*.006,-.002,-.004))),tuple(p+Vector((sgn*.010,-.001,-.009)))]
reg(strands("Moustache_strands",moustache_gen,520,.00045),"head")
def brow_gen():
    s=random.choice([-1,1]); x=s*random.uniform(.011,.052); p=Vector((x,-.091,1.687-abs(abs(x)-.032)*.14))
    return [tuple(p),tuple(p+Vector((s*.008,-.002,.003)))]
reg(strands("Eyebrow_strands",brow_gen,240,.00065),"head")
# ---------- SHAPE KEYS (subset, honest) ----------
def add_shape(obj,name,fn):
    if not obj.data.shape_keys: obj.shape_key_add(name="Basis")
    sk=obj.shape_key_add(name=name)
    for i,v in enumerate(obj.data.vertices):
        sk.data[i].co=fn(Vector(v.co),obj)
    return sk
# head local coords: origin at HC, so local z -0.118..0.118, front y negative
add_shape(head,"jawOpen",lambda p,o: p+Vector((0,0.004,-0.028)) if p.z<-0.055 and p.y<-0.02 else p)
add_shape(head,"mouthSmileLeft",lambda p,o: p+Vector((0.010,-0.002,0.010)) if p.x>0.025 and -0.10<p.z<-0.06 and p.y<-0.05 else p)
add_shape(head,"mouthSmileRight",lambda p,o: p+Vector((-0.010,-0.002,0.010)) if p.x<-0.025 and -0.10<p.z<-0.06 and p.y<-0.05 else p)
add_shape(head,"browInnerUp",lambda p,o: p+Vector((0,0,0.010)) if abs(p.x)<0.045 and 0.045<p.z<0.085 and p.y<-0.06 else p)
add_shape(head,"eyeBlinkLeft",lambda p,o: p+Vector((0,-0.004,-0.014)) if p.x>0.012 and 0.015<p.z<0.055 and p.y<-0.06 else p)
add_shape(head,"eyeBlinkRight",lambda p,o: p+Vector((0,-0.004,-0.014)) if p.x<-0.012 and 0.015<p.z<0.055 and p.y<-0.06 else p)
for nm in ["jawOpen","mouthSmileLeft","mouthSmileRight","browInnerUp","eyeBlinkLeft","eyeBlinkRight"]:
    head.data.shape_keys.key_blocks[nm].value=0.0
# ---------- ARMATURE ----------
arm_data=bpy.data.armatures.new("HumanRig"); arm=bpy.data.objects.new("RIG_Human",arm_data)
COLS["RIG"].objects.link(arm); bpy.context.view_layer.objects.active=arm
bpy.ops.object.mode_set(mode='EDIT')
BONES=[ # name, head, tail, parent
 ("root",(0,0,0),(0,0,.18),None),("hips",(0,0,.95),(0,0,1.08),"root"),
 ("spine_01",(0,0,1.08),(0,0,1.22),"hips"),("spine_02",(0,0,1.22),(0,0,1.36),"spine_01"),
 ("chest",(0,0,1.36),(0,0,1.48),"spine_02"),("neck",(0,0,1.48),(0,0,1.58),"chest"),
 ("head",(0,0,1.58),(0,0,1.76),"neck"),("jaw",(0,-.02,1.58),(0,-.09,1.53),"head"),
 ("eye.L",(.032,-.05,1.664),(.032,-.13,1.664),"head"),("eye.R",(-.032,-.05,1.664),(-.032,-.13,1.664),"head"),
]
for s,sgn in (("L",1),("R",-1)):
    BONES += [(f"clavicle.{s}",(sgn*.05,0,1.46),(sgn*.20,0,1.44),"chest"),
     (f"upper_arm.{s}",(sgn*.21,0,1.44),(sgn*.255,0,1.15),f"clavicle.{s}"),
     (f"forearm.{s}",(sgn*.255,0,1.15),(sgn*.27,0,.90),f"upper_arm.{s}"),
     (f"hand.{s}",(sgn*.27,0,.90),(sgn*.27,-.01,.79),f"forearm.{s}")]
    for fi,fname in enumerate(["index","middle","ring","pinky"]):
        fx=sgn*.27+(fi-1.5)*.017
        BONES.append((f"{fname}_01.{s}",(fx,-.01,.80),(fx,-.012,.72),f"hand.{s}"))
    BONES.append((f"thumb_01.{s}",(sgn*.24,-.02,.88),(sgn*.225,-.03,.80),f"hand.{s}"))
    BONES += [(f"thigh.{s}",(sgn*.095,0,.95),(sgn*.095,0,.50),"hips"),
     (f"shin.{s}",(sgn*.095,0,.50),(sgn*.095,0,.09),f"thigh.{s}"),
     (f"foot.{s}",(sgn*.095,0,.09),(sgn*.095,-.16,.03),f"shin.{s}"),
     (f"toe.{s}",(sgn*.095,-.16,.03),(sgn*.095,-.22,.03),f"foot.{s}")]
for name,h,t,parent in BONES:
    b=arm_data.edit_bones.new(name); b.head=h; b.tail=t
    if parent: b.parent=arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
# parent parts to bones (rigid skinning approximation)
# Rigid skinning: armature modifier, all verts weight 1 to its bone (rest pose = identity)
for name,(o,bone) in PARTS.items():
    if bone not in arm_data.bones: continue
    if o.type=='CURVE':
        bpy.context.view_layer.objects.active=o; o.select_set(True)
        bpy.ops.object.convert(target='MESH'); o=bpy.context.object; o.name=name; PARTS[name]=(o,bone); o.select_set(False)
    if o.type=='MESH':
        vg=o.vertex_groups.new(name=bone); vg.add(list(range(len(o.data.vertices))),1.0,'REPLACE')
        mod=o.modifiers.new("Armature",'ARMATURE'); mod.object=arm
bpy.context.view_layer.update()
# ---------- ACTIONS ----------
for pb in arm.pose.bones: pb.rotation_mode='XYZ'
def key(action_name,frame,rots,locs=None):
    act=bpy.data.actions.get(action_name) or bpy.data.actions.new(action_name); act.use_fake_user=True
    arm.animation_data_create(); arm.animation_data.action=act
    scene.frame_set(frame)
    for bone,rot in rots.items():
        pb=arm.pose.bones[bone]; pb.rotation_euler=rot; pb.keyframe_insert("rotation_euler",frame=frame)
    for bone,loc in (locs or {}).items():
        pb=arm.pose.bones[bone]; pb.location=loc; pb.keyframe_insert("location",frame=frame)
    return act
def clear_pose():
    for pb in arm.pose.bones: pb.rotation_euler=(0,0,0); pb.location=(0,0,0)
D=math.radians
# IDLE breathing/blink-ish head
for f,ph in [(1,0),(45,1),(90,0)]:
    clear_pose(); key("IDLE",f,{"chest":(D(1.2*ph),0,0),"head":(D(-1*ph),0,D(2*ph)),"upper_arm.L":(0,0,D(3)),"upper_arm.R":(0,0,D(-3))},{"hips":(0,0,.004*ph)})
# WALK 32f loop: thigh swing X, knee bend (+X?), arm opposite, pelvis rot Z/Y
for i,f in enumerate([1,9,17,25,33]):
    ph=math.sin(i*math.pi/2); ph2=math.sin(i*math.pi/2+math.pi)
    clear_pose()
    key("WALK",f,{"thigh.L":(D(24*ph),0,0),"thigh.R":(D(24*ph2),0,0),
      "shin.L":(D(-18-22*max(0,-ph)),0,0),"shin.R":(D(-18-22*max(0,-ph2)),0,0),
      "foot.L":(D(10*ph),0,0),"foot.R":(D(10*ph2),0,0),
      "upper_arm.L":(D(18*ph2),0,D(4)),"upper_arm.R":(D(18*ph),0,D(-4)),
      "forearm.L":(D(-14),0,0),"forearm.R":(D(-14),0,0),
      "hips":(0,D(4*ph),D(3*ph)),"chest":(D(3),D(-4*ph),0),"head":(D(-2),0,0)},
      {"hips":(0,0,.012*abs(math.cos(i*math.pi/2)))})
# RUN 20f
for i,f in enumerate([1,6,11,16,21]):
    ph=math.sin(i*math.pi/2); ph2=-ph; clear_pose()
    key("RUN",f,{"thigh.L":(D(42*ph),0,0),"thigh.R":(D(42*ph2),0,0),
      "shin.L":(D(-35-45*max(0,-ph)),0,0),"shin.R":(D(-35-45*max(0,-ph2)),0,0),
      "upper_arm.L":(D(38*ph2),0,D(6)),"upper_arm.R":(D(38*ph),0,D(-6)),
      "forearm.L":(D(-70),0,0),"forearm.R":(D(-70),0,0),
      "chest":(D(12),D(-6*ph),0),"hips":(0,D(6*ph),0),"head":(D(-8),0,0)},
      {"hips":(0,0,.035*abs(math.cos(i*math.pi/2)))})
# WAVE
for f,rz in [(1,0),(10,-150),(18,-125),(26,-150),(36,0)]:
    clear_pose(); key("WAVE",f,{"upper_arm.R":(0,0,D(rz)),"forearm.R":(0,0,D(-18 if f in(18,) else 8)),"head":(0,0,D(4))})
# TALKING gestures/head (jaw shape key animated separately below)
for i,f in enumerate([1,12,24,36,48,60]):
    clear_pose(); key("TALKING",f,{"head":(D(2*math.sin(i)),D(4*math.sin(i*1.7)),0),
      "upper_arm.L":(D(-22-8*math.sin(i*2)),0,D(10)),"forearm.L":(D(-38),0,0),
      "upper_arm.R":(D(-18-8*math.cos(i*2)),0,D(-10)),"forearm.R":(D(-34),0,0),"jaw":(D(7+5*math.sin(i*3)),0,0)})
# shape key animation for talking/blink on head (in TALKING action via keyframes on shape keys)
arm.animation_data.action=bpy.data.actions["TALKING"]
for f,v in [(1,.1),(8,.7),(15,.2),(22,.85),(30,.3),(38,.75),(46,.15),(54,.6),(60,.1)]:
    head.data.shape_keys.key_blocks["jawOpen"].value=v
    head.data.shape_keys.key_blocks["jawOpen"].keyframe_insert("value",frame=f)
for f,v in [(1,0),(28,0),(31,1),(34,0),(60,0)]:
    for nm in ("eyeBlinkLeft","eyeBlinkRight"):
        head.data.shape_keys.key_blocks[nm].value=v; head.data.shape_keys.key_blocks[nm].keyframe_insert("value",frame=f)
head.data.shape_keys.key_blocks["jawOpen"].value=0
clear_pose(); arm.animation_data.action=bpy.data.actions["IDLE"]; scene.frame_set(1)
# ---------- LIGHTS / CAMERAS / GROUND ----------
bpy.ops.mesh.primitive_plane_add(size=8,location=(0,0,0)); g=bpy.context.object; g.name="Ground_studio"
g.data.materials.append(mat("Ground",(0.55,0.56,0.58,1),.9)); link(g,"LIGHTING")
def light(name,loc,energy,size,color=(1,1,1)):
    d=bpy.data.lights.new(name,'AREA'); d.energy=energy; d.shape='DISK'; d.size=size; d.color=color
    o=bpy.data.objects.new(name,d); o.location=loc; COLS["LIGHTING"].objects.link(o)
    o.rotation_euler=(Vector((0,0,1.35))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
light("Key_soft",(-1.6,-2.2,2.4),190,1.6,(1,.96,.9)); light("Fill",(1.8,-1.8,1.6),65,1.4)
light("Rim",(0.8,1.8,2.5),150,1.0,(.85,.9,1))
def camera(name,loc,target,lens=70):
    d=bpy.data.cameras.new(name); d.lens=lens; o=bpy.data.objects.new(name,d); o.location=loc
    COLS["CAMERAS"].objects.link(o); o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
cams={"CAMERA_FRONT_PORTRAIT":camera("CAMERA_FRONT_PORTRAIT",(0,-1.15,1.63),(0,0,1.60),75),
 "CAMERA_THREE_QUARTER":camera("CAMERA_THREE_QUARTER",(.75,-.95,1.68),(0,0,1.58),70),
 "CAMERA_FULL_BODY":camera("CAMERA_FULL_BODY",(0,-3.6,1.05),(0,0,.92),55),
 "CAMERA_LEFT_PROFILE":camera("CAMERA_LEFT_PROFILE",(1.15,0,1.63),(0,0,1.60),75),
 "CAMERA_FACE_CLOSEUP":camera("CAMERA_FACE_CLOSEUP",(0,-.62,1.64),(0,0,1.62),85),
 "CAMERA_BACK_FULL":camera("CAMERA_BACK_FULL",(0,3.4,1.15),(0,0,.85),55)}
scene.camera=cams["CAMERA_FRONT_PORTRAIT"]
scene.frame_start=1; scene.frame_end=90
os.makedirs(os.path.join(ROOT,"output"),exist_ok=True)
out=os.path.join(ROOT,"output","human_final.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED",out,"objects",len(bpy.data.objects),"bones",len(arm_data.bones),"actions",[a.name for a in bpy.data.actions])
