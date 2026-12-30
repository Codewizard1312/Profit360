import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.metrics import classification_report

def segment(customers,sales):
    c=customers.copy()
    c['recency']=(pd.Timestamp('2026-12-31')-pd.to_datetime(c.last_order)).dt.days
    for field,ascending in [('recency',False),('frequency',True),('revenue',True)]:
        c[field+'_score']=pd.qcut(c[field].rank(method='first',ascending=ascending),5,labels=False)+1
    c['RFM']=c.recency_score.astype(str)+c.frequency_score.astype(str)+c.revenue_score.astype(str)
    X=StandardScaler().fit_transform(np.log1p(c[['recency','frequency','revenue']]))
    c['cluster']=KMeans(n_clusters=4,random_state=360,n_init=10).fit_predict(X)
    c['anomaly']=IsolationForest(contamination=.02,random_state=360,n_estimators=80).fit_predict(X)==-1
    # Pre-transaction observable predictors only; generated loss label is not a real-world event.
    f=['units','discount_rate','year','base_unit_cost','base_unit_price','channel_id']
    train=sales.year<=2025; test=sales.year==2026
    model=RandomForestClassifier(n_estimators=45,max_depth=9,min_samples_leaf=25,n_jobs=2,random_state=360,class_weight='balanced')
    model.fit(sales.loc[train,f],sales.loc[train,'operating_profit']<0)
    pred=model.predict(sales.loc[test,f])
    return c,classification_report(sales.loc[test,'operating_profit']<0,pred,output_dict=True,zero_division=0)
