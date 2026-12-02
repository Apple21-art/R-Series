"""CSV adapter for native Kru measurement statistics. No flight or vehicle model."""
import argparse,csv,decimal,json,math,struct,subprocess,sys,html
from pathlib import Path
P=Path(__file__).resolve().parent
FIELDS=('mean','minimum','maximum','sample_sd','type_a','combined','difference_from_reference')
def fixed(v):
 try:d=decimal.Decimal(str(v))
 except decimal.InvalidOperation:raise ValueError('Invalid numeric value')
 if not d.is_finite() or abs(d)>1000:raise ValueError('Values must be finite and within ±1000')
 if d*10000!=(d*10000).to_integral_value():raise ValueError('At most four decimal places supported')
 return int(d*10000)+100000000

def payload(values,reference,ub):
 if not 2<=len(values)<=1000:raise ValueError('Need 2–1000 independent readings')
 if decimal.Decimal(str(ub))<0:raise ValueError('Type B uncertainty must be nonnegative')
 return struct.pack('<'+'I'*(3+len(values)),len(values),fixed(reference),fixed(ub),*[fixed(x) for x in values])

def native(values,reference,ub,exe=None):
 raw=subprocess.check_output([str(exe or P/'measurements-linux-x86_64')],input=payload(values,reference,ub))
 a=list(map(int,raw.split()))
 if len(a)!=8 or a[0]!=len(values):raise RuntimeError('Invalid native response')
 return dict(n=a[0],**dict(zip(FIELDS,[x/10000 for x in a[1:]])))

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('csv',type=Path);p.add_argument('--reference',required=True);p.add_argument('--type-b',required=True,help='Instrument standard uncertainty, not a tolerance');p.add_argument('--unit',required=True);p.add_argument('--label',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--demo',action='store_true',help='Label input as synthetic demonstration');a=p.parse_args()
 with a.csv.open(newline='',encoding='utf-8-sig') as f:
  reader=csv.DictReader(f)
  if reader.fieldnames!=['reading']:raise ValueError('CSV must have exactly one column: reading')
  vals=[r['reading'] for r in reader]
 out=native(vals,a.reference,a.type_b);out.update(label=a.label,unit=a.unit,reference=float(a.reference),type_b=float(a.type_b),provenance='synthetic demo' if a.demo else 'user-supplied; not independently authenticated',source=a.csv.name,readings=[float(v) for v in vals],export_resolution=0.0001)
 a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='readings'},indent=2))
if __name__=='__main__':main()
