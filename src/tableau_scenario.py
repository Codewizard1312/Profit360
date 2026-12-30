"""Add parameter-dependent calculations and a scenario worksheet to generated XML.
The TWB is structurally inspected, but the XML must be validated in Tableau Desktop."""
from pathlib import Path
import xml.etree.ElementTree as E
import pandas as pd
import json,zipfile
R=Path(__file__).resolve().parents[1];T=R/'tableau';P=R/'data/processed'
root=E.parse(T/'Profit360.twb');w=root.getroot();sources=w.find('datasources');sheets=w.find('worksheets');dash=w.find('dashboards');windows=w.find('windows')
def field(parent,name,typ,role,kind,formula=None):
 c=E.SubElement(parent,'column',{'name':f'[{name}]','datatype':typ,'role':role,'type':kind,'caption':name})
 if formula:E.SubElement(c,'calculation',{'class':'tableau','formula':formula})
 return c
prm=E.SubElement(sources,'datasource',{'name':'Parameters','hasconnection':'false','inline':'true','version':'18.1'})
for name in ['Price Change','Discount Change PP','Volume Change','Procurement Change','Logistics Change','Marketing Change','Fixed Cost Change']:
 c=field(prm,name,'real','measure','quantitative','0');c.set('param-domain-type','range');c.set('value','0');E.SubElement(c,'range',{'min':'-0.5','max':'0.5','granularity':'0.005'})
base=json.loads((P/'build_summary.json').read_text())['base'];fields=['list_sales','discounts','returns','cogs','logistics','service','marketing','fixed','operating_profit']
pd.DataFrame([{'Label':'Selected scenario',**{k:base[k] for k in fields}}]).to_csv(T/'data/scenario_base.csv',index=False)
calc=[
 ('Scenario List Sales','SUM([list_sales])*(1+[Parameters].[Price Change])*(1+[Parameters].[Volume Change])'),
 ('Scenario Discounts','[Scenario List Sales]*MAX(0,MIN(0.95,SUM([discounts])/SUM([list_sales])+[Parameters].[Discount Change PP]))'),
 ('Scenario Returns','([Scenario List Sales]-[Scenario Discounts])*SUM([returns])/(SUM([list_sales])-SUM([discounts]))'),
 ('Scenario Net Revenue','[Scenario List Sales]-[Scenario Discounts]-[Scenario Returns]'),
 ('Scenario COGS','SUM([cogs])*(1+[Parameters].[Procurement Change])*(1+[Parameters].[Volume Change])'),
 ('Scenario Logistics','SUM([logistics])*(1+[Parameters].[Logistics Change])*(1+[Parameters].[Volume Change])'),
 ('Scenario Contribution','[Scenario Net Revenue]-[Scenario COGS]-[Scenario Logistics]-SUM([service])*(1+[Parameters].[Volume Change])'),
 ('Scenario Fixed and Marketing','SUM([marketing])*(1+[Parameters].[Marketing Change])+SUM([fixed])*(1+[Parameters].[Fixed Cost Change])'),
 ('Scenario Operating Profit','[Scenario Contribution]-[Scenario Fixed and Marketing]'),
 ('Scenario Break Even Sales','IF [Scenario Contribution]>0 THEN [Scenario Fixed and Marketing]*[Scenario Net Revenue]/[Scenario Contribution] END'),
 ('Scenario Profit Improvement','[Scenario Operating Profit]-SUM([operating_profit])')]
d=E.SubElement(sources,'datasource',{'caption':'Interactive Scenario Model','name':'textscan.scenarios','inline':'true','version':'18.1'})
c=E.SubElement(d,'connection',{'class':'textscan','directory':'data','filename':'scenario_base.csv','separator':',','header':'yes','charset':'UTF-8'})
re=E.SubElement(c,'relation',{'name':'scenario_base.csv','table':'[scenario_base.csv]','type':'table'});cols=E.SubElement(re,'columns',{'header':'yes','locale':'en_US','separator':','})
for i,k in enumerate(['Label']+fields):E.SubElement(cols,'column',{'datatype':'string' if i==0 else 'real','name':k,'ordinal':str(i)});field(d,k,'string' if i==0 else 'real','dimension' if i==0 else 'measure','nominal' if i==0 else 'quantitative')
for name,f in calc:field(d,name,'real','measure','quantitative',f)
sheet=sheets.findall('worksheet')[47];old=sheet.get('name');new='16.3 Selected scenario operating profit';sheet.set('name',new)
for element in list(dash.iter('zone'))+list(windows.iter('window')):
 if element.get('name')==old:element.set('name',new)
view=sheet.find('table/view');ds=view.find('datasources/datasource');ds.set('name','textscan.scenarios');ds.set('caption','Interactive Scenario Model')
olddep=view.find('datasource-dependencies');view.remove(olddep);dep=E.Element('datasource-dependencies',{'datasource':'textscan.scenarios'})
for column in d.findall('column'):dep.append(E.fromstring(E.tostring(column)))
E.SubElement(dep,'column-instance',{'column':'[Label]','derivation':'None','name':'[none:Label:nk]','pivot':'key','type':'nominal'})
E.SubElement(dep,'column-instance',{'column':'[Scenario Operating Profit]','derivation':'User','name':'[usr:Scenario Operating Profit:qk]','pivot':'key','type':'quantitative'})
view.insert(1,dep);dep=E.Element('datasource-dependencies',{'datasource':'Parameters'});view.insert(2,dep)
for col in prm.findall('column'):dep.append(E.fromstring(E.tostring(col)))
sheet.find('table/rows').text='[textscan.scenarios].[usr:Scenario Operating Profit:qk]';sheet.find('table/cols').text='[textscan.scenarios].[none:Label:nk]'
E.indent(root);root.write(T/'Profit360.twb',encoding='utf-8',xml_declaration=True)
with zipfile.ZipFile(T/'Profit360.twbx','w',zipfile.ZIP_DEFLATED) as z:
 z.write(T/'Profit360.twb','Profit360.twb')
 for p in sorted((T/'data').glob('*.csv')):z.write(p,'data/'+p.name)
with open(R/'docs/tableau_calculations.md','a') as f:
 f.write('\n# Parameter-driven scenario calculations\n\n')
 for n,form in calc:f.write(f'## {n}\n\n```tableau\n{form}\n```\n\n')
(R/'docs/tableau_parameters.md').write_text('# Tableau parameters\n\nSeven numeric range parameters and an FY2026 scenario source are embedded. Worksheet 16.3 references the selected scenario operating profit. In Tableau Desktop, show the parameter controls on worksheet 16.3, then add controls to dashboard 16 and validate the outputs against Excel. XML is structurally checked only; native behavior and parameter rendering remain unverified.\n')
