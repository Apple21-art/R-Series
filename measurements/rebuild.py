"""Compile and independently check the general measurement kernel."""
import hashlib,json,math,random,statistics,struct,subprocess,sys,tarfile,tempfile,zipfile,shutil
from pathlib import Path
from analyze import native,payload,FIELDS
P=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
 t=Path(tmp)
 if len(sys.argv)>1: compiler=Path(sys.argv[1]).resolve()
 else:
  with zipfile.ZipFile(P.parent/'labs/original.zip') as z:(t/'compiler.tar.gz').write_bytes(z.read(next(n for n in z.namelist() if n.endswith('Portable-Linux-x86_64.tar.gz'))))
  with tarfile.open(t/'compiler.tar.gz') as a:a.extractall(t,filter='data')
  compiler=t/'Kru-R314/kru'
 src=t/'measurement.kru';exe=t/'measurement';src.write_text((P.parent/'labs/kru/01_num.kru').read_text()+'\n'+(P/'measurements.kru').read_text())
 subprocess.run([compiler,'wide-build',src,exe,'--baseline'],check=True)
 rng=random.Random(4382);cases=[([1,2,3],2,.1),([0,0],0,0),([-1000,1000],0,1000),([5]*1000,5,0),([999.9999,1000],999.9999,.0001)]
 for i in range(100):cases.append(([round(rng.uniform(-1000,1000),4) for _ in range(rng.randrange(2,100))],round(rng.uniform(-1000,1000),4),round(rng.uniform(0,1000),4)))
 maxerr=0;checks=0
 for xs,ref,ub in cases:
  result=native(xs,ref,ub,exe);assert result==native(xs,ref,ub,exe)
  mean=statistics.mean(xs);sd=statistics.stdev(xs);ua=sd/math.sqrt(len(xs));truth=[mean,min(xs),max(xs),sd,ua,math.hypot(ua,ub),mean-ref]
  for k,v in zip(FIELDS,truth):maxerr=max(maxerr,abs(result[k]-v));checks+=1
 assert maxerr<0.000051,maxerr
 bad=[b'',struct.pack('<III',1,100000000,100000000),struct.pack('<III',1001,100000000,100000000),struct.pack('<III',2,100000000,99999999),struct.pack('<III',2,100000000,100000000),struct.pack('<IIIII',2,100000000,100000000,110000001,100000000)]
 bad.append(payload([1,2],0,0)+b'x')
 for b in bad:assert subprocess.run([exe],input=b,capture_output=True).returncode!=0
 demo=native([19.9,20.1,20,20.2,19.8],20,.1,exe)
 shutil.copy2(exe,P/'measurements-linux-x86_64')
 report=dict(cases=len(cases),scalar_checks=checks,invalid_payloads_rejected=len(bad),max_absolute_error=maxerr,repeatable=True,compiler=subprocess.check_output([compiler,'version'],text=True).strip(),demo=demo)
 (P/'verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
