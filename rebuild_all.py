"""Rebuild the educational modules with one shared compiler; compare raw outputs."""
import hashlib,json,subprocess,sys,tarfile,tempfile,zipfile
from pathlib import Path
P=Path(__file__).resolve().parent
JOBS=[('Pressure','labs/tools/build_experiment.py','labs/data/experiment-native.txt'),('Wind statistics','labs/tools/build_statistics.py','labs/data/statistics-native.txt'),('Robust statistics','labs/tools/build_validation.py','labs/data/validation-native.txt'),('Quadrature','new-tests/rebuild.py','new-tests/quadrature-native.txt'),('Classroom experiments','independent-labs/rebuild.py','independent-labs/native.txt'),('Shape thermal','thermal-shapes/rebuild.py','thermal-shapes/native.txt'),('Hydrostatics','hydrostatics/rebuild.py','hydrostatics/native.txt'),('Cooling time integration','cooling-qa/rebuild.py','cooling-qa/native.txt')]
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
 out=[]
 with tempfile.TemporaryDirectory() as tmp:
  t=Path(tmp)
  if len(sys.argv)>1:compiler=Path(sys.argv[1]).resolve()
  else:
   with zipfile.ZipFile(P/'labs/original.zip') as z:
    (t/'compiler.tar.gz').write_bytes(z.read(next(n for n in z.namelist() if n.endswith('Portable-Linux-x86_64.tar.gz'))))
   with tarfile.open(t/'compiler.tar.gz') as a:a.extractall(t,filter='data')
   compiler=t/'Kru-R314/kru'
  version=subprocess.check_output([compiler,'version'],text=True).strip()
  for name,script,raw in JOBS:
   before=digest(P/raw); r=subprocess.run([sys.executable,str(P/script),str(compiler)],cwd=P,capture_output=True,text=True)
   after=digest(P/raw); row=dict(module=name,script=script,raw=raw,records=len((P/raw).read_text().splitlines()),returncode=r.returncode,identical=before==after,sha256=after,log=r.stdout+r.stderr);out.append(row)
   print(name, 'PASS' if r.returncode==0 and before==after else 'FAIL',flush=True)
  (P/'rebuild-report.json').write_text(json.dumps(dict(compiler=version,jobs=out,all_pass=all(r['returncode']==0 and r['identical'] for r in out)),indent=2)+'\n')
 if all(r['returncode']==0 and r['identical'] for r in out) and (P/'build_catalog.py').exists():
  subprocess.run([sys.executable,str(P/'build_catalog.py')],check=True)
 else:
  print('Catalog not regenerated: one or more native checks failed.',file=sys.stderr)
 return 0 if all(r['returncode']==0 and r['identical'] for r in out) else 1
if __name__=='__main__':sys.exit(main())
