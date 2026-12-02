from pathlib import Path
import tempfile,zipfile,tarfile,subprocess,math,json,csv,shutil,sys
r=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
 t=Path(tmp)
 if len(sys.argv)>1: compiler=Path(sys.argv[1]).resolve()
 else:
  with zipfile.ZipFile(r/'original.zip') as z:
   (t/'c.tar.gz').write_bytes(z.read(next(n for n in z.namelist() if n.endswith('Portable-Linux-x86_64.tar.gz'))))
  with tarfile.open(t/'c.tar.gz') as tar: tar.extractall(t,filter='data')
  compiler=t/'Kru-R314/kru'
 src=t/'experiment.kru';src.write_text((r/'kru/01_num.kru').read_text()+'\n'+(r/'kru/experiment.kru').read_text())
 exe=t/'experiment';subprocess.run([str(compiler),'wide-build',str(src),str(exe),'--baseline'],check=True)
 raw=subprocess.check_output([exe],text=True);assert raw==subprocess.check_output([exe],text=True)
 shutil.copy2(exe,r/'kru/experiment-linux-x86_64'); version=subprocess.check_output([compiler,'version'],text=True).strip()
rows=[[],[]]; quad=[[],[]]; error=0
for line in raw.splitlines():
 typ,s,i,v=line.split();s,i,v=int(s),int(i),int(v)/1e6
 k=[2.25,4][s]
 if typ=='P':
  assert i==len(rows[s]); rows[s].append(v);ref=1-k*math.sin(math.radians(i))**2
 else:
  angles=[math.pi*(j+.5)/i for j in range(i)];w=[math.sin(a) if s==0 else 1 for a in angles];ref=sum(b*(1-k*math.sin(a)**2) for a,b in zip(angles,w))/sum(w);quad[s].append([i,v,abs(v-[-.5,-1][s])])
 error=max(error,abs(v-ref))
assert [len(x) for x in rows]==[181,181] and [len(x) for x in quad]==[7,7] and error<2e-6
assert all(max(abs(x-y) for x,y in zip(a,reversed(a)))<2e-6 for a in rows)
report={'compiler':version,'records':376,'maximum_absolute_reference_error':error,'deterministic':True,'scope':'Ideal stationary sphere and infinite cylinder; no vehicle simulation or real measurements.'}
data={'pressure':rows,'quadrature':quad,'report':report}
(r/'data/experiment.json').write_text(json.dumps(data));(r/'data/experiment-native.txt').write_text(raw)
(r/'data/experiment-verification.json').write_text(json.dumps(report,indent=2))
with (r/'data/experiment-pressure.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['angle_deg','sphere_Cp','cylinder_Cp']);w.writerows((i,rows[0][i],rows[1][i]) for i in range(181))
(r/'ScienceFair.html').write_text((r/'tools/experiment.template.html').read_text().replace('__DATA__',json.dumps(data,separators=(',',':'))))
print(report);print(quad)
