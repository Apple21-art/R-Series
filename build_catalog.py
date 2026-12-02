"""Assemble an offline catalog of existing datasets; no new scientific predictions."""
from pathlib import Path
import csv,json,hashlib
P=Path(__file__).resolve().parent
LABS=[
 ('Geometry inspection','labs/RocketLab-3D.html','3D inspection and idealized demos; CAD measurements only.','labs/README.md'),
 ('Ideal pressure','labs/ScienceFair.html','Stationary sphere and cylinder analytical pressure benchmarks.','labs/SCIENCE-FAIR.md'),
 ('Synthetic wind','labs/Statistics.html','Eight prescribed wind scenarios; 40 deterministic variants.','labs/SCIENCE-FAIR.md'),
 ('Robust statistics','labs/Validation.html','Quantiles, block means and lag correlation.','labs/SCIENCE-FAIR.md'),
 ('Numerical quadrature','quadrature-dashboard.html','Three integration methods and analytical controls.','PREVIOUS-README.md'),
 ('Classroom physics','independent-labs/index.html','Cooling water, elastic spring and rain-gauge examples.','independent-labs/METHODS.md'),
 ('Shape-dependent cooling','thermal-shapes/index.html','Equal-volume solids with prescribed convection.','thermal-shapes/METHODS.md'),
 ('Hydrostatics','hydrostatics/index.html','Equal-volume solids at prescribed immersion and orientation.','hydrostatics/METHODS.md'),
 ('Measurement evidence','measurements/index.html','Native Kru analysis of independent classroom measurements; synthetic demo explicitly labelled.','measurements/METHODS.md'),
 ('Evidence appendix','evidence/Evidence-Appendix.html','Earlier sampling and reproducibility evidence.','evidence/Research-Report.docx'),
]
# Explicit units and default series prevent accidental mixing across experiments.
D=[]
def add(title,path,x,y,groups=(),units=None,where=None,labels=None,note='',force=None):
 with (P/path).open(newline='') as f: records=list(csv.DictReader(f))
 if where:records=[r for r in records if all(r[k]==str(v) for k,v in where.items())]
 for r in records:
  for k,v in r.items():
   try:r[k]=float(v) if any(c in v.lower() for c in '.e') else int(v)
   except ValueError:pass
   if labels and k in labels:r[k]=labels[k].get(str(r[k]),r[k])
 cols=list(records[0]);D.append(dict(title=title,path=path,rows=records,columns=cols,x=x,y=y,groups=list(groups),units=units or {},note=note,defaults=force or {}))
add('Ideal pressure','labs/data/experiment-pressure.csv','angle_deg','sphere_Cp',units={'angle_deg':'°','sphere_Cp':'dimensionless','cylinder_Cp':'dimensionless'},note='Analytical ideal-fluid prediction; not a drag or flight measurement.')
add('Wind timelines','evidence/wind_samples.csv','time_s','speed_m_s',('scenario','trial_index_0_based'),{'time_s':'s','speed_m_s':'m/s','heading_deg':'°'},note='Synthetic timelines. Heading is undefined in calm conditions; consult heading_defined.',force={'scenario':'Steady','trial_index_0_based':'0'})
add('Wind sampling summary','evidence/sampling.csv','scenario','pooled_mean_m_s',units={k:'m/s' for k in ['pooled_mean_m_s','population_sd_m_s','min_trial_mean_m_s','max_trial_mean_m_s','max_mean_difference_vs_481_m_s']},note='Pooled deterministic variants; not measured weather or confidence intervals.')
add('Midpoint convergence','evidence/convergence.csv','intervals','absolute_error_to_exact',units={'absolute_error_to_exact':'dimensionless'},note='Numerical discrepancy to analytical mean.')
add('Quadrature comparison','new-tests/quadrature.csv','intervals','absolute_error',('specimen','method'),{'absolute_error':'dimensionless'},force={'specimen':'Sphere','method':'Midpoint'},note='Zero in export means below reporting precision.')
for i,title,xu,yu in [(0,'Water cooling','min','°C'),(1,'Spring response','mm','N'),(2,'Rain-gauge accumulation','h','mm')]:
 add(title,'independent-labs/results.csv','x','y',('case',),{'x':xu,'y':yu},where={'lab':i},force={'case':'0'},note='Independent theoretical classroom model; see methods for condition codes.')
shapes={'shape':{'0':'Sphere','1':'Cube','2':'Cylinder'}}
add('Shape cooling timelines','thermal-shapes/samples.csv','minute','temp',('shape','case'),{'minute':'min','temp':'°C','ambient':'°C','biot':'dimensionless'},labels=shapes,force={'shape':'Sphere','case':'0'},note='Prescribed heat-transfer coefficients, not calculated aerodynamic heating.')
add('Shape cooling summary','thermal-shapes/summary.csv','shape','final',('case',),{'area':'m²','h':'W/(m² K)','final':'°C'},labels=shapes,force={'case':'0'},note='Case controls ambient schedule and imposed coefficient; compare like cases.')
add('Hydrostatic immersion','hydrostatics/samples.csv','depth_pct','force_N',('shape','density','intervals'),{'depth_pct':'%','density':'kg/m³','volume_L':'L','force_N':'N','bottom_kPa':'kPa','exact_volume_L':'L','volume_error_L':'L'},labels={'shape':{'0':'Sphere','1':'Level cube','2':'Tilted cube','3':'Vertical cylinder','4':'Horizontal cylinder'}},force={'shape':'Sphere','density':'1000','intervals':'1024'},note='Prescribed static immersion; relative depths differ in absolute height.')
# Export robust-statistics data without recomputing the values.
V=json.loads((P/'labs/data/validation.json').read_text()); rows=[]
for scenario, trials in zip(V['names'],V['rows']):
 for trial,r in enumerate(trials):
  for lag,val in r['lag'].items():rows.append(dict(scenario=scenario,trial=trial,lag_samples=int(lag),correlation='' if val is None else val))
with (P/'evidence/lag-correlation.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
add('Lag correlation','evidence/lag-correlation.csv','lag_samples','correlation',('scenario','trial'),{'correlation':'dimensionless'},force={'scenario':'Periodic gust','trial':'0'},note='Blank correlation means zero variance or undefined, not zero correlation.')
add('Cooling time-step study','cooling-qa/samples.csv','time_min','temperature_C',('scenario','cooling_constant_per_min','method','steps'),{'time_min':'min','temperature_C':'°C','analytic_C':'°C','absolute_error_C':'°C','cooling_constant_per_min':'1/min'},force={'scenario':'Step at 15 min','cooling_constant_per_min':'0.075','method':'Explicit midpoint','steps':'48'},note='Independent warm-water model. Native simulated values; Python evaluates the closed-form reference and errors.')
add('Cooling convergence','cooling-qa/summary.csv','steps','max_error_C',('scenario','cooling_constant_per_min','method'),{'dt_min':'min','final_temperature_C':'°C','final_error_C':'°C','max_error_C':'°C','cooling_constant_per_min':'1/min'},force={'scenario':'Step at 15 min','cooling_constant_per_min':'0.075'},note='Maximum time-sample error for each grid; not physical uncertainty.')
report=json.loads((P/'rebuild-report.json').read_text()); files=[]
for d in D:
 assert (P/d['path']).exists() and d['x'] in d['columns'] and d['y'] in d['columns']
for title,path,note,methods in LABS:
 assert (P/path).exists() and (P/methods).exists(),(path,methods)
MODULES=[('Pressure', 'labs/kru/experiment.kru', 'Pressure distribution and integration for idealized classroom specimens.'), ('Wind statistics', 'labs/kru/statistics.kru', 'Prescribed wind patterns and summary statistics.'), ('Robust statistics', 'labs/kru/validation.kru', 'Quantiles, variation and lag correlation.'), ('Quadrature', 'new-tests/quadrature.kru', 'Compare three numerical methods with known answers.'), ('Classroom experiments', 'independent-labs/experiments.kru', 'Cooling, springs and rainfall examples.'), ('Shape thermal', 'thermal-shapes/shapes.kru', 'Temperature predictions for equal-volume solids.'), ('Hydrostatics', 'hydrostatics/hydro.kru', 'Liquid displacement and buoyancy for classroom solids.'), ('Cooling time integration', 'cooling-qa/cooling.kru', 'Compare time stepping against a known reference.')]
kru=[]
for name,source,description in MODULES:
 j=next(j for j in report["jobs"] if j["module"]==name)
 kru.append(dict(module=name,source=source,description=description,code=(P/source).read_text(),preview="\n".join((P/j["raw"]).read_text().splitlines()[:12]),raw=j["raw"],script=j["script"],records=j["records"],identical=j["identical"],returncode=j["returncode"]))
from site_ui import apply
apply()
data=dict(kru=kru,labs=LABS,datasets=D,report=report,lab_documents=[(P/l[1]).read_text() for l in LABS])
(P/'catalog.json').write_text(json.dumps({k:v for k,v in data.items() if k!='lab_documents'},ensure_ascii=False,separators=(',',':')))
(P/'index.html').write_text((P/'dashboard.template.html').read_text().replace('__CATALOG__',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')))
from verify_manifest import write_manifest
write_manifest(P)
print(f'{len(LABS)} workspaces, {len(D)} datasets, {sum(len(d["rows"]) for d in D)} catalog rows (may include derivative records).')
