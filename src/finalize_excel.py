"""Set workbook-level native calculation preferences without touching formulas/tables."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from xml.etree import ElementTree as ET
import re
R=Path(__file__).resolve().parents[1]
for p in (R/'excel').glob('*.xlsx'):
 with ZipFile(p) as z:files={n:z.read(n) for n in z.namelist()}
 s=files['xl/workbook.xml'].decode()
 match=re.search(r'<(?P<prefix>[A-Za-z0-9_]+:)?calcPr\b[^>]*(?:/>|>\s*</(?:[A-Za-z0-9_]+:)?calcPr>)',s)
 if not match:raise ValueError('calcPr not found: '+p.name)
 tag=(match.group('prefix') or '')+'calcPr';s=s[:match.start()]+f'<{tag} calcId="191029" calcMode="autoNoTable" iterate="1" iterateCount="100" iterateDelta="0.001" fullCalcOnLoad="1"/>'+s[match.end():]
 files['xl/workbook.xml']=s.encode()
 ET.fromstring(files['xl/workbook.xml'])
 with ZipFile(p,'w',ZIP_DEFLATED) as z:
  for n,v in files.items():z.writestr(n,v)
 print(p.name,'calculation preferences applied')
