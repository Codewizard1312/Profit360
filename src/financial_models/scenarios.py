"""All modeled changes relative to FY2026. Discounts are percentage-point changes."""
import pandas as pd
SCENARIOS = {
'Base Case':[0,0,0,0,0,0,0],
'Optimistic Growth':[.03,-.015,.12,-.02,-.03,.05,.03],
'Recession':[-.03,.03,-.15,.04,.03,-.05,.01],
'Cost Inflation':[.015,0,.01,.12,.15,.03,.07],
'Profit Recovery Strategy':[.04,-.025,.02,-.05,-.08,-.03,-.04]}
DRIVERS=['price','discount_pp','volume','procurement','logistics','marketing','fixed']
def evaluate(base, x):
    p,d,v,c,l,m,f=x
    gross=base['list_sales']*(1+p)*(1+v)
    discounts=gross*max(0,min(.95,base['discounts']/base['list_sales']+d))
    returns=(gross-discounts)*base['returns']/(base['list_sales']-base['discounts'])
    rev=gross-discounts-returns
    goods=base['cogs']*(1+c)*(1+v); ship=base['logistics']*(1+l)*(1+v); service=base['service']*(1+v)
    marketing=base['marketing']*(1+m); fixed=base['fixed']*(1+f)
    contribution=rev-goods-ship-service; gp=rev-goods
    op=contribution-marketing-fixed
    be=(marketing+fixed)/(contribution/rev) if contribution>0 else None
    return dict(revenue=rev,gross_profit=gp,contribution=contribution,operating_profit=op,break_even_sales=be,margin_of_safety=(rev-be)/rev if be is not None else None,incremental_profit=op-base['operating_profit'],estimated_after_tax_incremental_cash=(op-base['operating_profit'])-.25*(max(op,0)-max(base['operating_profit'],0)))
