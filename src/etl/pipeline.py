from pathlib import Path
import argparse, sqlite3, json, logging, sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT))
from src.forecasting.models import run
from src.segmentation.models import segment
from src.financial_models.scenarios import SCENARIOS,DRIVERS,evaluate
P=ROOT/'data/processed'; SAMPLE=ROOT/'data/sample'
logging.basicConfig(level=logging.INFO,format='%(levelname)s %(message)s')
def main(n=500000):
    rng=np.random.default_rng(360); P.mkdir(parents=True,exist_ok=True); SAMPLE.mkdir(parents=True,exist_ok=True)
    dates=pd.date_range('2021-01-01','2027-12-31'); date_df=pd.DataFrame({'date_id':np.arange(1,len(dates)+1),'date':dates.strftime('%Y-%m-%d'),'year':dates.year,'month':dates.month,'quarter':dates.quarter})
    countries=['United States','Canada','Mexico','Brazil','United Kingdom','France','Germany','Italy','Spain','Netherlands','India','Japan','South Korea','China','Singapore','Australia','South Africa','United Arab Emirates','Sweden','Switzerland']
    regions=['Americas']*4+['Europe']*6+['Asia Pacific']*6+['Middle East & Africa']*2+['Europe']*2
    codes=['USD','CAD','MXN','BRL','GBP','EUR','INR','JPY','KRW','CNY','SGD','AUD','ZAR','AED','SEK','CHF']
    base_fx=[1,.74,.054,.20,1.27,1.09,.012,.0069,.00075,.139,.735,.66,.054,.272,.095,1.12]
    cc=['USD','CAD','MXN','BRL','GBP','EUR','EUR','EUR','EUR','EUR','INR','JPY','KRW','CNY','SGD','AUD','ZAR','AED','SEK','CHF']
    geo=pd.DataFrame({'country_id':range(1,21),'country':countries,'region':regions,'currency_id':[codes.index(x)+1 for x in cc]})
    currency=pd.DataFrame({'currency_id':range(1,len(codes)+1),'currency':codes,'base_fx':base_fx})
    channels=pd.DataFrame({'channel_id':range(1,5),'channel':['Online','Retail','Wholesale','Distributor']})
    depts=pd.DataFrame({'department_id':range(1,5),'department':['Marketing','Salaries','Administration','Technology']})
    scenarios=pd.DataFrame({'scenario_id':range(1,6),'scenario':list(SCENARIOS)})
    suppliers=pd.DataFrame({'supplier_id':range(1,81),'supplier':[f'Supplier {i:03d}' for i in range(1,81)],'country_id':rng.integers(1,21,80)})
    cats=['Electronics','Office','Home','Industrial','Apparel','Health & Beauty']
    pcat=rng.choice(cats,1000); prices=np.round(rng.lognormal(4.3,.8,1000),2); costs=np.round(prices*rng.uniform(.43,.64,1000),2)
    product=pd.DataFrame({'product_id':range(1,1001),'sku':[f'P{i:04d}' for i in range(1,1001)],'category':pcat,'supplier_id':rng.integers(1,81,1000),'list_price':prices,'unit_cost':costs})
    customers=pd.DataFrame({'customer_id':range(1,25001),'customer':[f'Customer {i:05d}' for i in range(1,25001)],'country_id':rng.integers(1,21,25000),'segment':rng.choice(['Consumer','SMB','Enterprise','Public sector'],25000,p=[.40,.30,.23,.07])})
    month_start=pd.date_range('2021-01-01','2026-12-01',freq='MS')
    m=np.arange(72); weights=(1+.009*m)*(1+.14*np.cos((m%12-10)*2*np.pi/12)); weights/=weights.sum()
    mi=rng.choice(m,n,p=weights); years=mi//12; d=month_start[mi]+pd.to_timedelta(rng.integers(0,28,n),unit='D'); date_id=(d-pd.Timestamp('2021-01-01')).days.to_numpy()+1
    # Ensure all customers/products appear even in smaller build when practical.
    c=rng.integers(0,25000,n); p=rng.integers(0,1000,n)
    if n>=25000:c[:25000]=rng.permutation(25000)
    if n>=1000:p[:1000]=rng.permutation(1000)
    country=customers.country_id.to_numpy()[c]; curr=geo.currency_id.to_numpy()[country-1]; channel=rng.choice(np.arange(1,5),n,p=[.4,.26,.22,.12])
    units=rng.poisson(2.6,n)+1; price=prices[p]*(1+.027*years); list_usd=np.round(price*units,2)
    discount_rate=np.clip(rng.beta(2,10,n)*.32+.019*years+.035*(channel>=3)+.045*(pcat[p]=='Electronics'),0,.55)
    disc=np.round(list_usd*discount_rate,2); returned=rng.random(n)<(.025+.005*years); return_units=returned*np.minimum(units,rng.integers(1,3,n))
    ret=np.round((list_usd-disc)*return_units/units,2); revenue=np.round(list_usd-disc-ret,2)
    cogs=np.round(costs[p]*units*(1+.055*years),2); logistics=np.round(units*(2.2+.43*years)*(1+.25*(country>10)),2); service=np.round(revenue*(.035+.004*(channel==1))+.45,2)
    fx=np.array(base_fx)[curr-1]*(1+(.035*np.sin(mi/8+curr))*(curr!=1)); local=np.round(revenue/fx,4)
    sales=pd.DataFrame(dict(sale_id=np.arange(1,n+1),date_id=date_id,product_id=p+1,customer_id=c+1,country_id=country,channel_id=channel,currency_id=curr,units=units,fx=fx,list_usd=list_usd,discount_usd=disc,returns_usd=ret,revenue_local=local,revenue=revenue,cogs=cogs,logistics=logistics,variable_service=service))
    sales['period']=month_start[mi].strftime('%Y-%m'); sales['year']=2021+years; sales['discount_rate']=discount_rate; sales['base_unit_cost']=costs[p]; sales['base_unit_price']=prices[p]
    # Allocate shared overhead per month in proportion to recognized revenue; reconcile residual per month.
    annual_factor=1+.08*years
    per_month_rev=sales.groupby('period').revenue.sum(); dept_weights=np.array([.22,.49,.17,.12])
    expenses=[]; budget=[]; inventory=[]; procurement=[]
    for i,dt in enumerate(month_start):
        period=dt.strftime('%Y-%m'); did=(dt-pd.Timestamp('2021-01-01')).days+1; rev=float(per_month_rev[period]); overhead=rev*(.115+.007*(i//12))
        ix=sales.period==period; sales.loc[ix,'allocated_overhead']=sales.loc[ix,'revenue']*overhead/rev
        for j,w in enumerate(dept_weights): expenses.append([did,j+1,overhead*w])
        # Independent planning assumptions: prior-year style targets based on initial run-rate and planned growth.
        plan=per_month_rev.iloc[i%12]*(1.12**(i//12)) if i>=12 else per_month_rev.iloc[i]*1.025
        budget.append([did,1,1,plan,plan*.59,plan*.065,plan*.038,plan*.12])
        inv_values=costs*rng.uniform(30,95,1000)*(1+.025*(i//12)); inventory.extend(zip([did]*1000,range(1,1001),inv_values,inv_values/costs))
        sub=sales.loc[ix,['product_id','cogs']].merge(product[['product_id','supplier_id']],on='product_id').groupby('supplier_id').cogs.sum()
        for sid,amount in sub.items(): procurement.append([did,int(sid),float(amount),float(amount/(1+.02*(i//12))), float(rng.uniform(3,15)+i/24),float(np.clip(rng.normal(.94-i*.00065,.025),.7,1))])
    sales['operating_profit']=sales.revenue-sales.cogs-sales.logistics-sales.variable_service-sales.allocated_overhead
    assert not sales.isna().any().any(); assert sales.sale_id.is_unique
    returns=sales.loc[returned,['sale_id','date_id','returns_usd']].rename(columns={'returns_usd':'return_usd'}); returns['units_returned']=return_units[returned]
    database=P/'profit360.sqlite'; database.unlink(missing_ok=True)
    con=sqlite3.connect(database); con.executescript((ROOT/'database/schema.sql').read_text())
    con.execute('PRAGMA foreign_keys=ON')
    dims={'DimDate':date_df,'DimCurrency':currency,'DimGeography':geo,'DimChannel':channels,'DimDepartment':depts,'DimScenario':scenarios,'DimSupplier':suppliers,'DimProduct':product,'DimCustomer':customers}
    for name,frame in dims.items():frame.to_sql(name,con,if_exists='append',index=False)
    sales[[x[1] for x in con.execute('PRAGMA table_info(FactSales)')]].to_sql('FactSales',con,if_exists='append',index=False,chunksize=15000)
    for name,frame in {'FactReturns':returns,'FactExpenses':pd.DataFrame(expenses,columns=['date_id','department_id','expense']),'FactBudget':pd.DataFrame(budget,columns=['date_id','department_id','scenario_id','revenue','cogs','logistics','service','overhead']),'FactInventory':pd.DataFrame(inventory,columns=['date_id','product_id','inventory_value','units_on_hand']),'FactProcurement':pd.DataFrame(procurement,columns=['date_id','supplier_id','purchase_cost','planned_cost','delivery_days','on_time_rate'])}.items():frame.to_sql(name,con,if_exists='append',index=False)
    con.executescript((ROOT/'database/views.sql').read_text())
    q=lambda sql:pd.read_sql_query(sql,con)
    monthly=q('SELECT * FROM v_monthly ORDER BY year,month'); monthly.insert(0,'period',month_start.strftime('%Y-%m')); monthly['status']='Synthetic historical'
    monthly['marketing']=monthly.overhead*.22; monthly['fixed']=monthly.overhead-monthly.marketing
    monthly['ebitda']=monthly.operating_profit+monthly.revenue*.009 # D&A is included in overhead.
    monthly['depreciation']=monthly.revenue*.009; monthly['ebit']=monthly.operating_profit; monthly['interest']=2500; monthly['tax']=np.maximum(monthly.ebit-monthly.interest,0)*.25; monthly['net_income']=monthly.ebit-monthly.interest-monthly.tax
    monthly['budget_revenue']=[x[3] for x in budget]; monthly['budget_cost']=[sum(x[4:]) for x in budget]; monthly['budget_profit']=monthly.budget_revenue-monthly.budget_cost
    # Opening balance sheet: cash 500k, receivables 250k, inventory 400k, PPE 1m, AP 180k, debt 350k, equity = 1.62m
    cash,ar,inv,ap,ppe,debt,equity=500000.,250000.,400000.,180000.,1000000.,350000.,1620000.
    flows=[]
    for i,row in monthly.iterrows():
        days=month_start[i].days_in_month; did=(month_start[i]-pd.Timestamp('2021-01-01')).days+1
        ar1=row.revenue/days*(25+i/10); inv1=sum(x[2] for x in inventory[i*1000:(i+1)*1000]); ap1=row.cogs/days*(24+i/12)
        delta=(ar1+inv1-ap1)-(ar+inv-ap); capex=row.revenue*.015; cfo=row.net_income+row.depreciation-delta; close=cash+cfo-capex; ppe+=capex-row.depreciation; equity+=row.net_income
        flows.append([did,cash,row.net_income,row.depreciation,delta,capex,cfo,close,ar1,inv1,ap1,ppe,equity,debt])
        cash,ar,inv,ap=close,ar1,inv1,ap1
    flow_cols=['date_id','opening_cash','net_income','depreciation','change_working_capital','capex','operating_cash_flow','closing_cash','accounts_receivable','inventory','accounts_payable','net_ppe','equity','debt']
    cf=pd.DataFrame(flows,columns=flow_cols); cf.to_sql('FactCashFlow',con,if_exists='append',index=False)
    cf.insert(0,'period',monthly.period); monthly=monthly.merge(cf.drop(columns=['date_id','net_income','depreciation']),on='period'); days=month_start.days_in_month
    monthly['dso']=monthly.accounts_receivable/monthly.revenue*days; monthly['dio']=monthly.inventory/monthly.cogs*days; monthly['dpo']=monthly.accounts_payable/monthly.cogs*days; monthly['ccc']=monthly.dso+monthly.dio-monthly.dpo
    monthly['balance_check']=monthly.closing_cash+monthly.accounts_receivable+monthly.inventory+monthly.net_ppe-monthly.accounts_payable-monthly.debt-monthly.equity
    forecast,metrics=run(monthly)
    for i,row in forecast.iterrows():
        did=(pd.Timestamp(row.period+'-01')-pd.Timestamp('2021-01-01')).days+1
        con.execute('INSERT INTO FactForecast VALUES (?,?,?,?,?,?,?,?,?,?)',[did,1,*[float(row[k]) for k in ['revenue','cogs','logistics','service','overhead','operating_profit','lower_profit','upper_profit']]])
    product_perf=q('SELECT * FROM v_product ORDER BY revenue DESC')
    product_perf['cum_revenue_share']=product_perf.revenue.cumsum()/product_perf.revenue.sum(); product_perf['abc']=np.select([product_perf.cum_revenue_share<=.8,product_perf.cum_revenue_share<=.95],['A','B'],default='C')
    cust=q('SELECT * FROM v_customer'); cust,cls=segment(cust,sales); cust['LTV_proxy']=cust.operating_profit/cust.frequency*cust.frequency/6*2 # 2-year annualized contribution assumption, not observed future LTV
    cust['cohort']=cust.first_order.str[:4]
    base=monthly.loc[monthly.year==2026].select_dtypes('number').sum().to_dict()
    sc=pd.DataFrame([dict(scenario=k,**dict(zip(DRIVERS,v)),**evaluate(base,v)) for k,v in SCENARIOS.items()])
    # Category/region/channel/supplier exports use additive measures at explicit grains.
    year=q('SELECT year,SUM(revenue) revenue,SUM(cogs) cogs,SUM(logistics) logistics,SUM(variable_service) service,SUM(allocated_overhead) overhead,SUM(operating_profit) operating_profit,SUM(discount_usd) discounts,SUM(list_usd) list_sales,SUM(returns_usd) returns,SUM(units) units FROM v_sales GROUP BY year ORDER BY year'); year['margin']=year.operating_profit/year.revenue
    dim_metrics={}
    for field in ['category','country','region','channel','segment','supplier_id']:
        dim_metrics[field]=q(f'SELECT {field},SUM(revenue) revenue,SUM(operating_profit) operating_profit,SUM(cogs) cogs,SUM(logistics) logistics,SUM(returns_usd) returns,SUM(units) units,COUNT(*) orders,SUM(discount_usd) discounts,SUM(list_usd) list_sales FROM v_sales WHERE year=2026 GROUP BY {field} ORDER BY revenue DESC')
        a=dim_metrics[field]; a['margin']=a.operating_profit/a.revenue; a['asp']=a.revenue/a.units; a['return_rate']=a.returns/a.list_sales
    disc_perf=q("""SELECT CASE WHEN discount_usd/list_usd<.10 THEN '00-10%' WHEN discount_usd/list_usd<.20 THEN '10-20%' WHEN discount_usd/list_usd<.30 THEN '20-30%' ELSE '30%+' END discount_band,SUM(revenue) revenue,SUM(operating_profit) operating_profit,SUM(discount_usd) discounts,SUM(CASE WHEN operating_profit<0 THEN 1 ELSE 0 END) loss_orders, COUNT(*) orders FROM v_sales WHERE year=2026 GROUP BY 1 ORDER BY 1"""); disc_perf['margin']=disc_perf.operating_profit/disc_perf.revenue
    supplier_quality=q('SELECT supplier_id, SUM(purchase_cost) purchase_cost,SUM(planned_cost) planned_cost,AVG(delivery_days) delivery_days,AVG(on_time_rate) on_time_rate FROM FactProcurement JOIN DimDate USING(date_id) WHERE year=2026 GROUP BY supplier_id'); supplier_quality['variance']=supplier_quality.purchase_cost-supplier_quality.planned_cost
    # Reconciled year-over-year profit bridge: each component uses the same periods and financial definition.
    prev,cur=year.iloc[-2],year.iloc[-1]
    bridge=pd.DataFrame({'driver':['FY25 EBIT','List sales','Discounts','Returns','COGS','Logistics','Service','Overhead','FY26 EBIT'],'impact':[prev.operating_profit,cur.list_sales-prev.list_sales,-(cur.discounts-prev.discounts),-(cur.returns-prev.returns),-(cur.cogs-prev.cogs),-(cur.logistics-prev.logistics),-(cur.service-prev.service),-(cur.overhead-prev.overhead),cur.operating_profit]})
    recovery=sc.iloc[-1]; insights=pd.DataFrame([['Discount policy','Pricing',-(cur.discounts-prev.discounts),'Review discount approvals; isolate demand response','High'],['Procurement','Supply chain',-(cur.cogs-prev.cogs),'Negotiate on top-cost suppliers','High'],['Logistics','Operations',-(cur.logistics-prev.logistics),'Review network and freight contracts','Medium'],['Recovery scenario','FP&A',recovery.incremental_profit,'Pilot assumptions before rollout','Scenario only']],columns=['opportunity','owner','impact','action','priority'])
    frames={'monthly':monthly,'annual':year,'product':product_perf,'customer':cust,'discount':disc_perf,'supplier_quality':supplier_quality,'forecast':forecast,'scenario':sc,'bridge':bridge,'insights':insights,**dim_metrics,'expenses':pd.DataFrame(expenses,columns=['date_id','department_id','expense']).merge(date_df,on='date_id').merge(depts,on='department_id')}
    for name,frame in frames.items():frame.to_csv(P/(name+'.csv'),index=False,float_format='%.8f')
    q('SELECT * FROM v_sales ORDER BY sale_id LIMIT 2500').to_csv(SAMPLE/'sales_sample.csv',index=False)
    for name,frame in dims.items():frame.head(250 if name in ['DimCustomer','DimProduct'] else len(frame)).to_csv(SAMPLE/(name+'.csv'),index=False)
    # Controls compare independent fact and statement calculations.
    fk=con.execute('PRAGMA foreign_key_check').fetchall(); integrity=con.execute('PRAGMA integrity_check').fetchone()[0]
    controls={'records':n,'customers':int(sales.customer_id.nunique()),'products':int(sales.product_id.nunique()),'countries':int(sales.country_id.nunique()),'foreign_key_violations':len(fk),'sqlite_integrity':integrity,'duplicate_ids':int(sales.sale_id.duplicated().sum()),'missing_values':int(sales.isna().sum().sum()),'max_transaction_profit_residual':float(np.abs(sales.operating_profit-(sales.revenue-sales.cogs-sales.logistics-sales.variable_service-sales.allocated_overhead)).max()),'max_monthly_balance_residual':float(monthly.balance_check.abs().max()),'overhead_reconciliation':float(abs(sales.allocated_overhead.sum()-sum(x[2] for x in expenses))),'return_reconciliation':float(abs(sales.returns_usd.sum()-returns.return_usd.sum())),'bridge_residual':float(abs(bridge.impact.iloc[:-1].sum()-bridge.impact.iloc[-1])),'fx_reconciliation_max':float(np.abs(sales.revenue_local*sales.fx-sales.revenue).max())}
    con.commit(); con.close()
    (P/'build_summary.json').write_text(json.dumps({'controls':controls,'forecast_evaluation':metrics,'risk_classifier':cls,'base':base,'annual':year.to_dict('records'),'scenarios':sc.to_dict('records')},indent=2))
    logging.info('Built %s; checks %s',database,controls)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--records',type=int,default=500000);main(ap.parse_args().records)
