"""Publish editable Tableau XML and data-driven preview PNGs.
Native Tableau Desktop is required to validate the XML and interactivity."""
from pathlib import Path
import pandas as pd, numpy as np, json, xml.etree.ElementTree as ET, zipfile, shutil, re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, PercentFormatter
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[1]; P=R/'data/processed'; T=R/'tableau'; A=R/'assets/dashboards'; TH=R/'assets/thumbnails'
def df(n):return pd.read_csv(P/(n+'.csv'))
def select(frame,x,y,top=None,ascending=None):
    z=frame[[x,y]].copy()
    if ascending is not None:z=z.sort_values(y,ascending=ascending)
    if top:z=z.head(top)
    z.columns=['Label','Value']; z.Label=z.Label.astype(str); return z
def chart(title,frame,x,y,kind='bar',unit='usd',n=None,sort=None):
    return dict(title=title,data=select(frame,x,y,n,sort),kind=kind,unit=unit)
def main():
    M=df('monthly'); Y=df('annual'); C=df('category'); G=df('country'); Rg=df('region'); Ch=df('channel'); S=df('segment'); Su=df('supplier_quality'); D=df('discount'); Pr=df('product'); Cu=df('customer'); F=df('forecast'); Sc=df('scenario'); B=df('bridge'); I=df('insights'); Ex=df('expenses'); r=M[M.year==2026]; p=M[M.year==2025]
    rev=r.revenue.sum(); op=r.operating_profit.sum(); margin=op/rev; py=p.operating_profit.sum(); budget=r.budget_profit.sum()
    fmt=lambda x:f'${x/1e6:,.2f}M'; pct=lambda x:f'{x:.1%}'; grow=lambda x,y:pct(x/y-1) if y!=0 else 'n/a'
    costs=pd.DataFrame({'Cost':['COGS','Logistics','Service','Overhead'],'USD':[r.cogs.sum(),r.logistics.sum(),r.service.sum(),r.overhead.sum()]})
    exp=Ex[Ex.year==2026].groupby('department',as_index=False).expense.sum()
    co=Cu.groupby('cohort',as_index=False).agg(revenue=('revenue','sum'),profit=('operating_profit','sum'),customers=('customer_id','size'))
    abc=Pr.groupby('abc',as_index=False).agg(revenue=('revenue','sum'),profit=('operating_profit','sum'))
    segment=Cu.groupby('cluster',as_index=False).agg(profit=('operating_profit','sum'),customers=('customer_id','size'))
    trend=M.copy(); trend['ASP']=M.revenue/M.units; trend['return_rate']=M.returns/M.list_sales; trend['cost_ratio']=1-M.margin; trend['discount_rate']=M.discounts/M.list_sales; trend['profit_variance']=M.operating_profit-M.budget_profit; trend['revenue_variance']=M.revenue-M.budget_revenue
    trend['year_growth']=trend.revenue.pct_change(12); trend['rolling_revenue']=trend.revenue.rolling(12).sum()
    FY=r.copy(); FY['discount_rate']=FY.discounts/FY.list_sales; FY['ASP']=FY.revenue/FY.units
    WC=r.copy()
    bmid=B.iloc[1:-1].copy()
    fore=pd.concat([M.tail(12)[['period','operating_profit']],F[['period','operating_profit']]])
    fore_rev=pd.concat([M.tail(12)[['period','revenue']],F[['period','revenue']]])
    plans=[
    ('Executive Command Centre','FY2026 financial performance and margin erosion',[('Net revenue',fmt(rev)),('Operating profit',fmt(op)),('Operating margin',pct(margin)),('Profit vs budget',fmt(op-budget))],[chart('Revenue over six years',Y,'year','revenue','line'),chart('Operating profit over six years',Y,'year','operating_profit','line'),chart('FY2026 margin by region',Rg,'region','margin','bar','pct',sort=False)]),
    ('Revenue Intelligence','Sales growth, seasonality and price / volume drivers',[('FY26 net revenue',fmt(rev)),('YoY growth',grow(rev,p.revenue.sum())),('Units sold',f'{r.units.sum():,.0f}'),('Average price',f'${rev/r.units.sum():.2f}')],[chart('Monthly revenue',trend,'period','revenue','line'),chart('Average selling price',FY,'period','ASP','line','usd_unit'),chart('Monthly units',FY,'period','units','bar','count')]),
    ('Profitability Intelligence','Gross profit, operating earnings and channel contribution',[('Gross profit',fmt(r.gross_profit.sum())),('Contribution',fmt(r.contribution.sum())),('Operating profit',fmt(op)),('Net income',fmt(r.net_income.sum()))],[chart('Operating profit trend',M,'period','operating_profit','line'),chart('Profit by category',C,'category','operating_profit',sort=True),chart('Profit by channel',Ch,'channel','operating_profit',sort=True)]),
    ('Margin Leakage Analysis','Reconciled FY2025 to FY2026 operating-profit bridge',[('FY25 operating profit',fmt(py)),('FY26 operating profit',fmt(op)),('Change',fmt(op-py)),('Discount change',fmt(-bmid[bmid.driver=='Discounts'].impact.iloc[0]))],[chart('Drivers of annual profit change',bmid,'driver','impact','bar','usd'),chart('Operating margin by year',Y,'year','margin','line','pct'),chart('FY26 cost composition',costs,'Cost','USD','bar')]),
    ('Product Profitability','Portfolio contribution, ABC classification and loss review',[('SKUs',f'{len(Pr):,}'),('Loss-making SKUs',f'{(Pr.operating_profit<0).sum():,}'),('A-class revenue',pct(abc.loc[abc.abc=='A','revenue'].sum()/Pr.revenue.sum())),('FY26 category profit',fmt(C.operating_profit.sum()))],[chart('FY26 product category profit',C,'category','operating_profit',sort=True),chart('Lifetime ABC revenue',abc,'abc','revenue'),chart('Lowest lifetime SKU profit',Pr,'sku','operating_profit',n=10,sort=True)]),
    ('Customer Profitability','Historical cohort value, concentration and RFM segmentation',[('Customers',f'{len(Cu):,}'),('FY26 operating profit',fmt(S.operating_profit.sum())),('Lifetime loss customers',f'{(Cu.operating_profit<0).sum():,}'),('Top 1% revenue share',pct(Cu.nlargest(max(1,len(Cu)//100),'revenue').revenue.sum()/Cu.revenue.sum()))],[chart('FY26 customer segment profit',S,'segment','operating_profit',sort=True),chart('Lifetime customer cohort revenue',co,'cohort','revenue'),chart('RFM cluster counts',segment,'cluster','customers','bar','count')]),
    ('Geographic Intelligence','Country performance using normalized USD amounts',[('Markets',str(len(G))),('FY26 revenue',fmt(rev)),('Best margin country',str(G.nlargest(1,'margin').country.iloc[0])),('Logistics spend',fmt(r.logistics.sum()))],[chart('Revenue by country',G,'country','revenue',n=12,sort=False),chart('Regional operating margin',Rg,'region','margin','bar','pct',sort=True),chart('Lowest country profitability',G,'country','operating_profit',n=8,sort=True)]),
    ('Cost Intelligence','Expense composition, department spend and cost-to-sales ratio',[('Total operating costs',fmt(rev-op)),('COGS',fmt(r.cogs.sum())),('Logistics',fmt(r.logistics.sum())),('Cost / sales',pct((rev-op)/rev))],[chart('FY26 operating costs',costs,'Cost','USD'),chart('Department overhead',exp,'department','expense',sort=True),chart('Monthly cost-to-sales',trend,'period','cost_ratio','line','pct')]),
    ('Pricing Intelligence','Realized unit prices and contribution economics',[('FY26 avg unit price',f'${rev/r.units.sum():.2f}'),('FY26 gross margin',pct(r.gross_profit.sum()/rev)),('Discounts',fmt(r.discounts.sum())),('Elasticity', 'Not causal')],[chart('Realized price over time',trend,'period','ASP','line','usd_unit'),chart('Realized unit price by category',C,'category','asp','bar','usd_unit',sort=True),chart('Category margin',C,'category','margin','bar','pct',sort=True)]),
    ('Discount Optimization','Discount bands, realized margin and loss exposure',[('FY26 discounts',fmt(r.discounts.sum())),('Weighted discount',pct(r.discounts.sum()/r.list_sales.sum())),('Loss orders',f'{D.loss_orders.sum():,.0f}'),('Net revenue',fmt(rev))],[chart('Operating margin by discount band',D,'discount_band','margin','bar','pct'),chart('Loss-making orders by discount band',D,'discount_band','loss_orders','bar','count'),chart('Weighted discount trend',trend,'period','discount_rate','line','pct')]),
    ('Sales Channel Performance','Net revenue, contribution and return exposure',[('Channels',str(len(Ch))),('FY26 sales',fmt(rev)),('Best revenue channel',str(Ch.iloc[0].channel)),('FY26 returns',fmt(r.returns.sum()))],[chart('Channel net revenue',Ch,'channel','revenue',sort=True),chart('Channel operating margin',Ch,'channel','margin','bar','pct',sort=True),chart('Return leakage by channel',Ch,'channel','return_rate','bar','pct',sort=True)]),
    ('Supply Chain Economics','Procurement variances and supplier service performance',[('Suppliers',str(len(Su))),('Procurement cost',fmt(Su.purchase_cost.sum())),('Cost vs plan',fmt(Su.variance.sum())),('Avg on time',pct(Su.on_time_rate.mean()))],[chart('Largest supplier cost variances',Su,'supplier_id','variance',n=12,sort=False),chart('Supplier delivery days (slowest)',Su,'supplier_id','delivery_days','bar','count',n=8,sort=False),chart('On-time rate (lowest)',Su,'supplier_id','on_time_rate','bar','pct',n=8,sort=True)]),
    ('Budget vs Actual','Monthly deviations from planning targets',[('Revenue variance',fmt(rev-r.budget_revenue.sum())),('Profit variance',fmt(op-budget)),('Budget profit',fmt(budget)),('Profit attainment',pct(op/budget))],[chart('Monthly profit variance',trend.tail(12),'period','profit_variance'),chart('FY26 actual revenue',r,'period','revenue','line'),chart('FY26 planned revenue',r,'period','budget_revenue','line')]),
    ('Working Capital Intelligence','Cash conversion cycle using monthly balance and monthly flows',[('Receivables (Dec)',fmt(r.iloc[-1].accounts_receivable)),('Inventory (Dec)',fmt(r.iloc[-1].inventory)),('Payables (Dec)',fmt(r.iloc[-1].accounts_payable)),('CCC (Dec)',f'{r.iloc[-1].ccc:.1f} days')],[chart('Cash conversion cycle',WC,'period','ccc','line','days'),chart('Days sales outstanding',WC,'period','dso','line','days'),chart('Days inventory outstanding',WC,'period','dio','line','days')]),
    ('Financial Forecasting','2027 projections from time-ordered model selection',[('2027 revenue forecast',fmt(F.revenue.sum())),('2027 operating profit',fmt(F.operating_profit.sum())),('Test period','2026'),('Forecast horizon','12 months')],[chart('Operating profit: history + forecast',fore,'period','operating_profit','line'),chart('Revenue: history + forecast',fore_rev,'period','revenue','line'),chart('Forecast lower profit estimate',F,'period','lower_profit','line')]),
    ('What-If Scenario Simulator','Editable Excel case drivers and Tableau parameter design',[('Baseline profit',fmt(op)),('Recovery profit',fmt(Sc.iloc[-1].operating_profit)),('Recovery increment',fmt(Sc.iloc[-1].incremental_profit)),('Cases',str(len(Sc)))],[chart('Operating profit by scenario',Sc,'scenario','operating_profit'),chart('Projected net revenue',Sc,'scenario','revenue'),chart('Break-even sales',Sc,'scenario','break_even_sales')]),
    ('Strategic Decision Centre','Evidence-linked priorities and modeled profit recovery',[('Recovery increment',fmt(Sc.iloc[-1].incremental_profit)),('Current margin',pct(margin)),('Recovery margin',pct(Sc.iloc[-1].operating_profit/Sc.iloc[-1].revenue)),('Opportunities',str(len(I)))],[chart('Cost/discount impacts and recovery',I,'opportunity','impact'),chart('Scenario incremental profit',Sc,'scenario','incremental_profit'),chart('FY26 regional profit',Rg,'region','operating_profit',sort=True)])]
    # Palette and preview screenshots. These are Python-rendered analytic previews, not Tableau screenshots.
    bg='#0A1224'; panel='#142238'; teal='#28C8B2'; red='#F08386'; fg='#E9F0F8'; muted='#A1B2CC'
    def formatval(x,pos=None,unit='usd'):
        if unit=='usd':return f'${x/1e6:.1f}M' if abs(x)>=1e6 else f'${x/1e3:.0f}K'
        if unit=='pct':return f'{x:.1%}'
        if unit=='usd_unit':return f'${x:,.0f}'
        return f'{x:,.0f}'
    def draw(ax,s):
        a=s['data'].dropna(); ax.set_facecolor(panel); ax.set_title(s['title'],loc='left',color=fg,fontsize=12,fontweight='semibold',pad=13)
        vals=a.Value.to_numpy(); xs=np.arange(len(a)); labels=a.Label.tolist()
        if s['kind']=='line':
            ax.plot(xs,vals,color=teal,lw=2.6); step=max(1,int(np.ceil(len(labels)/(8 if ax.get_position().width>.4 else 5)))); tick=np.arange(0,len(labels),step); ax.set_xticks(tick, [labels[i] for i in tick],rotation=15,ha='right'); ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:formatval(x,p,s['unit']))); ax.grid(axis='y',alpha=.16);ax.axhline(0,color=muted,lw=.6) if (min(vals)<0<max(vals)) else None
        else:
            colors=[teal if x>=0 else red for x in vals]
            if len(labels)>4 or max(map(len,labels))>11:
                ax.barh(xs,vals,color=colors,height=.62);ax.set_yticks(xs,labels,fontsize=8.5);ax.invert_yaxis();ax.xaxis.set_major_formatter(FuncFormatter(lambda x,p:formatval(x,p,s['unit'])));ax.grid(axis='x',alpha=.12);ax.axvline(0,color=muted,lw=.6)
            else:
                ax.bar(xs,vals,color=colors,width=.58);ax.set_xticks(xs,labels,rotation=12,ha='right',fontsize=8.5);ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:formatval(x,p,s['unit'])));ax.grid(axis='y',alpha=.12);ax.axhline(0,color=muted,lw=.6)
        ax.tick_params(colors=muted,labelsize=8,length=0);ax.set_axisbelow(True)
        for spine in ax.spines.values():spine.set_visible(False)
    A.mkdir(exist_ok=True,parents=True); (T/'data').mkdir(exist_ok=True,parents=True)
    for idx,(name,subtitle,kpis,charts) in enumerate(plans,1):
        fig=plt.figure(figsize=(16,9),dpi=100,facecolor=bg);fig.text(.04,.949,'PROFIT360',color=teal,fontsize=17,fontweight='bold');fig.text(.95,.949,f'{idx:02d} / 17',color=muted,ha='right',fontsize=11);fig.text(.04,.896,name,color=fg,fontsize=28,fontweight='bold');fig.text(.04,.855,subtitle,color=muted,fontsize=12)
        for i,(k,v) in enumerate(kpis):
            x=.04+i*.235;fig.add_artist(plt.Rectangle((x,.69),.218,.126,color=panel,transform=fig.transFigure));fig.text(x+.014,.779,k,color=muted,fontsize=10);fig.text(x+.014,.724,v,color=fg,fontsize=21,fontweight='bold')
        # Largest evidence panel plus two smaller analyses.
        axes=[fig.add_axes([.11,.15,.47,.46]),fig.add_axes([.70,.403,.24,.205]),fig.add_axes([.70,.12,.24,.205])]
        for ax,s in zip(axes,charts):draw(ax,s)
        fig.text(.04,.035,'SYNTHETIC ENTERPRISE DATA    |    USD normalized    |    DATA-DRIVEN PREVIEW (not a Tableau capture)',color=muted,fontsize=9);fig.savefig(A/f'{idx:02d}_{re.sub(r"[^A-Za-z0-9]+","_",name)}.png',facecolor=bg);plt.close(fig)
    build_tableau(plans)
    make_assets(plans)
    import subprocess,sys
    subprocess.run([sys.executable,str(R/'src/tableau_scenario.py')],check=True)
    (R/'docs/dashboard_catalog.json').write_text(json.dumps([{'number':i+1,'name':x[0],'subtitle':x[1],'charts':[s['title'] for s in x[3]]} for i,x in enumerate(plans)],indent=2))
def build_tableau(plans):
    ns='http://www.tableausoftware.com/xml/user';ET.register_namespace('user',ns)
    W=ET.Element('workbook',{'original-version':'18.1','version':'18.1','source-build':'2024.2.0','source-platform':'win','xml:base':'','xmlns:user':ns})
    ET.SubElement(W,'preferences')
    sources=ET.SubElement(W,'datasources')
    sheets=ET.SubElement(W,'worksheets')
    dashboards=ET.SubElement(W,'dashboards')
    windows=ET.SubElement(W,'windows',{'saved-dpi-scale-factor':'1.0'})
    def field(parent,name,typ,role,kind,caption=None,formula=None):
        attrs={'datatype':typ,'name':f'[{name}]','role':role,'type':kind}
        if caption:attrs['caption']=caption
        c=ET.SubElement(parent,'column',attrs)
        if formula:ET.SubElement(c,'calculation',{'class':'tableau','formula':formula})
        return c
    def source(ds,caption,csv,fields,calcs=[]):
        d=ET.SubElement(sources,'datasource',{'caption':caption,'inline':'true','name':ds,'version':'18.1'})
        c=ET.SubElement(d,'connection',{'class':'textscan','directory':'data','filename':csv,'password':'','server':'','separator':',','header':'yes','charset':'UTF-8'})
        rel=ET.SubElement(c,'relation',{'name':csv,'table':f'[{csv}]','type':'table'})
        col=ET.SubElement(rel,'columns',{'header':'yes','locale':'en_US','separator':','})
        for i,(n,t) in enumerate(fields):ET.SubElement(col,'column',{'datatype':t,'name':n,'ordinal':str(i)})
        for n,t in fields:field(d,n,t,'dimension' if t=='string' else 'measure','nominal' if t=='string' else 'quantitative')
        for n,f in calcs:field(d,n,'real','measure','quantitative',formula=f)
        return d
    for i,(name,sub,kpis,charts) in enumerate(plans,1):
        dash_name=f'{i:02d} {name}'; dashboard=ET.SubElement(dashboards,'dashboard',{'name':dash_name,'enable-sort-zone-taborder':'true'})
        ET.SubElement(dashboard,'style')
        ET.SubElement(dashboard,'size',{'maxheight':'900','maxwidth':'1600','minheight':'900','minwidth':'1600','sizing-mode':'fixed'})
        layout=ET.SubElement(dashboard,'zones'); root=ET.SubElement(layout,'zone',{'h':'100000','w':'100000','x':'0','y':'0','id':'1','type-v2':'layout-basic','param':'horz'})
        def text_zone(txt,x,y,w,h,id,sz=15):
            z=ET.SubElement(root,'zone',{'h':str(h),'w':str(w),'x':str(x),'y':str(y),'id':str(id),'type-v2':'text'})
            f=ET.SubElement(z,'formatted-text');ET.SubElement(f,'run',{'fontname':'Tableau Medium','fontsize':str(sz),'fontcolor':'#12233D'}).text=txt
        text_zone(f'PROFIT360   |   {name}',2500,1500,95000,7500,2,24)
        text_zone('Synthetic enterprise data | USD | '+sub,2500,9000,95000,4500,3,13)
        for k,(label,val) in enumerate(kpis):text_zone(f'{label}\n{val}',2500+k*23750,15000,22500,11500,4+k,16)
        for j,s in enumerate(charts,1):
            ident=f'p{i:02d}_v{j}'; csv=ident+'.csv';s['data'].to_csv(T/'data'/csv,index=False,float_format='%.10f');ds='textscan.'+ident;source(ds,s['title'],csv,[('Label','string'),('Value','real')])
            wsname=f'{i:02d}.{j} {s["title"]}';ws=ET.SubElement(sheets,'worksheet',name=wsname)
            tbl=ET.SubElement(ws,'table');view=ET.SubElement(tbl,'view');dd=ET.SubElement(view,'datasources');ET.SubElement(dd,'datasource',{'caption':s['title'],'name':ds})
            dep=ET.SubElement(view,'datasource-dependencies',datasource=ds);field(dep,'Label','string','dimension','nominal');field(dep,'Value','real','measure','quantitative')
            ET.SubElement(dep,'column-instance',{'column':'[Label]','derivation':'None','name':'[none:Label:nk]','pivot':'key','type':'nominal'})
            ET.SubElement(dep,'column-instance',{'column':'[Value]','derivation':'Sum','name':'[sum:Value:qk]','pivot':'key','type':'quantitative'})
            ET.SubElement(view,'aggregation',value='true')
            style=ET.SubElement(tbl,'style');ET.SubElement(ET.SubElement(style,'style-rule',element='mark'),'format',attr='color',value='#138F87')
            panes=ET.SubElement(tbl,'panes');pane=ET.SubElement(panes,'pane',{'selection-relaxation-option':'selection-relaxation-allow'});ET.SubElement(pane,'view');ET.SubElement(pane,'mark',{'class':'Line' if s['kind']=='line' else 'Bar'})
            ET.SubElement(tbl,'rows').text=f'[{ds}].[sum:Value:qk]';ET.SubElement(tbl,'cols').text=f'[{ds}].[none:Label:nk]'
            # Fixed, non-overlapping chart zones.
            pos=[(2500,29000,57500,65000),(62000,29000,35500,31000),(62000,62500,35500,31500)][j-1]
            x,y,w,h=pos;ET.SubElement(root,'zone',{'h':str(h),'w':str(w),'x':str(x),'y':str(y),'id':str(10+j),'name':wsname,'type-v2':'viz'})
            ET.SubElement(windows,'window',{'class':'worksheet','name':wsname})
        ET.SubElement(windows,'window',{'class':'dashboard','name':dash_name,'maximized':'true'})
    # Detailed sliceable source; no many-to-many joins. Embedded calculations with explicit ratio guards.
    m=df('monthly'); fields=['period','year','month','units','list_sales','discounts','returns','revenue','cogs','logistics','service','overhead','gross_profit','contribution','operating_profit','orders','marketing','fixed','ebitda','depreciation','ebit','interest','tax','net_income','budget_revenue','budget_cost','budget_profit','closing_cash','accounts_receivable','inventory','accounts_payable','dso','dio','dpo','ccc']
    m[fields].to_csv(T/'data/monthly_finance.csv',index=False)
    ft=[(f,'string' if f=='period' else 'real') for f in fields]
    guard=lambda numerator,denom:f'IF SUM([{denom}]) <> 0 THEN SUM([{numerator}]) / SUM([{denom}]) END'
    calc=[('Gross Margin',guard('gross_profit','revenue')),('Operating Margin',guard('operating_profit','revenue')),('Net Margin',guard('net_income','revenue')),('Contribution Margin',guard('contribution','revenue')),('EBITDA Margin',guard('ebitda','revenue')),('Discount Rate',guard('discounts','list_sales')),('Return Rate',guard('returns','list_sales')),('Cost of Sales Ratio',guard('cogs','revenue')),('Freight Ratio',guard('logistics','revenue')),('Service Ratio',guard('service','revenue')),('Overhead Ratio',guard('overhead','revenue')),('Price per Unit',guard('revenue','units')),('Revenue per Order',guard('revenue','orders')),('Profit per Order',guard('operating_profit','orders')),('Tax Rate', 'IF SUM([ebit])-SUM([interest])>0 THEN SUM([tax])/(SUM([ebit])-SUM([interest])) END'),('Revenue Variance','SUM([revenue])-SUM([budget_revenue])'),('Profit Variance','SUM([operating_profit])-SUM([budget_profit])'),('Expense Variance','SUM([cogs])+SUM([logistics])+SUM([service])+SUM([overhead])-SUM([budget_cost])'),('Revenue Attainment',guard('revenue','budget_revenue')),('Profit Attainment',guard('operating_profit','budget_profit')),('Revenue Fixed Year','{ FIXED [year] : SUM([revenue]) }'),('Profit Fixed Year','{ FIXED [year] : SUM([operating_profit]) }'),('Revenue Include Month','{ INCLUDE [month] : SUM([revenue]) }'),('Revenue Exclude Month','{ EXCLUDE [month] : SUM([revenue]) }'),('Revenue Rank','RANK(SUM([revenue]))'),('Profit Rank','RANK(SUM([operating_profit]))'),('Running Revenue','RUNNING_SUM(SUM([revenue]))'),('Running Profit','RUNNING_SUM(SUM([operating_profit]))'),('Rolling 3M Revenue','WINDOW_AVG(SUM([revenue]),-2,0)'),('Rolling 12M Revenue','WINDOW_SUM(SUM([revenue]),-11,0)'),('Rolling 3M Profit','WINDOW_AVG(SUM([operating_profit]),-2,0)'),('Rolling 12M Profit','WINDOW_SUM(SUM([operating_profit]),-11,0)'),('MoM Revenue Growth','IF LOOKUP(SUM([revenue]),-1)<>0 THEN SUM([revenue])/LOOKUP(SUM([revenue]),-1)-1 END'),('YoY Revenue Growth','IF LOOKUP(SUM([revenue]),-12)<>0 THEN SUM([revenue])/LOOKUP(SUM([revenue]),-12)-1 END'),('YoY Profit Growth','IF LOOKUP(SUM([operating_profit]),-12)<>0 THEN SUM([operating_profit])/LOOKUP(SUM([operating_profit]),-12)-1 END'),('Revenue Share','SUM([revenue])/TOTAL(SUM([revenue]))'),('Profit Share','IF TOTAL(SUM([operating_profit]))<>0 THEN SUM([operating_profit])/TOTAL(SUM([operating_profit])) END'),('Break-even Sales','IF SUM([contribution])>0 THEN SUM([overhead])*SUM([revenue])/SUM([contribution]) END'),('Break-even Units','IF SUM([contribution])>0 THEN SUM([overhead])*SUM([units])/SUM([contribution]) END'),('Margin of Safety','IF SUM([revenue])>0 AND SUM([contribution])>0 THEN 1-SUM([overhead])/SUM([contribution]) END'),('Cash Conversion Cycle','AVG([dso])+AVG([dio])-AVG([dpo])'),('Rolling Margin','IF WINDOW_SUM(SUM([revenue]),-11,0)<>0 THEN WINDOW_SUM(SUM([operating_profit]),-11,0)/WINDOW_SUM(SUM([revenue]),-11,0) END'),('Net Working Capital','SUM([accounts_receivable])+SUM([inventory])-SUM([accounts_payable])'),('List to Net Reconciliation','SUM([list_sales])-SUM([discounts])-SUM([returns])-SUM([revenue])'),('Operating Profit Reconciliation','SUM([revenue])-SUM([cogs])-SUM([logistics])-SUM([service])-SUM([overhead])-SUM([operating_profit])'),('Gross Profit Reconciliation','SUM([revenue])-SUM([cogs])-SUM([gross_profit])'),('FY CAGR','IF LOOKUP(SUM([revenue]),-5)>0 THEN (SUM([revenue])/LOOKUP(SUM([revenue]),-5))^(1/5)-1 END')]
    for col,caption in [('revenue','Revenue'),('cogs','COGS'),('logistics','Logistics'),('service','Service'),('overhead','Overhead'),('units','Units'),('gross_profit','Gross Profit'),('contribution','Contribution'),('operating_profit','Operating Profit'),('net_income','Net Income'),('discounts','Discounts'),('returns','Returns'),('orders','Orders'),('ebitda','EBITDA')]:
        calc.append((caption+' YoY Change',f'SUM([{col}])-LOOKUP(SUM([{col}]),-12)'))
    source('textscan.finance','Monthly Finance (synthetic)','monthly_finance.csv',ft,calc)
    with open(R/'docs/tableau_calculations.md','w') as f:
        f.write('# Tableau calculated fields\n\nMonthly Finance datasource. Table calculations require chronological period addressing (CAGR: annual addressing). Stocks apply to one period only. LOD fields require dimension-aware display. Native syntax and rendering not run in Tableau.\n\n')
        for name,formula in calc:f.write(f'## {name}\n\n```tableau\n{formula}\n```\n\n')
    ET.indent(W); ET.ElementTree(W).write(T/'Profit360.twb',encoding='utf-8',xml_declaration=True)
    with zipfile.ZipFile(T/'Profit360.twbx','w',zipfile.ZIP_DEFLATED) as z:
        z.write(T/'Profit360.twb','Profit360.twb')
        for p in sorted((T/'data').glob('*.csv')):z.write(p,'data/'+p.name)
def make_assets(plans):
    images=sorted(A.glob('*.png')); TH.mkdir(exist_ok=True,parents=True)
    bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; reg='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    def font(size,b=False):return ImageFont.truetype(bold if b else reg,size)
    cover=Image.new('RGB',(1920,1080),'#091525'); d=ImageDraw.Draw(cover);d.rectangle((0,0,1920,14),fill='#28C8B2')
    d.text((78,110),'PROFIT360',font=font(88,True),fill='#F1F6FF');d.text((84,231),'Enterprise Profitability &',font=font(40),fill='#B8CADF');d.text((84,287),'Decision Intelligence',font=font(40),fill='#B8CADF')
    d.text((84,440),'17 analytics views',font=font(36,True),fill='#28C8B2');d.text((84,500),'Financial modelling  /  Forecasting',font=font(26),fill='#E1E9F4')
    d.text((84,805),'TABLEAU     EXCEL     SQL     PYTHON',font=font(27,True),fill='#9EB0C8')
    d.text((84,866),'Synthetic enterprise case study',font=font(23),fill='#9EB0C8')
    for i,idx in enumerate([0,3,14]):
        im=Image.open(images[idx]).convert('RGB');im.thumbnail((1030,580)); x=820+i*30;y=108+i*174
        d.rounded_rectangle((x-8,y-8,x+im.width+8,y+im.height+8),radius=18,fill='#263E52');cover.paste(im,(x,y))
    cover.save(TH/'Profit360_LinkedIn_Thumbnail.png');cover.save(TH/'Profit360_GitHub_Cover.png')
    coll=Image.new('RGB',(1920,1080),'#091525');drawc=ImageDraw.Draw(coll);drawc.text((40,24),'PROFIT360  |  Analytical previews',font=font(36,True),fill='#E9F0F8')
    for i,idx in enumerate([0,1,3,6,12,16]):
        im=Image.open(images[idx]);im.thumbnail((610,345));coll.paste(im,(25+(i%3)*632,100+(i//3)*385))
    drawc.text((40,1013),'Data-driven previews of synthetic financial data. Native Tableau rendering not verified.',font=font(22),fill='#A1B2CC')
    coll.save(TH/'Profit360_Dashboard_Collage.png')
if __name__=='__main__':main()
