import unittest,sqlite3,json,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import pandas as pd
from src.financial_models.scenarios import evaluate,SCENARIOS
R=Path(__file__).resolve().parents[1]; P=R/'data/processed'
class Profit360(unittest.TestCase):
    def test_controls(self):
        d=json.loads((P/'build_summary.json').read_text())['controls']; self.assertEqual(d['sqlite_integrity'],'ok')
        for k in ['duplicate_ids','missing_values','foreign_key_violations']:self.assertEqual(d[k],0)
        for k in ['max_transaction_profit_residual','max_monthly_balance_residual','overhead_reconciliation','return_reconciliation','bridge_residual','fx_reconciliation_max']:self.assertLess(abs(d[k]),.001,k)
    def test_scenario(self):
        d=json.loads((P/'build_summary.json').read_text()); base=d['base']
        self.assertAlmostEqual(evaluate(base,SCENARIOS['Base Case'])['operating_profit'],base['operating_profit'],places=4)
        self.assertGreater(evaluate(base,SCENARIOS['Profit Recovery Strategy'])['operating_profit'],base['operating_profit'])
    def test_history(self):
        a=pd.read_csv(P/'annual.csv');self.assertEqual(len(a),6);self.assertGreater(a.revenue.iloc[-1],a.revenue.iloc[0]);self.assertLess(a.margin.iloc[-1],a.margin.iloc[0])
    def test_forecast(self):
        f=pd.read_csv(P/'forecast.csv');self.assertEqual(len(f),12);self.assertTrue(((f.revenue-f[['cogs','logistics','service','overhead']].sum(axis=1)-f.operating_profit).abs()<.001).all());self.assertTrue((f.lower_profit<=f.upper_profit).all())
    def test_sqlite(self):
        with sqlite3.connect(P/'profit360.sqlite') as c:
            n=c.execute('SELECT COUNT(*) FROM FactSales').fetchone()[0];self.assertGreater(n,0);self.assertEqual(c.execute('PRAGMA foreign_key_check').fetchall(),[])
    def test_tableau_structure(self):
        twb=R/'tableau/Profit360.twb';tree=ET.parse(twb)
        self.assertEqual(len(tree.findall('./dashboards/dashboard')),17);self.assertEqual(len(tree.findall('./worksheets/worksheet')),51)
        actual={w.attrib['name'] for w in tree.findall('./worksheets/worksheet')}; zones=tree.findall('.//zone[@type-v2="viz"]')
        self.assertEqual(len(zones),51);self.assertTrue(all(z.attrib['name'] in actual for z in zones))
        with zipfile.ZipFile(R/'tableau/Profit360.twbx') as z:
            self.assertIsNone(z.testzip());self.assertIn('Profit360.twb',z.namelist())
            for cx in tree.findall('.//connection[@class="textscan"]'):self.assertIn('data/'+cx.attrib['filename'],z.namelist())
    def test_excel_files(self):
        for name,n in [('Profit360_Financial_Model.xlsx',21),('Profit360_Scenario_Model.xlsx',6)]:
            with zipfile.ZipFile(R/'excel'/name) as z:
                self.assertIsNone(z.testzip());xml=ET.fromstring(z.read('xl/workbook.xml'));ns={'a':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'};self.assertEqual(len(xml.findall('.//a:sheet',ns)),n)
                count=0; errors=[]
                for p in z.namelist():
                    if p.startswith('xl/worksheets/sheet') and p.endswith('.xml'):
                        root=ET.fromstring(z.read(p));count+=len(root.findall('.//a:f',ns));errors+=[(p,c.attrib.get('r')) for c in root.findall('.//a:c[@t="e"]',ns)]
                self.assertGreater(count,40);self.assertEqual(errors,[])
if __name__=='__main__':unittest.main()
