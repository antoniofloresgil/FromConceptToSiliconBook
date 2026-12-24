"""KLayout: LVS matches by structure, so check that the port names agree too."""
import json
from pathlib import Path
import pya

out = Path(out)
db = pya.LayoutVsSchematic()
db.read(str(out/'lvs.lvsdb'))
pairs = []
for pair in db.xref().each_pin_pair(db.netlist().top_circuit()):
    a, b = pair.first(), pair.second()
    pairs.append([a.name() if a else None, b.name() if b else None])
same = bool(pairs) and all(a and b and a.upper() == b.upper() for a, b in pairs)
(out/'ports.json').write_text(json.dumps({'match': same, 'ports': len(pairs), 'pairs': pairs}, indent=1)+'\n')
