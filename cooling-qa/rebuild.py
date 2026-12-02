"""Native cooling trajectories, independent reference, strict schema and isolation checks."""
import csv, hashlib, itertools, json, math, pathlib, re, shutil, subprocess, sys, tarfile, tempfile, zipfile
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parent
CASES=['Constant','Linear ramp','Step at 15 min']; METHODS=['Euler','Explicit midpoint']; N=[12,24,48,96,192]

def ambient(c,t):return 20 if c==0 else 18+.2*t if c==1 else 25 if t<15 else 15

def exact(c,t,k):
 if c==0:return 20+20*math.exp(-k*t)
 if c==1:return 18+.2*t-.2/k+(22+.2/k)*math.exp(-k*t)
 if t<=15:return 25+15*math.exp(-k*t)
 return 15+(10+15*math.exp(-k*15))*math.exp(-k*(t-15))

def decode(raw):
 expected=iter((c,ki,m,n,j) for c,ki,m,n in itertools.product(range(3),range(3),range(2),N) for j in range(n+1))
 rows=[]; max_diff=0.; y=0.
 for line in raw.decode('ascii').splitlines():
  if not re.fullmatch(r'\d+ \d+ \d+ \d+ \d+ \d+',line):raise ValueError('invalid record syntax')
  c,ki,m,n,j,v=map(int,line.split());key=(c,ki,m,n,j)
  if key!=next(expected,None):raise ValueError(f'out-of-order, duplicate or unexpected row: {key}')
  k=(ki+1)/40;dt=30/n;t=j*dt
  if j==0:y=40.
  else:
   # For the step event, choose the ambient by integer interval index to avoid a floating-point boundary ambiguity.
   def a(time):return (25 if j-1<n//2 else 15) if c==2 else ambient(c,time)
   t0=(j-1)*dt;q=k*(a(t0)-y);rate=q if m==0 else k*(a(t0+dt/2)-(y+dt*q/2));y+=dt*rate
  predicted=v/1e6; ref=exact(c,t,k);err=abs(predicted-ref)
  max_diff=max(max_diff,abs(predicted-y))
  if not 14<=predicted<=40:raise ValueError('out of physical bounds')
  rows.append(dict(scenario=CASES[c],cooling_constant_per_min=k,method=METHODS[m],steps=n,step=j,time_min=t,temperature_C=predicted,analytic_C=ref,absolute_error_C=err))
 if next(expected,None) is not None:raise ValueError('missing records')
 if max_diff>5.1e-7:raise ValueError(f'reference mismatch: {max_diff}')
 return rows,max_diff

def write_csv(name,rows):
 with (P/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)

def main():
 with tempfile.TemporaryDirectory() as td:
  t=pathlib.Path(td)
  if len(sys.argv)>1:compiler=pathlib.Path(sys.argv[1]).resolve()
  else:
   with zipfile.ZipFile(ROOT/'labs/original.zip') as z:(t/'compiler.tar.gz').write_bytes(z.read(next(n for n in z.namelist() if n.endswith('Portable-Linux-x86_64.tar.gz'))))
   with tarfile.open(t/'compiler.tar.gz') as a:a.extractall(t,filter='data')
   compiler=t/'Kru-R314/kru'
  src=t/'cooling.kru';exe=t/'cooling';src.write_text((ROOT/'labs/kru/01_num.kru').read_text()+'\n'+(P/'cooling.kru').read_text())
  subprocess.run([compiler,'wide-build',src,exe,'--baseline'],check=True,timeout=120)
  raw=subprocess.check_output([exe],timeout=30);assert raw==subprocess.check_output([exe],timeout=30)
  rows,err=decode(raw);shutil.copy2(exe,P/'cooling-linux-x86_64');version=subprocess.check_output([compiler,'version'],text=True).strip()
 lines=raw.splitlines(keepends=True);bad=[b'',b''.join(lines[:-1]),lines[0]+raw,raw.replace(lines[0],b'garbled\n',1),b''.join([lines[1],lines[0],*lines[2:]])]
 for b in bad:
  try:decode(b)
  except ValueError:continue
  raise AssertionError('malformed output accepted')
 summaries=[]
 for key,group in itertools.groupby(rows,key=lambda r:(r['scenario'],r['cooling_constant_per_min'],r['method'],r['steps'])):
  g=list(group);last=g[-1];summaries.append(dict(scenario=key[0],cooling_constant_per_min=key[1],method=key[2],steps=key[3],dt_min=30/key[3],final_temperature_C=last['temperature_C'],final_error_C=last['absolute_error_C'],max_error_C=max(r['absolute_error_C'] for r in g)))
 for key,group in itertools.groupby(summaries,key=lambda r:(r['scenario'],r['cooling_constant_per_min'],r['method'])):
  g=list(group);assert all(a['max_error_C']>b['max_error_C'] for a,b in zip(g,g[1:])),key
 write_csv('samples.csv',rows);write_csv('summary.csv',summaries);(P/'native.txt').write_bytes(raw)
 report=dict(compiler=version,records=len(rows),configurations=len(summaries),max_absolute_reference_discrepancy_C=err,repeatable=True,buffer_isolation='native scratch sentinel and independent destination equality checked for every configuration',malformed_streams_rejected=len(bad),sha256=hashlib.sha256(raw).hexdigest())
 (P/'verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
