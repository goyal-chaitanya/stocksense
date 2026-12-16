"""Forecast next week's units for frequently purchased products."""
from pathlib import Path
import json, zipfile
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.tree import DecisionTreeRegressor
from sklearn.metrics import mean_absolute_error

ROOT = Path(__file__).resolve().parent

def weekly_sales():
    with zipfile.ZipFile(ROOT/'data/retail.zip') as z:
        df = pd.read_excel(z.open('Online Retail.xlsx'),engine='calamine')
    print('Source rows:',len(df))
    df = df[(df.Quantity>0) & (df.UnitPrice>0) & df.StockCode.astype(str).str.match(r'^\d{5}[A-Za-z]*$')].copy()
    df['sku'] = df.StockCode.astype(str)
    df['week'] = (df.InvoiceDate - pd.Timestamp('2010-12-06')).dt.days // 7
    df = df[df.week.between(0,51)]
    top = df.loc[df.week<40,'sku'].value_counts().head(100).index
    return df.groupby(['week','sku']).Quantity.sum().unstack().reindex(index=range(52),columns=top).fillna(0)

def run():
    sales = weekly_sales()
    frames = []
    for week in range(8,52):
        past = sales.iloc[:week]
        frames.append(pd.DataFrame(dict(week=week, actual=sales.iloc[week],
            last=past.iloc[-1], lag2=past.iloc[-2], lag4=past.iloc[-4],
            mean4=past.tail(4).mean(), mean8=past.tail(8).mean(),
            median8=past.tail(8).median(), std8=past.tail(8).std())))
    data = pd.concat(frames)
    train, test = data[data.week<40], data[data.week>=40].copy()
    features = list(data.columns[2:])
    models = {'ridge':Ridge(), 'tree':DecisionTreeRegressor(max_depth=5,random_state=42),
              'forest':RandomForestRegressor(n_estimators=150,min_samples_leaf=10,random_state=42)}
    for name, model in models.items():
        model.fit(train[features],train.actual)
        test[name] = model.predict(test[features]).clip(min=0)
    metrics = {name:mean_absolute_error(test.actual,test[name]) for name in ['last','mean4','median8',*models]}
    metrics['forest_vs_last_pct'] = 100*(1-metrics['forest']/metrics['last'])
    metrics['forecasts'] = len(test)
    metrics["ridge_vs_last_pct"] = 100*(1-metrics["ridge"]/metrics["last"])
    print(metrics)
    test.to_csv(ROOT/'predictions.csv',index_label='sku')
    (ROOT/'metrics.json').write_text(json.dumps(metrics,indent=2))

if __name__=='__main__':
    run()
