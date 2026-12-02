"""Compile Kru statistics, independently audit every sample and aggregate, embed raw-derived results."""
import json, math, subprocess, tempfile, tarfile, zipfile, sys, statistics as st
from pathlib import Path
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t:
    t=Path(t)
    if len(sys.argv)>1: compiler=Path(sys.argv[1]).resolve()
    else:
        with zipfile.ZipFile(root/'original.zip') as z:
            (t/'c.tar.gz').write_bytes(z.read(next(n for n in z.namelist() if n.endswith('Portable-Linux-x86_64.tar.gz'))))
        with tarfile.open(t/'c.tar.gz') as tar: tar.extractall(t,filter='data')
        compiler=t/'Kru-R314/kru'
    src=t/'stats.kru'; src.write_text((root/'kru/01_num.kru').read_text()+'\n'+(root/'kru/statistics.kru').read_text())
    exe=t/'statistics'
    subprocess.run([str(compiler),'wide-build',str(src),str(exe),'--baseline'],check=True)
    raw=subprocess.check_output([exe],text=True)
    import shutil; shutil.copy2(exe,root/'kru/statistics-linux-x86_64')
    (root/'data/statistics-native.txt').write_text(raw)
    version=subprocess.check_output([compiler,'version'],text=True).strip()
names=['Steady','Linear ramp','Periodic gust','Single pulse','Full direction rotation','Multi-frequency variation','Combined variation','Calm']
def ref(c,j,t):
    a=math.pi*t/6;p=j*.71;s=math.sin
    v=[8,2+t,8+5*s(a+p),5+10*max(0,1-abs(t-6)/2),8,9+2*s(7*a+p)+3*s(13*a-2*p)+s(29*a+p),max(0,8+4*s(a+p)+3*s(7*a-p)),0][c]
    h=[0,0,30*s(a+p),0,30*t,40*s(3*a+p)+20*s(11*a),100*s(a+p)+50*s(5*a-p),0][c]
    return v,h
cases=[dict(name=n,trials=[dict(samples=[],summary={}) for _ in range(5)]) for n in names]
err={'samples':0,'summary':0,'circular_resultant':0};summary_count=0;directions=0
for line in raw.splitlines():
    typ=line[0];c,j,k,*vals=map(int,line[1:].split());v=[x/1e6 for x in vals];case=cases[c]
    if typ=='D':
        assert j<5 and k==len(case['trials'][j]['samples']);t=k/20
        err['samples']=max(err['samples'],max(abs(x-y) for x,y in zip(v,[t,*ref(c,j,t)])))
        case['trials'][j]['samples'].append(v)
    elif typ=='S':
        vals0=[ref(c,j0,12*i/(n-1))[0] for j0 in (range(5) if j==5 else [j]) for n in ([241] if j==5 else [k]) for i in range(n)]
        expected=[st.mean(vals0),st.pstdev(vals0),min(vals0),max(vals0),math.sqrt(st.mean(x*x for x in vals0))]
        err['summary']=max(err['summary'],max(abs(x-y) for x,y in zip(v,expected)));summary_count+=1
        if j==5: assert k==1205;case['ensemble']=v
        else:case['trials'][j]['summary'][str(k)]=v
    elif typ=='C':
        rows=[ref(c,j,i/20) for i in range(241)];angles=[math.radians(h) for s,h in rows if s>0];assert k==len(angles)
        resultant=math.hypot(sum(map(math.cos,angles)),sum(map(math.sin,angles)))/k if k else 0
        err['circular_resultant']=max(err['circular_resultant'],abs(resultant-v[0]));directions+=1
        # Exact threshold ties can differ due to finite precision; independently check all non-ties.
        lo=sum(s>10+1e-6 for s,h in rows)/241;hi=sum(s>10-1e-6 for s,h in rows)/241
        assert lo-1e-6<=v[1]<=hi+1e-6
        case['trials'][j]['direction']=[k,*v]
    else:raise ValueError(line)
assert summary_count==168 and directions==40
assert all(len(t['samples'])==241 and len(t['summary'])==4 for c in cases for t in c['trials'])
assert max(err.values())<1e-4,err
report=dict(compiler=version,scenarios=8,trials=40,samples=9640,summary_records=summary_count,direction_records=directions,max_absolute_reference_error=err,fixed_point_scale=1000000,scope='Synthetic environmental inputs only; phase variants are not probabilistic weather forecasts.')
(root/'data/statistics-verification.json').write_text(json.dumps(report,indent=2)+'\n')
(root/'data/statistics.json').write_text(json.dumps(cases,separators=(',',':')))
(root/'Statistics.html').write_text((root/'tools/statistics.template.html').read_text().replace('__CASES__',json.dumps(cases,separators=(',',':'))).replace('__REPORT__',json.dumps(report)))
print(json.dumps(report,indent=2))
