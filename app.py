from pathlib import Path
import sqlite3
import pandas as pd
import streamlit as st
from main import score

st.set_page_config(page_title="Retail sales",layout="wide")
st.caption("ROSSMANN   /   STORE ANALYTICS")
st.title("Retail sales & prediction")
path=Path(__file__).resolve().parent/"outputs"/"retail.db"
if not path.exists():
    st.info("Add train.csv and store.csv to data/raw, then run python main.py and refresh.")
    st.stop()
db=sqlite3.connect(path)
try:
    data=pd.read_sql_query("SELECT * FROM history LEFT JOIN predictions USING(Store,Date) ORDER BY Date",db,parse_dates=["Date"])
finally:
    db.close()
with st.sidebar:
    st.header("Explore sales")
    stores=st.multiselect("Store",sorted(data.Store.unique().tolist()))
    types=st.multiselect("Store type",sorted(data.StoreType.unique().tolist()))
    promo=st.selectbox("Promotion",["All","Promotional","Non-promotional"])
    low,high=data.Date.min().date(),data.Date.max().date()
    dates=st.date_input("Date range",(low,high),min_value=low,max_value=high)
    st.caption("Empty store selections include all stores.")
if len(dates)!=2:
    st.info("Select an end date.")
    st.stop()
d=data[data.Date.between(*map(pd.Timestamp,dates))]
if stores:
    d=d[d.Store.isin(stores)]
if types:
    d=d[d.StoreType.isin(types)]
if promo!="All":
    d=d[d.Promo==int(promo=="Promotional")]
if d.empty:
    st.warning("No matching store-days. Widen the filters.")
    st.stop()
daily=d.groupby("Date").Sales.sum()
rank=d.groupby("Store").Sales.sum().nlargest(10)
opened=d[d.Open==1]
p=opened.groupby("Promo").Sales.mean()
days=opened.groupby("DayOfWeek").Sales.mean().rename(index=dict(enumerate("Mon Tue Wed Thu Fri Sat Sun".split(),1)))
test=d.dropna(subset=["Prediction","LastWeek"]).copy()
test["Error"]=(test.Sales-test.Prediction).abs()
errors=test.groupby("Store").Error.agg(["mean","size"]).sort_values("mean",ascending=False)
a,b,c,e=st.columns(4)
a.metric("Total sales",f"{d.Sales.sum():,.0f}")
b.metric("Mean per observed date",f"{daily.mean():,.0f}")
c.metric("Stores",d.Store.nunique())
e.metric("Evaluated store-days",f"{len(test):,}")
overview,patterns,models,insights=st.tabs(["Sales overview","Store analysis","Model performance","Business insights"])
with overview:
    st.subheader("Monthly totals")
    st.line_chart(daily.resample("MS").sum(min_count=1),color="#14766e")
    st.caption("Partial months and missing store-days can reduce totals.")
    st.subheader("Top stores by total sales")
    st.dataframe(rank.rename("Sales").to_frame())
with patterns:
    st.subheader("Mean sales per open store-day")
    if opened.empty:
        st.info("No open store-days.")
    else:
        left,right=st.columns(2)
        left.bar_chart(p.rename(index={0:"Regular",1:"Promotional"}),color="#16776d")
        right.bar_chart(days,color="#3557a5",sort=False)
        st.dataframe(opened.groupby("StoreType").Sales.agg(["mean","count"]))
    st.subheader("Public holiday codes and closures")
    st.dataframe(d.groupby("StateHoliday").agg(open_share=("Open","mean"),mean_sales=("Sales","mean"),rows=("Store","size")))
    st.caption("0 indicates no public holiday. Means here include closed days.")
with models:
    if test.empty:
        st.info("No evaluated dates in this selection. Include dates near the end of the dataset.")
    else:
        st.subheader("Held-out sales by date")
        st.line_chart(test.groupby("Date")[["Sales","Prediction","LastWeek"]].sum())
        st.caption("Prediction = linear regression. LastWeek = same store seven calendar days earlier. Errors below are per store-day.")
        st.dataframe(score(test),hide_index=True)
        st.subheader("Store errors · linear regression")
        st.dataframe(errors.rename(columns={"mean":"MAE","size":"Rows"}))
with insights:
    st.write(f"Store {rank.index[0]} leads this selection with {rank.iloc[0]:,.0f} sales. Compare coverage before using totals for staffing.")
    if len(days)>1:
        st.write(f"{days.idxmax()} has the highest mean open-day sales ({days.max():,.0f}). Review staffing against hourly demand before changing shifts.")
    if len(p)==2:
        st.write(f"Mean open-day sales on promotion days differ from regular days by {p[1]-p[0]:+,.0f}. Compare matched stores and weekdays before attributing this to promotions.")
    if not errors.empty:
        st.write(f"Store {errors.index[0]} has the highest linear model MAE ({errors.iloc[0]['mean']:,.1f}). Review closures and unusual trading days before relying on its estimate.")
    st.caption("Findings use the current filters. Sales measure revenue, not unit demand.")
