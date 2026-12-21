"""Run from Blender in background mode with Node on PATH."""
import bpy
import json
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
def sample(**kwargs):
    data = json.dumps(kwargs)
    src = f"const {{form,reference}}=require('./form.js'); const m={data};process.stdout.write(JSON.stringify(form({{...reference,...m}},m.type||0)));"
    return json.loads(subprocess.check_output(['node', '-e', src], cwd=root))

def coords(parts):
    return [(x/100, -z/100, (174-y)/100) for p in parts for x,y,z in p['vertices']]

base = sample()
faces = []
offset = 0
groups = []
for p in base:
    n = p['n']
    count = len(p['vertices'])
    start = offset
    for row in range(0,count-n,n):
        for i in range(n):
            a = start + row + i
            b = start + row + (i+1)%n
            faces.append((a,a+n,b+n,b))
    faces.extend([tuple(range(start,start+n)),tuple(reversed(range(start+count-n,start+count)))])
    groups.append((p['name'],list(range(start,start+count))))
    offset += count
mesh = bpy.data.meshes.new('Fit mannequin')
mesh.from_pydata(coords(base),[],faces)
mesh.update()
assert not mesh.validate()
body = bpy.data.objects.new('Azaman fit study',mesh)
bpy.context.collection.objects.link(body)
bpy.context.view_layer.objects.active = body
body.select_set(True)
for name,ids in groups:
    body.vertex_groups.new(name=name).add(ids,1,'REPLACE')
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.shade_smooth()
body.shape_key_add(name='Balanced')
def key(name,**params):
    vertices=coords(sample(**params))
    assert len(vertices)==len(mesh.vertices)
    k=body.shape_key_add(name=name,from_mix=False)
    k.data.foreach_set('co',[a for v in vertices for a in v])
for i,name in enumerate(['Broad','Curved','Full'],1):
    key(name,type=i)
for attr,limits in dict(arm=(42,78),shoulder=(30,60),upperArm=(20,57),thigh=(35,88),chest=(70,145),waist=(54,135),hips=(74,150),inseam=(58,98),left=(18,34),right=(18,34),width=(6,15)).items():
    for size in limits:
        key(f'{attr.title()} {size} cm',**{attr:size})
body.active_shape_key_index=0
body['purpose']='Illustrative fit guide. Shape key endpoints are examples, not a sizing chart.'
mat=bpy.data.materials.new('Porcelain')
mat.diffuse_color=(.87,.84,.78,1)
mesh.materials.append(mat)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'mannequin.blend'),compress=True)
print('Verified',len(mesh.vertices),'vertices and',len(mesh.shape_keys.key_blocks),'shape keys')
