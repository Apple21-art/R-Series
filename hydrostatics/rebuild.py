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
 src.write_text((p.parent/'labs/kru/01_num.kru').read_text()+'\n'+(p/'hydro.kru').read_text())
 subprocess.run([str(compiler),'wide-build',str(src),str(exe),'--baseline'],check=True)
 raw=subprocess.check_output([exe]);assert raw==subprocess.check_output([exe]);version=subprocess.check_output([compiler,'version'],text=True).strip();shutil.copy2(exe,p/'hydro-linux-x86_64')
V=.001;h=[2*(3*V/(4*math.pi))**(1/3),V**(1/3),math.sqrt(2)*V**(1/3),2*(V/(2*math.pi))**(1/3),2*(V/(2*math.pi))**(1/3)]
def exact(s,u):
 if s==0:return 3*u*u-2*u**3
 if s==2:return 2*u*u if u<=.5 else 1-2*(1-u)**2
 if s==4:
  x=2*u-1;return (math.asin(x)+math.pi/2+x*math.sqrt(max(0,1-x*x)))/math.pi
 return u
def slice_(s,u):
 return [6*u*(1-u),1,4*min(u,1-u),1,8/math.pi*math.sqrt(max(0,u*(1-u)))][s]
rows=[];err={'volume_L':0,'force_N':0,'bottom_kPa':0};seen=set()
for line in raw.decode().splitlines():
 s,d,n,j,v,f,b=map(int,line.split());v/=1e8;f/=1e6;b/=1e6;u=j/20
 assert (s,d,n,j) not in seen;seen.add((s,d,n,j));assert s in range(5) and d in (950,1000,1050) and n in (64,256,1024) and j in range(21)
 m=math.fsum(slice_(s,(i+.5)*u/n) for i in range(n))*u/n;ex=exact(s,u)
 for key,a,e in [('volume_L',v,m),('force_N',f,d*9.81/1000*m),('bottom_kPa',b,d*9.81/1000*h[s]*u)]:err[key]=max(err[key],abs(a-e))
 rows.append(dict(shape=s,density=d,intervals=n,depth_pct=j*5,volume_L=v,force_N=f,bottom_kPa=b,exact_volume_L=ex,volume_error_L=abs(v-ex)))
assert len(rows)==945 and max(err.values())<2e-6,err
for s in range(5):
 for d in (950,1000,1050):
  for n in (64,256,1024):
   r=[a for a in rows if (a['shape'],a['density'],a['intervals'])==(s,d,n)]
   assert all(a['volume_L']<=b['volume_L'] for a,b in zip(r,r[1:])) and r[0]['force_N']==0 and abs(r[-1]['volume_L']-1)<.001
with (p/'samples.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
(p/'native.txt').write_bytes(raw)
verification=dict(compiler=version,records=len(rows),repeatable=True,reference_max_absolute_error=err,sha256=hashlib.sha256(raw).hexdigest())
data=dict(rows=rows,heights=h,verification=verification);(p/'results.json').write_text(json.dumps(data,indent=2));print(verification)
if (p/'dashboard.template.html').exists():(p/'index.html').write_text((p/'dashboard.template.html').read_text().replace('__DATA__',json.dumps(data,separators=(',',':'))))
