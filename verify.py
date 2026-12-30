"""Independent checks on the generated database and dashboard."""
from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np
from streamlit.testing.v1 import AppTest

def check(root):
    db=sqlite3.connect(root/"outputs"/"retail.db")
    try:
        sales=pd.read_sql("SELECT * FROM sales",db,parse_dates=["Date"])
        p=pd.read_sql("SELECT * FROM predictions JOIN sales USING(Store,Date)",db,parse_dates=["Date"])
        assert db.execute("SELECT COUNT(*) FROM history").fetchone()[0]==len(sales)
        assert db.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]==len(p)
    finally:
        db.close()
    assert not sales.duplicated(["Store","Date"]).any()
    dates=sorted(sales.Date.unique())
    cut=dates[int(len(dates)*.8)]
    assert p.Date.min()>=cut and (p.Prediction>=0).all()
    lookup=sales.set_index(["Store","Date"]).Sales
    expected=lookup.reindex(pd.MultiIndex.from_arrays([p.Store,p.Date-pd.Timedelta(days=7)]))
    np.testing.assert_allclose(expected,p.LastWeek)
    m=pd.read_csv(root/"outputs"/"metrics.csv").set_index("Model")
    for col in ["Prediction","LastWeek"]:
        e=p.Sales-p[col]
        np.testing.assert_allclose([e.abs().mean(),np.sqrt(e.pow(2).mean())],m.loc[col,["MAE","RMSE"]])
    app=AppTest.from_file(str(root/"app.py"),default_timeout=60).run()
    assert not app.exception and len(app.tabs)==4,app.exception
    app.multiselect[0].set_value([int(sales.Store.min())]).run()
    assert not app.exception and app.metric[2].value=="1"
    app.multiselect[0].set_value([]).run()
    app.date_input[0].set_value((dates[0].date(),dates[2].date())).run()
    assert not app.exception and app.metric[3].value=="0"
    print("PASS | SQLite joins, dates, weekly baseline, metrics, four tabs, store and early-date filters")

if __name__=="__main__":
    check(Path(__file__).resolve().parent)
