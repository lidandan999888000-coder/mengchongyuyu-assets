import bpy, math, os
from mathutils import Vector
from math import sin, cos, pi
ROOT='/workspace/taotie_beast'
blend=ROOT+'/Taotie_Beast_WIP.blend'
bpy.ops.wm.open_mainfile(filepath=blend)
scene=bpy.context.scene
# ---------- PBR refinement ----------
for m in bpy.data.materials:
    if not m.use_nodes: continue
    p=m.node_tree.nodes.get('Principled BSDF')
    if not p: continue
    name=m.name
    if 'hide' in name.lower() or 'malachite' in name.lower():
        p.inputs['Roughness'].default_value=.42
        noise=m.node_tree.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=42; noise.inputs['Detail'].default_value=6; noise.inputs['Roughness'].default_value=.78
        bump=m.node_tree.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.24; bump.inputs['Distance'].default_value=.028
        m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']); m.node_tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    elif 'bronze' in name.lower():
        p.inputs['Metallic'].default_value=.72; p.inputs['Roughness'].default_value=.34
# ---------- sculptural facial and body detailing ----------
def mat(name,color,metal=0,rough=.35,em=None):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*color,1); m.use_nodes=True; p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough
    if em: p.inputs['Emission Color'].default_value=(*em,1); p.inputs['Emission Strength'].default_value=1.8
    return m
bronze=mat('03 | Aged ritual bronze',(.22,.105,.035),.72,.34)
gold=mat('04 | Edge-worn antique gold',(.62,.34,.075),.8,.24)
hide=mat('01 | Obsidian jade hide',(.018,.055,.049),.18,.42)
scale=mat('02 | Deep malachite scales',(.025,.105,.085),.32,.38)
glow=mat('09 | Ember fissures',(.55,.045,.008),.4,.22,(1,.035,.002))
def uv(name,loc,sc,ma,seg=32,rings=20,rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=loc)
    o=bpy.context.object;o.name=name;o.scale=sc
    if rot:o.rotation_euler=rot
    o.data.materials.append(ma)
    for f in o.data.polygons:f.use_smooth=True
    return o
def curve(name,pts,bevel,ma):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=20;c.bevel_depth=bevel;c.bevel_resolution=4
    s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
    for p,co in zip(s.bezier_points,pts):p.co=co;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(ma);return o
def cone(name,a,b,r1,r2,ma):
    a,b=Vector(a),Vector(b);d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=20,radius1=r1,radius2=r2,depth=d.length,location=(a+b)/2)
    o=bpy.context.object;o.name=name;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(ma)
    for f in o.data.polygons:f.use_smooth=True
    return o
# Eye socket inset rims + brow architecture, on both sides
for s in [-1,1]:
    # brow overhang, temple ridges, cheekbone armor
    uv('Orbital brow muscle',(s*.42,-2.86,2.86),(.43,.22,.18),hide,40,24,(0,0,-s*.18))
    curve('Bronze orbital fillet',[(s*.18,-3.00,2.80),(s*.43,-3.00,2.88),(s*.66,-2.89,2.78)],.035,gold)
    curve('Temple relief scroll',[(s*.66,-2.67,2.78),(s*.82,-2.61,2.55),(s*.72,-2.72,2.34),(s*.53,-2.83,2.39)],.04,bronze)
    # layered cheek armor ribs
    for k in range(3):
        z=2.30+k*.13
        curve('Cheek layered engraving',[(s*.58,-2.83,z),(s*.78,-2.79,z+.08),(s*.88,-2.64,z+.04)],.018,gold)
    # shoulder and flank ornamental scale seams
    for k in range(4):
        y=-1.32+k*.28
        curve('Shoulder etched rune',[(s*.91,y,2.55),(s*1.00,y+.08,2.45),(s*.94,y+.17,2.35)],.014,glow if k==0 else gold)
# muzzle grooves and whisker pits
for s in [-1,1]:
    for k in range(3):
        uv('Whisker sensory pore',(s*(.36+k*.12),-3.34,2.22-k*.075),(.035,.025,.035),bronze,16,10)
# extra visible upper/lower tooth rows
for s in [-1,1]:
    for k in range(3):
        x=s*(.18+k*.15)
        cone('Inner upper tooth',(x,-3.17,2.20),(x,-3.21,1.98),.07,.005,mat('07 | Ivory fangs',(.88,.78,.56),.08,.22))
# dorsal ridge blade horns from neck to haunch, diminishing
for i in range(11):
    y=-1.62+i*.30
    z=2.88-.10*abs(y)
    h=.28+.12*sin(i*pi/10)
    cone('Dorsal crown blade',(0,y,z),(0,y+.12,z+h),.13,.006,bronze if i%2 else gold)
# Tail armor chevrons and side spines
for i in range(9):
    y=1.82+i*.22; z=1.75+.35*(i/9)+.13*sin(i*.55)
    for s in [-1,1]:
        cone('Tail lateral thorn',(s*.28,y,z),(s*.48,y+.10,z+.16),.10,.004,gold if i%3==0 else bronze)
# shoulder musculature / scapular ridges
for s in [-1,1]:
    curve('Scapular muscle ridge',[(s*.55,-1.72,2.58),(s*.88,-1.45,2.62),(s*1.02,-1.10,2.43),(s*.96,-.82,2.28)],.055,hide)
# ---------- rigging: unified skinned mesh ----------
# Convert curves to mesh, join creature geometry only; presentation plinth remains separate.
creatures=[o for o in list(scene.objects) if o.type in {'MESH','CURVE'} and not ('dais' in o.name.lower() or 'inlay' in o.name.lower())]
bpy.ops.object.select_all(action='DESELECT')
for o in creatures:o.select_set(True)
bpy.context.view_layer.objects.active=creatures[0]
bpy.ops.object.convert(target='MESH')
creatures=[o for o in scene.objects if o.select_get() and o.type=='MESH']
bpy.context.view_layer.objects.active=creatures[0]
bpy.ops.object.join()
mesh=bpy.context.object;mesh.name='TAOTIE | Skinned game mesh'
# smart UV unwrap
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(island_margin=.012,angle_limit=66)
bpy.ops.object.mode_set(mode='OBJECT')
# armature
armdata=bpy.data.armatures.new('Taotie | Deformation skeleton')
arm=bpy.data.objects.new('TAOTIE | Rig',armdata);scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
bones={}
def bone(n,h,t,parent=None):
    b=armdata.edit_bones.new(n);b.head=h;b.tail=t
    if parent:b.parent=bones[parent]
    bones[n]=b
bone('root',(0,0,.15),(0,0,.65))
bone('pelvis',(0,.95,1.25),(0,.45,1.55),'root')
bone('spine',(0,.45,1.55),(0,-.55,1.85),'pelvis')
bone('chest',(0,-.55,1.85),(0,-1.35,2.10),'spine')
bone('neck',(0,-1.35,2.10),(0,-2.0,2.42),'chest')
bone('head',(0,-2.0,2.42),(0,-2.75,2.45),'neck')
bone('jaw',(0,-2.45,2.05),(0,-2.95,2.02),'head')
for side in [-1,1]:
    ss='L' if side>0 else 'R'
    for front,y in [(True,-1.18),(False,1.12)]:
        label=('front_' if front else 'hind_')+ss
        bone(label+'_upper',(side*.72,y,1.65 if front else 1.48),(side*.78,y,.95),'chest' if front else 'pelvis')
        bone(label+'_lower',(side*.78,y,.95),(side*.80,y-.1,.35),label+'_upper')
bone('tail_01',(0,1.0,1.55),(0,2.0,1.60),'pelvis')
bone('tail_02',(0,2.0,1.60),(.08,2.9,1.60),'tail_01')
bone('tail_03',(.08,2.9,1.60),(.2,3.65,2.0),'tail_02')
bone('tail_04',(.2,3.65,2.0),(0,4.0,2.8),'tail_03')
bpy.ops.object.mode_set(mode='OBJECT');arm.select_set(False)
# vertex weights by closest bone segment, smooth blend two nearest influences
segments=[]
for b in armdata.bones:
    if b.name=='root':continue
    segments.append((b.name,Vector(arm.matrix_world@b.head_local),Vector(arm.matrix_world@b.tail_local)))
groups={n:mesh.vertex_groups.new(name=n) for n,_,_ in segments}
def segdist(p,a,b):
    ab=b-a;den=ab.length_squared
    t=max(0,min(1,(p-a).dot(ab)/den)) if den else 0
    return (p-(a+ab*t)).length
for v in mesh.data.vertices:
    p=mesh.matrix_world@v.co
    ds=sorted((segdist(p,a,b),n) for n,a,b in segments)[:2]
    vals=[math.exp(-d*d/0.42) for d,n in ds];tot=sum(vals) or 1
    for (d,n),w in zip(ds,vals):
        if w/tot>.035:groups[n].add([v.index],w/tot,'REPLACE')
mod=mesh.modifiers.new('Taotie deformation skeleton','ARMATURE');mod.object=arm
mesh.parent=arm
# actions: subtle idle breathing + tail movement; walk-ready skeleton
def action(name,keys):
    bpy.context.view_layer.objects.active=arm;arm.select_set(True)
    bpy.ops.object.mode_set(mode='POSE')
    for bn,frames in keys.items():
        pb=arm.pose.bones.get(bn)
        if not pb:continue
        for frame,rot in frames:
            pb.rotation_mode='XYZ';pb.rotation_euler=rot;pb.keyframe_insert(data_path='rotation_euler',frame=frame,group=bn)
    bpy.ops.object.mode_set(mode='OBJECT')
    act=arm.animation_data.action
    if act:act.name=name
    return act
scene.frame_start=1;scene.frame_end=48
action('Taotie_Idle',{'chest':[(1,(0,0,0)),(12,(.015,0,0)),(24,(0,0,0)),(36,(-.015,0,0)),(48,(0,0,0))],
                      'neck':[(1,(0,0,0)),(24,(.018,0,0)),(48,(0,0,0))],
                      'tail_02':[(1,(0,0,0)),(12,(0,.025,0)),(24,(0,0,0)),(36,(0,-.025,0)),(48,(0,0,0))],
                      'tail_03':[(1,(0,0,0)),(12,(0,-.04,0)),(24,(0,0,0)),(36,(0,.04,0)),(48,(0,0,0))]})
# ensure scene output uses a GPU renderer when opened on the T4 host; preview render remains CPU here
scene.render.engine='CYCLES';scene.cycles.device='GPU';scene.cycles.samples=192
scene.cycles.use_denoising=True
scene.render.resolution_x=2560;scene.render.resolution_y=1920;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.render.image_settings.file_format='PNG'
scene.render.filepath=ROOT+'/Taotie_Cinematic_4K.png'
# camera framing and depth of field off for full-body sharpness
cam=scene.camera
cam.data.lens=62
# Save GPU-ready production scene and rigged game export
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/Taotie_Beast_Production.blend')
bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);mesh.select_set(True)
bpy.context.view_layer.objects.active=arm
bpy.ops.export_scene.gltf(filepath=ROOT+'/Taotie_Beast_Rigged.glb',export_format='GLB',use_selection=True,export_animations=True,export_skins=True,export_apply=False)
# create CPU-safe review render separate from final GPU setup
scene.cycles.device='CPU';scene.cycles.samples=16
scene.render.resolution_percentage=45
scene.render.filepath=ROOT+'/Taotie_Review_Render.png'
bpy.ops.render.render(write_still=True)
# restore production settings and save again
scene.cycles.device='GPU';scene.cycles.samples=192;scene.render.resolution_percentage=100
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/Taotie_Beast_Production.blend')
print('TAOTIE_PRODUCTION_BUILD_OK',len(mesh.data.vertices),len(mesh.data.polygons),len(armdata.bones),list(bpy.data.actions.keys()))