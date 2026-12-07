import bpy, math, os
from mathutils import Vector
from math import sin, cos, pi
# Gu Tao / Taotie creature: high-detail procedural sculpted assembly
OUT='/workspace/taotie_beast'
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for d in bpy.data.materials: bpy.data.materials.remove(d)
def mat(name, color, metallic=0.0, rough=.4, emission=None):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Metallic'].default_value=metallic; p.inputs['Roughness'].default_value=rough
    if name in {'01 | Obsidian jade hide','02 | Deep malachite scales'}:
        n=m.node_tree.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=34; n.inputs['Detail'].default_value=5; n.inputs['Roughness'].default_value=.72
        b=m.node_tree.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.22; b.inputs['Distance'].default_value=.035
        m.node_tree.links.new(n.outputs['Fac'],b.inputs['Height']); m.node_tree.links.new(b.outputs['Normal'],p.inputs['Normal'])
    if emission:
        p.inputs['Emission Color'].default_value=(*emission,1); p.inputs['Emission Strength'].default_value=1.5
    return m
hide=mat('01 | Obsidian jade hide',(.018,.055,.049),.18,.43)
scale=mat('02 | Deep malachite scales',(.025,.105,.085),.32,.38)
bronze=mat('03 | Aged ritual bronze',(.22,.105,.035),.68,.38)
gold=mat('04 | Edge-worn antique gold',(.72,.43,.12),.78,.22)
horn=mat('05 | Bone and keratin',(.42,.31,.18),.18,.31)
black=mat('06 | Mouth shadow',(.018,.009,.012),.1,.3)
teeth=mat('07 | Ivory fangs',(.88,.78,.56),.08,.22)
eye=mat('08 | Molten amber eyes',(1,.22,.018),.25,.16,(1,.12,.005))
glow=mat('09 | Ember fissures',(.55,.045,.008),.4,.22,(1,.035,.002))
stone=mat('10 | Basalt plinth',(.025,.032,.038),.45,.32)
def smooth(o):
    if o.type=='MESH':
        for p in o.data.polygons:p.use_smooth=True
    return o
def uv(name, loc, scalev, material, seg=32, rings=20, rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scalev
    if rot:o.rotation_euler=rot
    o.data.materials.append(material); smooth(o); return o
def cone_between(name,a,b,r1,r2,material,verts=16):
    a,b=Vector(a),Vector(b); d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=d.length, location=(a+b)/2)
    o=bpy.context.object; o.name=name; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.data.materials.append(material); smooth(o); return o
def curve(name, pts, bevel, material, res=16):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.resolution_u=24; c.bevel_depth=bevel; c.bevel_resolution=4
    s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for p,co in zip(s.bezier_points,pts):p.co=co; p.handle_left_type='AUTO'; p.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); o.data.materials.append(material); return o
# Core anatomy
uv('Torso | barrel chest', (0,0,1.72),(1.02,1.72,.88),hide,64,40)
uv('Shoulder mantle',(0,-1.12,2.03),(1.12,.78,.91),scale,56,36)
uv('Haunch core',(0,1.02,1.65),(.96,.92,.78),hide,48,32)
uv('Neck rising',(0,-1.78,2.12),(.78,.78,.92),hide,48,32,(-.28,0,0))
uv('Cranium',(0,-2.27,2.52),(.91,.76,.78),scale,64,40)
uv('Forehead boss',(0,-2.56,2.92),(.68,.42,.36),bronze,48,32)
# broad muzzle, split nose and jaw
uv('Upper muzzle',(0,-2.89,2.27),(.72,.55,.43),hide,56,32)
uv('Lower jaw',(0,-2.83,1.94),(.67,.52,.25),bronze,48,28)
uv('Mouth cavity',(0,-3.13,2.08),(.51,.17,.18),black,40,24)
for x in [-.42,.42]:
    uv('Nasal plate',(x,-3.27,2.42),(.27,.16,.18),bronze,32,20)
    uv('Nostril',(x,-3.39,2.48),(.085,.035,.055),black,20,12)
    # eyes set under heavy brows
    uv('Eye socket',(x*.83,-2.82,2.68),(.28,.16,.23),black,32,20)
    uv('Iris',(x*.83,-2.96,2.68),(.16,.085,.15),eye,32,20)
    uv('Pupil',(x*.83,-3.035,2.68),(.055,.035,.10),black,24,16)
    uv('Brow ridge',(x*.86,-2.87,2.91),(.42,.22,.16),bronze,36,20, (0,0,-x*.4))
    # tusks
    cone_between('Upper saber tusk',(x*.78,-3.05,2.30),(x*.88,-3.18,1.78),.15,.012,teeth,24)
    cone_between('Lower fang',(x*.42,-3.08,1.98),(x*.45,-3.15,2.25),.10,.008,teeth,20)
# Nose bridge and iconic central taotie ridge
curve('Central mask ridge',[(0,-3.03,2.95),(0,-3.25,2.72),(0,-3.38,2.48)],.095,gold)
# Crown horns sweep outward then curl upward
for side in [-1,1]:
    curve('Crown horn',[(side*.48,-2.18,3.02),(side*.83,-2.20,3.30),(side*1.12,-2.05,3.56),(side*1.20,-1.83,3.92),(side*1.08,-1.67,4.10)],.16,horn)
    curve('Temple hornlet',[(side*.72,-1.98,2.85),(side*1.05,-1.86,3.02),(side*1.25,-1.62,3.28)],.095,gold)
    # cheek plates and engraved scrollwork
    uv('Cheek guard',(side*.70,-2.57,2.25),(.30,.28,.48),bronze,36,24,(0,side*.18,side*.2))
    curve('Cheek spiral',[(side*.48,-2.84,2.18),(side*.72,-2.87,2.28),(side*.80,-2.78,2.48),(side*.64,-2.76,2.56)],.045,gold)
# shoulder armor scales, layered dorsal plates
for row,y in enumerate([-1.42,-.82,-.22,.38,.95,1.42]):
    for j,x in enumerate([-0.72,-.36,0,.36,.72]):
        z=2.45 + .20*(1-abs(x)) + .05*cos(y*2)
        o=uv('Dorsal shield scale',(x,y,z),(.23,.42,.16),bronze if (row+j)%4==0 else scale,28,18,(-.18,0,x*.14))
        # fine gold raised lip
        if (row+j)%2==0:
            curve('Scale engraved vein',[(x-.12,y-.15,z+.11),(x,y,z+.17),(x+.12,y+.15,z+.11)],.018,gold,10)
# side ribs: overlapping armor plates each flank
for side in [-1,1]:
    for i,y in enumerate([-1.25,-.72,-.18,.38,.9,1.3]):
        for k in range(2):
            z=1.48+k*.43
            uv('Flank lamellar',(side*(.88+.06*k),y,z),(.18,.34,.25),bronze if i%3==0 else scale,28,18,(0,side*.28,side*.15))
# belly segmented plates
for i in range(6):
    y=-1.22+i*.48
    uv('Ventral armor',(0,y,1.12),(.65,.30,.16),bronze,36,20)
    curve('Belly engraved line',[(-.42,y-.12,1.20),(0,y,1.29),(.42,y-.12,1.20)],.018,gold,10)
# four muscular legs with joint armor and hooked claws
for side in [-1,1]:
  for front,y in [(True,-1.18),(False,1.12)]:
    x=side*.73
    hipz=1.60 if front else 1.48
    uv('Upper limb',(x,y,hipz-.25),(.38,.48,.62),hide,40,28,(.12 if front else -.16,0,side*.12))
    knee_y=y-.10 if front else y+.12
    uv('Knee joint',(x*1.05,knee_y,.91),(.31,.34,.34),bronze,32,20)
    uv('Shin',(x*1.07,knee_y,.57),(.25,.31,.48),hide,36,24,(.12,0,side*.08))
    uv('Paw',(x*1.08,knee_y-.20,.25),(.39,.48,.22),scale,36,22)
    for claw_i in [-1,0,1]:
      cx=x*1.08+claw_i*.20
      cone_between('Obsidian claw',(cx,knee_y-.47,.27),(cx+side*.015,knee_y-.69,.055),.105,.008,horn,16)
    # shin bracer
    uv('Greave',(x*1.07,knee_y-.06,.66),(.27,.24,.32),bronze,32,20)
    curve('Greave filigree',[(x*1.07-.16,knee_y-.25,.62),(x*1.07,knee_y-.31,.79),(x*1.07+.16,knee_y-.25,.62)],.025,gold)
# tail long, muscular, plated, raised in S curve
tailpts=[(0,1.48,1.75),(0,2.05,1.62),(.05,2.65,1.52),(.18,3.18,1.68),(.28,3.58,2.02),(.18,3.82,2.45),(-.02,3.90,2.78)]
for i in range(len(tailpts)-1):
    a,b=Vector(tailpts[i]),Vector(tailpts[i+1])
    uv('Tail segment', (a+b)/2,(.42-i*.045,(b-a).length*.70,.40-i*.04),hide,32,20)
curve('Tail silhouette',tailpts,.20,hide)
for i in range(13):
    t=i/12
    y=1.8+t*1.95; z=1.8+.95*t+.18*sin(t*pi*2); x=.12*sin(t*pi*2)
    uv('Tail dorsal scute',(x,y,z+.27),(.22,.24,.16),bronze if i%3==0 else scale,24,16)
# tail terminal spear / flame tuft
curve('Tail crown barb',[(-.02,3.88,2.72),(-.30,4.10,3.02),(-.12,4.32,3.34),(.18,4.38,3.50)],.13,horn)
# mane tufts around neck and shoulders
for side in [-1,1]:
  for i in range(7):
    y=-1.65+i*.34
    z=2.2+.18*sin(i*.7)
    cone_between('Mane blade',(side*.76,y,z),(side*(1.18+.08*sin(i)),y+.14,z-.28),.19,.012,bronze if i%2 else scale,20)
# engraved glowing fissures on shoulder and forehead, restrained
for side in [-1,1]:
    curve('Ember seam',[(side*.55,-1.70,2.64),(side*.78,-1.45,2.55),(side*.86,-1.15,2.48)],.018,glow,12)
    curve('Mask rune',[(side*.18,-3.00,2.96),(side*.28,-3.08,2.83),(side*.34,-3.10,2.70)],.016,glow,10)
# shoulder ornamental bronze rings / medallions
for side in [-1,1]:
    uv('Shoulder seal',(side*.94,-1.10,2.10),(.12,.10,.22),gold,32,20)
# Fuse primary anatomy into continuous organic masses (not a pile of primitive spheres)
core_prefixes=('Torso |','Shoulder mantle','Haunch core','Neck rising','Cranium','Upper muzzle','Lower jaw')
core=[o for o in bpy.context.scene.objects if any(o.name.startswith(q) for q in core_prefixes)]
if core:
    bpy.ops.object.select_all(action='DESELECT')
    for o in core:o.select_set(True)
    bpy.context.view_layer.objects.active=core[0]
    bpy.ops.object.join()
    body=bpy.context.object; body.name='TAOTIE | Unified organic anatomy'
    body.data.remesh_voxel_size=.085
    bpy.ops.object.voxel_remesh()
    sm=body.modifiers.new('Sculpt polish | surface relaxation','SMOOTH'); sm.factor=.65; sm.iterations=2
    for poly in body.data.polygons: poly.use_smooth=True
    body.data.materials.clear(); body.data.materials.append(hide)
# floor + display plinth
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=2.35, depth=.22, location=(0,0,.02))
pl=bpy.context.object; pl.name='Basalt presentation dais'; pl.data.materials.append(stone)
bev=pl.modifiers.new('Machined bevel','BEVEL'); bev.width=.09; bev.segments=3
pl.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
bpy.ops.mesh.primitive_torus_add(major_radius=2.18, minor_radius=.035, major_segments=96, minor_segments=12, location=(0,0,.15))
bpy.context.object.name='Bronze inlay ring'; bpy.context.object.data.materials.append(gold)
# camera & lighting
def aim(o, p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(7.7,-9.6,6.4)); cam=bpy.context.object; cam.name='Hero camera'; aim(cam,(0,.1,1.85)); cam.data.lens=54; bpy.context.scene.camera=cam
def area(name,loc,power,color,size,target):
    bpy.ops.object.light_add(type='AREA',location=loc); o=bpy.context.object; o.name=name; o.data.energy=power; o.data.color=color; o.data.shape='DISK'; o.data.size=size; aim(o,target)
area('Key | warm softbox',(2,-5,7),1700,(1,.72,.48),5,(0,0,1.8))
area('Fill | jade bounce',(-5,-2,3.5),1250,(.22,.72,.62),4,(0,0,1.8))
area('Rim | infernal gold',(1,4,5.5),2400,(1,.36,.10),3,(0,0,2))
area('Top | moonlight',(-1,1,7),1100,(.48,.64,1),3,(0,0,1.5))
world=bpy.context.scene.world or bpy.data.worlds.new('Night studio'); bpy.context.scene.world=world; world.use_nodes=True; world.node_tree.nodes['Background'].inputs[0].default_value=(.012,.018,.026,1); world.node_tree.nodes['Background'].inputs[1].default_value=.35
scene=bpy.context.scene; scene.render.engine='CYCLES'; scene.cycles.samples=32
scene.cycles.use_denoising=True
scene.render.resolution_x=1400; scene.render.resolution_y=1050; scene.render.resolution_percentage=75
scene.view_settings.view_transform='AgX'
scene.render.image_settings.file_format='PNG'; scene.render.filepath=OUT+'/taotie_blockout_preview.png'
# Organize collections by functional groups based on object names
for o in list(scene.objects):
    if o.type in {'LIGHT','CAMERA'}: continue
    name=o.name.lower()
    coll='01_CREATURE_HIGH_DETAIL'
    if 'dais' in name or 'inlay' in name: coll='03_PRESENTATION'
    target=bpy.data.collections.get(coll) or bpy.data.collections.new(coll)
    if target.name not in [c.name for c in scene.collection.children]: scene.collection.children.link(target)
    if target.name not in [c.name for c in o.users_collection]:
        for c in list(o.users_collection): c.objects.unlink(o)
        target.objects.link(o)
# Save native project
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/Taotie_Beast_WIP.blend')
# preview render
bpy.ops.render.render(write_still=True)
# Export GLB game-ready source mesh (current first pass is static; rigging is next stage)
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type in {'MESH','CURVE'} and o.name not in {'Basalt presentation dais'}:
        o.select_set(True)
bpy.context.view_layer.objects.active=next((o for o in scene.objects if o.select_get()),None)
bpy.ops.export_scene.gltf(filepath=OUT+'/Taotie_Beast_Blockout.glb',export_format='GLB',use_selection=True,export_apply=True)
print('TAOTIE_BUILD_OK',len(scene.objects),'objects')