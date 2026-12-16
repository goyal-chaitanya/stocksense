from pathlib import Path
import pandas as pd
import streamlit as st
import numpy as np

st.set_page_config(page_title="StockSense", layout="wide")
st.caption("STOCKSENSE   /   UCI ONLINE RETAIL")
st.title("Weekly demand and replenishment")
df = pd.read_csv(Path(__file__).with_name("predictions.csv"),dtype={"sku":str})
labels = {"ridge":"Ridge","tree":"Decision tree","forest":"Random forest","last":"Prior week",
          "mean4":"4-week mean","median8":"8-week median"}
left,right = st.columns(2)
sku = left.selectbox("Product code",["All products",*df.sku.unique()])
model = right.selectbox("Forecast",list(labels),format_func=labels.get)
if sku != "All products":
    df = df[df.sku==sku]
mae = (df.actual-df[model]).abs().mean()
base = (df.actual-df["last"]).abs().mean()
a,b,c = st.columns(3)
a.metric("Weekly forecasts",len(df))
b.metric("MAE in units per SKU",f"{mae:,.2f}")
c.metric("Prior-week MAE",f"{base:,.2f}")
st.subheader("Weekly units sold vs. predicted")
df["Week starting"] = pd.Timestamp("2010-12-06")+pd.to_timedelta(df.week*7,unit="D")
plot = df.groupby("Week starting")[["actual",model]].sum()
st.line_chart(plot.rename(columns={"actual":"Actual",model:labels[model]}))
st.subheader("Replenishment simulation")
st.caption("Start with zero stock. Orders arrive before the week starts. Surplus carries over, unmet sales are lost. Recorded sales stand in for demand.")
buffer = st.slider("Safety stock per product",0,200,0,5)
rows = []
for key,label in labels.items():
    stock = pd.Series(0.,index=df.sku.unique())
    unmet = excess = short = 0
    for week, part in df.groupby("week"):
        batch = part.set_index("sku")
        order = (np.ceil(batch[key])+buffer-stock).clip(lower=0)
        net = stock+order-batch.actual
        stock = net.clip(lower=0)
        short += (net<0).sum()
        unmet += (-net).clip(lower=0).sum()
        excess += stock.sum()
    rows.append([label,short,int(unmet),round(excess/len(df),1)])
st.dataframe(pd.DataFrame(rows,columns=["Strategy","SKU-weeks short","Units unmet","Mean ending stock per SKU"]),hide_index=True)
st.download_button("Download weekly forecasts",df.to_csv(index=False),"weekly.csv")
