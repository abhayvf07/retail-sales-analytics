"""Rebuild local analytics from the two Rossmann CSVs."""
from pathlib import Path
import sqlite3
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

ROOT = Path(__file__).resolve().parent
KEY = ["Store","Date"]
CATS = ["Store","DayOfWeek","Month","StateHoliday"]
NUM = ["Year","Promo","SchoolHoliday"]
FEATURES = CATS + NUM


def clean(raw):
    for file in ["train.csv","store.csv"]:
        if not (raw/file).is_file():
            raise FileNotFoundError(f"Place {file} in {raw}")
    df = pd.read_csv(raw/"train.csv", dtype={"StateHoliday":str})
    stores = pd.read_csv(raw/"store.csv", usecols=["Store","StoreType","CompetitionDistance"])
    original = len(df)
    ids = sorted(df.Store.dropna().unique())[:50]
    df = df[df.Store.isin(ids)].copy()
    selected = len(df)
    df["Date"] = pd.to_datetime(df.Date, format="%Y-%m-%d")
    df = df.drop_duplicates().sort_values(KEY)
    stores = stores[stores.Store.isin(ids)].drop_duplicates()
    if df.empty or df.duplicated(KEY).any() or stores.Store.duplicated().any():
        raise ValueError("Empty sales or conflicting store/date or store keys")
    if set(stores.Store)!=set(ids) or stores.StoreType.isna().any():
        raise ValueError("Missing store metadata")
    if df.isna().any().any() or (df[["Sales","Customers"]]<0).any().any():
        raise ValueError("Missing sales fields or negative counts")
    if not df[["Open","Promo","SchoolHoliday"]].isin([0,1]).all().all():
        raise ValueError("Invalid binary indicator")
    if not (df.DayOfWeek==df.Date.dt.weekday+1).all():
        raise ValueError("Weekday disagrees with date")
    df["Year"],df["Month"] = df.Date.dt.year,df.Date.dt.month
    audit = (f"Source rows {original:,} | Selected {selected:,} | Exact duplicates removed {selected-len(df):,}\n"
             f"Clean rows {len(df):,} | Stores {len(ids)} | Missing distances retained {stores.CompetitionDistance.isna().sum()}")
    return df,stores,audit


def score(d):
    rows=[]
    for col in ["Prediction","LastWeek"]:
        e=d.Sales-d[col]
        rows.append([col,len(e),e.abs().mean(),np.sqrt((e**2).mean())])
    return pd.DataFrame(rows,columns=["Model","Rows","MAE","RMSE"])


def fit(df,out):
    dates = sorted(df.Date.unique())
    if len(dates)<10:
        raise ValueError("Need at least 10 distinct dates")
    cut=dates[int(.8*len(dates))]
    train=df[df.Date<cut]
    test=df[df.Date>=cut]
    lag=df[KEY+["Sales"]].rename(columns={"Sales":"LastWeek"})
    lag["Date"]=lag.Date+pd.Timedelta(days=7)
    eligible=test.merge(lag,on=KEY,validate="1:1")
    if eligible.empty:
        raise ValueError("No matching prior-week records")
    transform=ColumnTransformer([("category",OneHotEncoder(handle_unknown="ignore"),CATS),
                                 ("numeric","passthrough",NUM)])
    model=make_pipeline(transform,LinearRegression())
    model.fit(train[FEATURES],train.Sales)
    eligible["Prediction"]=np.maximum(0,model.predict(eligible[FEATURES]))
    joblib.dump(model,out/"model.joblib")
    metrics=score(eligible)
    metrics.to_csv(out/"metrics.csv",index=False)
    detail=f"Train through {train.Date.max().date()} ({len(train):,} rows). Test from {cut.date()} ({len(test):,} rows). Excluded without prior week {len(test)-len(eligible):,}."
    return eligible[KEY+["Prediction","LastWeek"]],detail,metrics


def build(root=ROOT):
    out=root/"outputs"
    out.mkdir(exist_ok=True)
    df,stores,audit=clean(root/"data"/"raw")
    temp=out/"build.tmp"
    temp.unlink(missing_ok=True)
    db=sqlite3.connect(temp)
    try:
        df["Date"]=df.Date.dt.strftime("%Y-%m-%d")
        stores.to_sql("stores",db,index=False)
        df.to_sql("sales",db,index=False)
        db.executescript("""
        CREATE UNIQUE INDEX store_key ON stores(Store);
        CREATE UNIQUE INDEX sale_key ON sales(Store, Date);
        CREATE VIEW history AS SELECT * FROM sales JOIN stores USING(Store);
        """)
        h=pd.read_sql_query("SELECT * FROM history ORDER BY Date,Store",db,parse_dates=["Date"])
        pred,detail,metrics=fit(h,out)
        pred["Date"]=pred.Date.dt.strftime("%Y-%m-%d")
        pred.to_sql("predictions",db,index=False)
        db.execute("CREATE UNIQUE INDEX pred_key ON predictions(Store, Date)")
        db.commit()
        for i,sql in enumerate((root/"analysis.sql").read_text().strip().rstrip(";").split(";"),1):
            pd.read_sql_query(sql,db).to_csv(out/f"query_{i:02}.csv",index=False)
    finally:
        db.close()
    stats=h[["Sales","Customers"]]
    stats.describe().T.assign(variance=stats.var()).to_csv(out/"statistics.csv")
    stats.corr().to_csv(out/"correlation.csv")
    sns.set_theme(style="whitegrid")
    fig,ax=plt.subplots(1,2,figsize=(12,4))
    h.groupby(h.Date.dt.to_period("M")).Sales.sum().plot(ax=ax[0],color="#16796f",title="Monthly sales")
    sns.histplot(data=h[h.Open==1],x="Sales",bins=35,ax=ax[1],color="#23488c")
    ax[1].set_title("Open store-days")
    fig.tight_layout()
    fig.savefig(out/"eda.png",dpi=150)
    plt.close(fig)
    report=audit+"\n"+detail+"\n"+metrics.to_string(index=False)
    (out/"run.txt").write_text(report)
    temp.replace(out/"retail.db")
    print(report)


if __name__=="__main__":
    build()
