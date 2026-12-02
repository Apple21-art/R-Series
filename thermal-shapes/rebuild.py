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
 src.write_text((p.parent/'labs/kru/01_num.kru').read_text()+'\n'+(p/'shapes.kru').read_text())
 subprocess.run([str(compiler),'wide-build',str(src),str(exe),'--baseline'],check=True)
 raw=subprocess.check_output([exe]);assert raw==subprocess.check_output([exe]);version=subprocess.check_output([compiler,'version'],text=True).strip();shutil.copy2(exe,p/'shapes-linux-x86_64')
rows=[];summary=[];err=0;v=.001;pi=math.pi;areas=[4*pi*(3*v/(4*pi))**(2/3),6*v**(2/3),6*pi*(v/(2*pi))**(2/3)]
prev={}
for line in raw.decode().splitlines():
 s,c,j,x,y,z=map(int,line.split());x/=1e6;y/=1e6;z/=1e6
 h=5*(1+c%3);a=areas[s];mode=c//3
 if j==61:
  err=max(err,abs(x-a),abs(y-h),abs(z-prev[s,c]));summary.append(dict(shape=s,case=c,area=x,h=y,final=z));continue
 amb=20 if mode==0 else (25 if j<=30 else 15) if mode==1 else (18 if j//10%2==0 else 25)
 temp=40 if j==0 else amb+(prev[s,c]-amb)*math.exp(-h*a*60/2500)
 prev[s,c]=temp;err=max(err,abs(x-temp),abs(y-amb),abs(z-h*v/(20*a)))
 rows.append(dict(shape=s,case=c,minute=j,temp=x,ambient=y,biot=z))
assert len(rows)==1647 and len(summary)==27 and max(r['biot'] for r in rows)<.1 and err<2e-6,err
for name,records in [('samples',rows),('summary',summary)]:
 with (p/(name+'.csv')).open('w') as f:w=csv.DictWriter(f,fieldnames=records[0]);w.writeheader();w.writerows(records)
(p/'native.txt').write_bytes(raw)
data=dict(rows=rows,summary=summary,verification=dict(compiler=version,records=len(rows)+len(summary),max_absolute_error=err,repeatable=True,sha256=hashlib.sha256(raw).hexdigest()))
(p/'results.json').write_text(json.dumps(data,indent=2));print(data['verification']);(p/'index.html').write_text((p/'dashboard.template.html').read_text().replace('__DATA__',json.dumps(data,separators=(',',':'))))
