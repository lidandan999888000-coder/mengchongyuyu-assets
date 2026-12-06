import bpy, math, json, os, sys, time
from mathutils import Vector
OUT = os.environ.get('PET3D_OUT', '/kaggle/working/pet3d_probe')
os.makedirs(OUT, exist_ok=True)

def mat(name, color, rough=0.55, metallic=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*color,1); bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metallic
    return m

def ellipsoid(name, loc, scale, material, rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    if rot: o.rotation_euler=rot
    bpy.ops.object.shade_smooth(); o.data.materials.append(material); return o

def cone(name, loc, radius1, radius2, depth, material, rot=None):
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=radius1, radius2=radius2, depth=depth, location=loc)
    o=bpy.context.object; o.name=name
    if rot: o.rotation_euler=rot
    o.data.materials.append(material); return o

def build_scene():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    orange=mat('Fox • warm amber',(0.92,0.28,0.055),.62); cream=mat('Cream',(1.0,.78,.48),.72); dark=mat('Paws and ears',(.20,.075,.045),.68); white=mat('Eye whites',(1,.96,.84),.25); black=mat('Eyes and nose',(.012,.008,.006),.18); pink=mat('Inner ears',(.95,.25,.23),.6)
    # Body and neck
    ellipsoid('Body',(0,0,1.05),(.62,.95,.58),orange,(math.radians(4),0,0))
    ellipsoid('Chest',(0,-.55,1.12),(.43,.38,.52),cream)
    ellipsoid('Head',(0,-.78,1.88),(.67,.57,.60),orange)
    ellipsoid('Muzzle',(0,-1.25,1.67),(.42,.36,.25),cream)
    ellipsoid('Nose',(0,-1.57,1.73),(.105,.09,.085),black)
    # cheeks and eyes facing toward -Y
    for s in (-1,1):
        ellipsoid('EyeWhite',(s*.28,-1.20,2.02),(.13,.075,.17),white)
        ellipsoid('Eye',(s*.28,-1.265,2.02),(.073,.045,.105),black)
        ellipsoid('EyeSpark',(s*.30,-1.304,2.07),(.027,.018,.035),white)
        ear=cone('PointedEar',(s*.43,-.68,2.48),.24,.025,.68,orange,(math.radians(-10),s*math.radians(12),0))
        ellipsoid('InnerEar',(s*.43,-.83,2.49),(.105,.055,.26),pink,(math.radians(-10),s*math.radians(12),0))
    # four legs and paws
    for x in (-.38,.38):
        for y in (-.58,.60):
            ellipsoid('Leg',(x,y,.48),(.17,.20,.48),orange)
            ellipsoid('Paw',(x,y-.05,.13),(.20,.25,.15),dark)
    # large fluffy tail, raised behind
    tail=ellipsoid('BigTail',(.0,.95,1.40),(.34,.82,.34),orange,(math.radians(-28),0,0))
    ellipsoid('TailTip',(0,1.62,1.76),(.28,.34,.28),cream,(math.radians(-28),0,0))
    # floor
    floor=mat('Warm studio floor',(.16,.20,.24),.82)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-.04)); bpy.context.object.name='Ground'; bpy.context.object.data.materials.append(floor)
    # lighting
    world=bpy.context.scene.world or bpy.data.worlds.new('World'); bpy.context.scene.world=world; world.use_nodes=True; world.node_tree.nodes['Background'].inputs[0].default_value=(.22,.28,.38,1); world.node_tree.nodes['Background'].inputs[1].default_value=.45
    def area(name, loc, power, size, color):
        bpy.ops.object.light_add(type='AREA', location=loc); l=bpy.context.object; l.name=name; l.data.energy=power; l.data.shape='DISK'; l.data.size=size; l.data.color=color; l.rotation_euler=(Vector((0,0,1.2))-l.location).to_track_quat('-Z','Y').to_euler()
    area('Key softbox',( -3,-4,5),650,4,(1,.78,.58)); area('Fill',(4,-2,3),420,3,(.58,.75,1)); area('Rim',(0,3,4),800,2,(1,.45,.20))
    bpy.ops.object.camera_add(location=(3.4,-6.8,3.0)); cam=bpy.context.object; cam.name='PortraitCamera'; cam.rotation_euler=(Vector((0,0,1.25))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=52; bpy.context.scene.camera=cam
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True
    sc.render.resolution_x=640; sc.render.resolution_y=640; sc.render.resolution_percentage=100
    sc.view_settings.view_transform='AgX'; sc.render.image_settings.file_format='PNG'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'fox_studio_probe.blend'))

def render_with_devices():
    sc=bpy.context.scene; prefs=bpy.context.preferences.addons['cycles'].preferences
    report={'blender_version':bpy.app.version_string,'devices':[],'renders':[]}
    for backend in ('OPTIX','CUDA'):
        try:
            prefs.compute_device_type=backend; prefs.get_devices()
            devs=list(prefs.devices)
            if any(d.type in ('GPU','OPTIX','CUDA') for d in devs):
                report['backend']=backend; break
        except Exception as e: report.setdefault('backend_errors',[]).append(f'{backend}: {e}')
    for d in prefs.devices:
        report['devices'].append({'name':d.name,'type':d.type,'use':bool(d.use)})
    gpu=[d for d in prefs.devices if d.type!='CPU']
    if not gpu:
        sc.cycles.device='CPU'; sc.render.filepath=os.path.join(OUT,'fox_CPU_fallback.png'); bpy.ops.render.render(write_still=True); report['renders'].append('fox_CPU_fallback.png')
    else:
        sc.cycles.device='GPU'
        # One render per GPU and one with all GPUs enabled, so each card is tested independently.
        for i,device in enumerate(gpu):
            for d in prefs.devices: d.use=(d==device)
            sc.render.filepath=os.path.join(OUT,f'fox_GPU{i}.png'); t=time.time(); bpy.ops.render.render(write_still=True)
            report['renders'].append({'file':f'fox_GPU{i}.png','device':device.name,'seconds':round(time.time()-t,2)})
        for d in prefs.devices: d.use=(d.type!='CPU')
        sc.render.filepath=os.path.join(OUT,'fox_DUAL_GPU.png'); t=time.time(); bpy.ops.render.render(write_still=True)
        report['renders'].append({'file':'fox_DUAL_GPU.png','device':'all available GPUs','seconds':round(time.time()-t,2)})
    with open(os.path.join(OUT,'gpu_render_report.json'),'w') as f: json.dump(report,f,indent=2)
    print('PET3D_GPU_REPORT='+json.dumps(report))

if __name__=='__main__':
    build_scene(); render_with_devices()
