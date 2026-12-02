from pathlib import Path
import csv,json,math,subprocess,tarfile,tempfile,zipfile,hashlib
p=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
 t=Path(tmp)
 import sys
 if len(sys.argv)>1: compiler=Path(sys.argv[1]).resolve()
 else:
  with zipfile.ZipFile(p.parent/'labs/original.zip') as z:
   (t/'compiler.tar.gz').write_bytes(z.read(next(n for n in z.namelist() if n.endswith('Portable-Linux-x86_64.tar.gz'))))
  with tarfile.open(t/'compiler.tar.gz') as a:a.extractall(t,filter='data')
  compiler=t/'Kru-R314/kru'
 src=t/'test.kru';exe=t/'test'
 src.write_text((p.parent/'labs/kru/01_num.kru').read_text()+'\n'+(p/'quadrature.kru').read_text())
 subprocess.run([str(compiler),'wide-build',str(src),str(exe),'--baseline'],check=True)
 raw=subprocess.check_output([exe]); assert raw==subprocess.check_output([exe]); version=subprocess.check_output([compiler,'version'],text=True).strip()
rows=[]; discrepancy=0
for line in raw.decode().splitlines():
 s,m,n,count,v,e=map(int,line.split());v/=1e8;e/=1e8
 exact=[-.5,-1,.2][s]
 x=[(j+.5)/n for j in range(n)] if m==0 else [j/n for j in range(n+1)]
 a=[1]*len(x) if m==0 else ([.5]+[1]*(n-1)+[.5] if m==1 else [1]+[4 if j%2 else 2 for j in range(1,n)]+[1])
 w=[b*(math.sin(math.pi*c) if s==0 else 1) for b,c in zip(a,x)]
 y=[c**4 if s==2 else 1-[2.25,4][s]*math.sin(math.pi*c)**2 for c in x]
 ref=math.fsum(b*c for b,c in zip(w,y))/math.fsum(w)
 discrepancy=max(discrepancy,abs(ref-v),abs(abs(ref-exact)-e));assert count==len(x)
 rows.append(dict(specimen=['Sphere','Cylinder','Polynomial x^4'][s],method=['Midpoint','Trapezoid','Simpson'][m],intervals=n,evaluations=count,kru_value=v,absolute_error=e,reference_same_grid=ref))
assert len(rows)==63 and discrepancy<3e-8
with (p/'quadrature.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
(p/'quadrature-native.txt').write_bytes(raw)
report=dict(compiler=version,records=len(rows),max_absolute_reference_discrepancy=discrepancy,repeatable=True,sha256=hashlib.sha256(raw).hexdigest(),export_resolution=1e-8)
(p/'quadrature.json').write_text(json.dumps({'rows':rows,'verification':report},indent=2));print(report)
