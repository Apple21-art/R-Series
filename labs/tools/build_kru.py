"""Build native R314 numerical tables and audit results; Python only packages and checks."""
import json, math, subprocess, tempfile, tarfile, zipfile, struct, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    tmp=Path(tmp)
    if len(sys.argv)>1: compiler=Path(sys.argv[1]).resolve()
    else:
        with zipfile.ZipFile(root/'original.zip') as z:
            name=next(n for n in z.namelist() if n.endswith('Portable-Linux-x86_64.tar.gz'))
            (tmp/'compiler.tar.gz').write_bytes(z.read(name))
        with tarfile.open(tmp/'compiler.tar.gz') as tar: tar.extractall(tmp,filter='data')
        compiler=tmp/'Kru-R314/kru'
    def build(name, modules):
        src=tmp/(name+'.kru'); exe=tmp/name
        src.write_text('\n'.join((root/'kru'/m).read_text() for m in modules))
        subprocess.run([str(compiler),'wide-build',str(src),str(exe),'--baseline'],check=True)
        return exe
    lab=build('lab',['01_num.kru','lab.kru'])
    mesh=build('mesh',['01_num.kru','02_mesh.kru','03_render.kru'])
    raw=subprocess.check_output([lab],text=True)
    (root/'data/kru-native-samples.txt').write_text(raw)
    angles=[]; timeline=[]; paths=[[] for _ in range(4)]
    errors={'angles':0.,'timeline':0.,'streamfunction':0.}
    for line in raw.splitlines():
        kind=line[0]; i,*values=map(int,line[1:].split())
        if kind=='A':
            assert i==len(angles)
            row=[v/1e6 for v in values]; angles.append(row)
            a=math.radians(i); s=math.sin(a); c=math.cos(a)
            ref=[s,c,1-2.25*s*s,c*c,-s*c]
            errors['angles']=max(errors['angles'],max(abs(x-y) for x,y in zip(row,ref)))
        elif kind=='T':
            assert i==len(timeline)
            row=[v/1e6 for v in values]; timeline.append(row)
            t=i/100; ref=[11-7*math.cos(math.pi*t/6),90*math.sin(math.pi*t/6),35*math.sin(math.pi*t/4)]
            errors['timeline']=max(errors['timeline'],max(abs(x-y) for x,y in zip(row,ref)))
        elif kind=='P':
            k,x,y=values; assert k==len(paths[i]); x/=1e6;y/=1e6;paths[i].append([x,y]);r=math.hypot(x,y); assert r>1
            errors['streamfunction']=max(errors['streamfunction'],abs(y*y*(1-r**-3)-[.42,.8,1.25,1.8][i]**2))
        else: raise ValueError(line)
    assert len(angles)==361 and len(timeline)==1201 and all(len(p)==201 for p in paths)
    assert max(errors.values())<1e-5,errors
    assets=json.loads((root/'data/assets.json').read_text())
    audit=[]
    for s in assets['stats']:
        stl=(root/'models'/f"{s['name']}.stl").read_bytes()
        count,*bounds=map(int,subprocess.check_output([mesh],input=struct.pack('<BII',0,1,1)+stl).split())
        spans=[(bounds[i+1]-bounds[i])/1000 for i in (0,2,4)]
        assert count==s['faces']; assert all(abs(a-b)<.002 for a,b in zip(spans,[s['width'],s['depth'],s['length']]))
        audit.append(dict(model=s['name'],triangles=count,bounds_um=bounds,spans_mm=spans))
        s.update(width=spans[0],depth=spans[1],length=spans[2],faces=count)
    assets['kru']={'angles':angles,'timeline':timeline,'paths':paths}
    (root/'data/assets.json').write_text(json.dumps(assets,separators=(',',':')))
    report={'compiler':subprocess.check_output([compiler,'version'],text=True).strip(),'samples':{'angles':len(angles),'timeline':len(timeline),'streamline_points':sum(map(len,paths))},'max_absolute_reference_error':errors,'native_mesh_audit':audit,'fixed_point_scale':1000000}
    (root/'data/kru-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
