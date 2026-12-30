import pandas as pd,json
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'data/processed'
data=json.loads((p/'build_summary.json').read_text())
for name in ['monthly','product','customer','category','discount','forecast','insights']:
    d=pd.read_csv(p/(name+'.csv'))
    if name=='customer':d=d.nlargest(100,'revenue')
    if name=='product':d=d.head(100)
    data[name]=json.loads(d.to_json(orient='records'))
(p/'excel_input.json').write_text(json.dumps(data,indent=2))
