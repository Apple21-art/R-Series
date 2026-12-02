"""Native robust statistics, independently checked against Python reference values."""
import math, json, statistics as st, tempfile, subprocess, zipfile, tarfile, shutil, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    if len(sys.argv)>1: compiler=Path(sys.argv[1]).resolve()
    else:
        with zipfile.ZipFile(root/'original.zip') as z:
            (t/'c.tar.gz').write_bytes(z.read(next(n for n in z.namelist() if n.endswith('Portable-Linux-x86_64.tar.gz'))))
        with tarfile.open(t/'c.tar.gz') as tar: tar.extractall(t,filter='data')
        compiler=t/'Kru-R314/kru'
    src=t/'validation.kru'; src.write_text((root/'kru/01_num.kru').read_text()+'\n'+(root/'kru/statistics.kru').read_text().split('fn main()->i32')[0]+'\n'+(root/'kru/validation.kru').read_text())
    exe=t/'validation'; subprocess.run([str(compiler),'wide-build',str(src),str(exe),'--baseline'],check=True)
    raw=subprocess.check_output([exe],text=True); assert raw==subprocess.check_output([exe],text=True),'Non-deterministic native output'
    shutil.copy2(exe,root/'kru/validation-linux-x86_64')
    version=subprocess.check_output([compiler,'version'],text=True).strip()
base=json.loads((root/'data/statistics.json').read_text())
def speed(c,j,t):
    a=math.pi*t/6; p=j*.71; s=math.sin
    return [8,2+t,8+5*s(a+p),5+10*max(0,1-abs(t-6)/2),8,9+2*s(7*a+p)+3*s(13*a-2*p)+s(29*a+p),max(0,8+4*s(a+p)+3*s(7*a-p)),0][c]
ref={(c,j):[speed(c,j,i/20) for i in range(241)] for c in range(8) for j in range(5)}
rows=[[dict(q=None,t=None,lag={},block={}) for j in range(5)] for c in range(8)]
error={k:0 for k in 'QTLB'}; seen=set()
def compare(k,actual,expected):
    assert len(actual)==len(expected)
    error[k]=max(error[k],*(abs(a-b) for a,b in zip(actual,expected)))
for line in raw.splitlines():
    k,c,j,*v=line.split(); c,j=int(c),int(j); v=list(map(int,v)); row=rows[c][j]; x=ref[c,j]
    key=(k,c,j,v[0] if k in 'LB' else None); assert key not in seen; seen.add(key)
    if k=='Q':
        assert len(v)==7; y=sorted(x); med=y[120]; expect=[y[math.ceil(241*p/100)-1] for p in (5,25,50,75,95,99)]+[st.median(abs(z-med) for z in x)]; row['q']=[z/1e6 for z in v]; compare(k,row['q'],expect)
    elif k=='T':
        row['t']=[z/1e6 for z in v]; compare(k,row['t'],[(sum(x)-(x[0]+x[-1])/2)/240,sum(abs(b-a) for a,b in zip(x,x[1:]))])
    elif k=='L':
        lag,valid,r=v; a,b=x[:-lag],x[lag:]; good=(max(a)-min(a)>1e-8 and max(b)-min(b)>1e-8); assert bool(valid)==good
        if good: compare(k,[r/1e6],[st.correlation(a,b)])
        else: assert r==0
        row['lag'][lag]=r/1e6 if valid else None
    elif k=='B':
        block,m=v; a=x[block*40:block*40+41]; row['block'][block]=m/1e6; compare(k,[m/1e6],[(sum(a)-(a[0]+a[-1])/2)/40])
    else: raise ValueError(k)
assert len(seen)==1920
for group in rows:
    for r in group:
        assert r['q'] is not None and r['t'] is not None and sorted(r['lag'])==list(range(1,41)) and sorted(r['block'])==list(range(6))
        assert abs(sum(r['block'].values())/6-r['t'][0])<2e-6
        assert r['q'][:6]==sorted(r['q'][:6]) and r['q'][6]>=0
assert max(error.values())<2e-5,error
report=dict(compiler=version,records=len(seen),repeatable=True,max_absolute_error=error,quantile_method='Nearest rank; native fixed-point values rounded to 1e-6 m/s before sorting',lag_method='Pearson correlation of overlapping shifted sequences; null when variance is zero',scope='Synthetic environmental data only; deterministic trial variants, not confidence intervals or vehicle performance.')
data=dict(names=[c['name'] for c in base],rows=rows,report=report)
(root/'data/validation-native.txt').write_text(raw); (root/'data/validation.json').write_text(json.dumps(data,separators=(',',':'))); (root/'data/validation-verification.json').write_text(json.dumps(report,indent=2)+'\n')
(root/'Validation.html').write_text((root/'tools/validation.template.html').read_text().replace('__DATA__',json.dumps(data,separators=(',',':'))))
print(json.dumps(report,indent=2))
