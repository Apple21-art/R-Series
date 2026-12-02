from pathlib import Path
import csv,json,math,subprocess,tarfile,tempfile,zipfile,hashlib,shutil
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
 src.write_text((p.parent/'labs/kru/01_num.kru').read_text()+'\n'+(p/'experiments.kru').read_text())
 subprocess.run([str(compiler),'wide-build',str(src),str(exe),'--baseline'],check=True)
 raw=subprocess.check_output([exe]); assert raw==subprocess.check_output([exe]); version=subprocess.check_output([compiler,'version'],text=True).strip(); shutil.copy2(exe,p/'experiments-linux-x86_64')
rows=[]; err=[0.,0.,0.]
for line in raw.decode().splitlines():
 kind,c,j,x,y=map(int,line.split());x/=1e6;y/=1e6
 if kind==0:
  ambient=18+4*(c//3);ref=ambient+(40-ambient)*math.exp(-(1+c%3)/40*j/2); assert x==j/2
 elif kind==1:ref=20*(c+1)*j/1000;assert x==j
 else:
  ref=sum(([2,4 if i<=24 else 0,4 if 12<i<=36 else 0,8 if i%4==0 else 0][c])/4 for i in range(1,j+1));assert x==j/4
 err[kind]=max(err[kind],abs(ref-y));rows.append(dict(lab=kind,case=c,step=j,x=x,y=y))
assert len(rows)==9*61+3*41+4*49 and max(err)<1e-6
assert len({(r['lab'],r['case'],r['step']) for r in rows})==len(rows)
with (p/'results.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
(p/'native.txt').write_bytes(raw)
report=dict(compiler=version,records=len(rows),max_reference_error=err,repeatable=True,sha256=hashlib.sha256(raw).hexdigest(),export_resolution=1e-6,scope='Independent analytical classroom models; synthetic, not measured.')
data={'rows':rows,'verification':report};(p/'results.json').write_text(json.dumps(data,indent=2));print(report)
(p/'index.html').write_text((p/'dashboard.template.html').read_text().replace('__DATA__',json.dumps(data,separators=(',',':'))))
