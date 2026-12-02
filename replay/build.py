from pathlib import Path
import json
p=Path(__file__).resolve().parent
data=json.loads((p.parent/"new-tests/quadrature.json").read_text())
(p/"index.html").write_text((p/"template.html").read_text().replace("__DATA__",json.dumps(data,separators=(",",":" )).replace("</","<\\/")))
