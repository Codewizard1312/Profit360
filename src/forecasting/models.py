"""Forecast each additive P&L component; compare seasonal naive with trend/calendar Ridge.
Intervals are empirical backtest residual intervals, not guaranteed coverage."""
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error

def run(monthly):
    fields=['revenue','cogs','logistics','service','overhead']
    n=len(monthly); split=n-12
    def features(t):
        t=np.asarray(t)
        return np.column_stack([t/12,np.sin(t*2*np.pi/12),np.cos(t*2*np.pi/12),np.sin(t*4*np.pi/12),np.cos(t*4*np.pi/12)])
    metrics=[]; predictions={}; residuals={}
    for col in fields+['operating_profit']:
        y=monthly[col].to_numpy(); train=y[:split]; actual=y[split:]
        naive=y[split-12:split]; model=Ridge(alpha=0.15).fit(features(np.arange(split)),train)
        pred=model.predict(features(np.arange(split,n)))
        for name,a in [('Seasonal naive',naive),('Ridge trend + seasonality',pred)]:
            metrics.append(dict(metric=col,model=name,MAE=float(mean_absolute_error(actual,a)),RMSE=float(mean_squared_error(actual,a)**.5),WAPE=float(np.abs(actual-a).sum()/np.abs(actual).sum())))
        if col in fields:
            winner=min(metrics[-2:],key=lambda d:d['MAE'])['model']
            predictions[col]=y[-12:] if winner=='Seasonal naive' else Ridge(alpha=.15).fit(features(np.arange(n)),y).predict(features(np.arange(n,n+12)))
            residuals[col]=actual-(naive if winner=='Seasonal naive' else pred)
    result=pd.DataFrame(predictions)
    result['operating_profit']=result.revenue-result[['cogs','logistics','service','overhead']].sum(axis=1)
    error=residuals['revenue']-sum(residuals[k] for k in fields[1:])
    result['lower_profit']=result.operating_profit+np.quantile(error,.1)
    result['upper_profit']=result.operating_profit+np.quantile(error,.9)
    result.insert(0,'period',pd.date_range('2027-01-01',periods=12,freq='MS').strftime('%Y-%m'))
    return result,metrics
