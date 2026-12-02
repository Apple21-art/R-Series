import base64, json, pathlib, zipfile, io, csv, sys
import numpy as np
import trimesh
root=pathlib.Path(__file__).resolve().parents[1]
archive=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else root/'original.zip'
colors={'blunt':[0.35,0.78,0.82,1],'cone':[0.95,0.64,0.31,1],'sharp':[0.67,0.59,0.94,1]}
def enc(a): return base64.b64encode(np.asarray(a,dtype='<f4').tobytes()).decode()
def payload(m,scale=1):
 t=np.asarray(m.triangles)*scale
 return {'p':enc(t.reshape(-1,3)), 'n':enc(np.repeat(m.face_normals,3,axis=0)), 'e':enc((m.vertices[m.edges_unique]*scale).reshape(-1,3))}
assets={}; stats=[]
with zipfile.ZipFile(archive) as z:
 for name in colors:
  raw=z.read(f'RocketLab/meshes/{name}.stl'); (root/'models'/f'{name}.stl').write_bytes(raw)
  m=trimesh.load(io.BytesIO(raw),file_type='stl'); s={'name':name,'length':float(m.extents[2]),'width':float(m.extents[0]),'depth':float(m.extents[1]),'faces':len(m.faces),'vertices':len(m.vertices),'area':float(m.area/1e6),'volume':float(m.volume/1e9),'closed':bool(m.is_watertight),'winding':bool(m.is_winding_consistent),'components':len(m.split(only_watertight=False)),'color':colors[name][:3]}
  stats.append(s); assets[name]=payload(m,.001)
  # STL mm -> glTF meters. glTF Y up, original Z up.
  out=m.copy(); out.apply_scale(.001); out.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[1,0,0])); out.visual.face_colors=np.tile(np.asarray(colors[name])*255,(len(out.faces),1)).astype('uint8'); (root/'models'/f'{name}.glb').write_bytes(out.export(file_type='glb'))
  if name!='sharp': (root/'models'/f'{name}.step').write_bytes(z.read(f'RocketLab/cad/{name}.step'))
assets['sphere']=payload(trimesh.creation.icosphere(subdivisions=4,radius=1))
assets['cube']=payload(trimesh.creation.box(extents=[1.3,1.3,1.3]))
(root/'data'/'geometry.json').write_text(json.dumps(stats,indent=2))
with (root/'data'/'geometry.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=[k for k in stats[0] if k!='color']); w.writeheader(); w.writerows([{k:v for k,v in s.items() if k!='color'} for s in stats])
(root/'data'/'assets.json').write_text(json.dumps({'meshes':assets,'stats':stats},separators=(',',':')))
print(stats)
