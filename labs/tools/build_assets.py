"""Rebuild controlled, static visual comparison meshes; no flight model."""
import base64,csv,hashlib,io,json,pathlib,zipfile
import numpy as np
import trimesh
ROOT=pathlib.Path(__file__).resolve().parents[1]
COLORS={'blunt':[.35,.78,.82,1],'cone':[.95,.64,.31,1],'sharp':[.67,.59,.94,1]}
# Reference join is chosen from the existing mesh above the fins. Nose height
# is copied from the reference geometry, not optimized for performance.
JOIN=675.0

def load(name):
    with zipfile.ZipFile(ROOT/'original.zip') as z:
        return trimesh.load(io.BytesIO(z.read(f'RocketLab/meshes/{name}.stl')),file_type='stl')

def enc(a): return base64.b64encode(np.asarray(a,dtype='<f4').tobytes()).decode()
def payload(m,scale=1):
    return {'p':enc((m.triangles*scale).reshape(-1,3)), 'n':enc(np.repeat(m.face_normals,3,axis=0)), 'e':enc((m.vertices[m.edges_unique]*scale).reshape(-1,3))}

def section_radius(m,z):
    section=m.section(plane_normal=[0,0,1],plane_origin=[0,0,z])
    if section is None: raise ValueError(f'Missing slice at {z}')
    return float(np.median(np.linalg.norm(section.vertices[:,:2],axis=1)))

src={n:load(n) for n in COLORS}
reference=src['blunt']; height=float(reference.bounds[1,2]-JOIN)
body=trimesh.intersections.slice_mesh_plane(reference,[0,0,-1],[0,0,JOIN],cap=False)
body.merge_vertices(); body.remove_unreferenced_vertices()
boundary=body.edges_unique[np.bincount(body.edges_unique_inverse)==1]
ring=np.unique(boundary); ring=ring[np.argsort(np.arctan2(body.vertices[ring,1],body.vertices[ring,0]))]
assert np.allclose(body.vertices[ring,2],JOIN)
assert {tuple(sorted(x)) for x in boundary}=={tuple(sorted((x,y))) for x,y in zip(ring,np.roll(ring,-1))}
ring_xy=body.vertices[ring,:2].copy(); count=len(ring)
# Cluster samples at rounded ends. Every specimen uses exactly the same ring
# connectivity, independent of original tessellation density.
t=np.unique(np.r_[np.linspace(0,1,33),.975,.985,.99,.995,.998,.9995])
assert t[0]==0 and t[-1]==1
body_hash=hashlib.sha256(np.asarray(body.triangles,dtype='<f8').tobytes()).hexdigest()
assets={};stats=[];profiles={};checks={}
for name,color in COLORS.items():
    m=src[name]; source_top=float(m.bounds[1,2]); base=section_radius(m,JOIN)
    r=np.array([1 if f==0 else 0 if f==1 else section_radius(m,JOIN+f*(source_top-JOIN))/base for f in t])
    profiles[name]=[[float(f),float(k)] for f,k in zip(t,r)]
    v=body.vertices.tolist(); faces=body.faces.tolist(); prev=ring
    for f,k in zip(t[1:-1],r[1:-1]):
        nxt=np.arange(len(v),len(v)+count); v.extend(np.c_[ring_xy*k,np.full(count,JOIN+height*f)].tolist())
        for a,b,c,d in zip(prev,np.roll(prev,-1),nxt,np.roll(nxt,-1)):
            faces.extend([[a,b,d],[a,d,c]])
        prev=nxt
    tip=len(v);v.append([0.,0.,JOIN+height]);faces.extend([[a,b,tip] for a,b in zip(prev,np.roll(prev,-1))])
    result=trimesh.Trimesh(vertices=v,faces=faces,process=False)
    assert result.is_watertight and result.is_winding_consistent and result.volume>0
    assert np.array_equal(result.triangles[:len(body.faces)],body.triangles)
    result.export(ROOT/'models'/f'{name}.stl')
    out=result.copy();out.apply_scale(.001);out.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[1,0,0]));out.visual.face_colors=np.tile(np.asarray(color)*255,(len(out.faces),1)).astype('uint8');(ROOT/'models'/f'{name}.glb').write_bytes(out.export(file_type='glb'))
    roundtrip=trimesh.load(ROOT/'models'/f'{name}.stl');assert roundtrip.is_watertight and roundtrip.is_winding_consistent
    glb=trimesh.load(ROOT/'models'/f'{name}.glb',force='mesh');assert len(glb.faces)==len(result.faces) and np.allclose(np.sort(glb.extents),np.sort(result.extents*.001),atol=1e-6)
    stats.append(dict(name=name,length=float(result.extents[2]),width=float(result.extents[0]),depth=float(result.extents[1]),faces=len(result.faces),vertices=len(result.vertices),area=float(result.area/1e6),volume=float(result.volume/1e9),closed=bool(result.is_watertight),winding=bool(result.is_winding_consistent),components=len(result.split(only_watertight=False)),color=color[:3],source_length=float(m.extents[2]),body_faces=len(body.faces)))
    checks[name]={'shared_body_triangle_hash':body_hash,'STL_roundtrip_closed':True,'GLB_triangle_count_matches':True,'GLB_extent_matches':True,'same_body_exact':True}
    assets[name]=payload(result,.001)
assets['sphere']=payload(trimesh.creation.icosphere(subdivisions=4,radius=1));assets['cube']=payload(trimesh.creation.box(extents=[1.3,1.3,1.3]))
assert len({s['length'] for s in stats})==1 and len({s['faces'] for s in stats})==1
metadata={'join_mm':JOIN,'nose_height_mm':height,'shared_body_faces':len(body.faces),'body_sha256':body_hash,'method':'Axisymmetric radial profile sampled from original STL sections, then normalized at shared join and equal visual height.','profiles':profiles}
(ROOT/'data/geometry.json').write_text(json.dumps(stats,indent=2));(ROOT/'data/verification.json').write_text(json.dumps({'method':metadata['method'],'mesh_checks':checks,'no_flight_or_structural_results':True},indent=2));(ROOT/'data/comparison.json').write_text(json.dumps(metadata,indent=2))
with (ROOT/'data/geometry.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=[k for k in stats[0] if k!='color']);w.writeheader();w.writerows([{k:v for k,v in s.items() if k!='color'} for s in stats])
with (ROOT/'data/profiles.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['model','normalized_axial_position','normalized_radius']);w.writerows((n,*row) for n,p in profiles.items() for row in p)
(ROOT/'data/assets.json').write_text(json.dumps({'meshes':assets,'stats':stats,'comparison':metadata},separators=(',',':')))
print(json.dumps(stats,indent=2))
