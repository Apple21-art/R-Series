from pathlib import Path
p=Path(__file__).resolve().parents[1]
(p/'RocketLab-3D.html').write_text((p/'tools/workbench.template.html').read_text().replace('__ASSETS__',(p/'data/assets.json').read_text()))
