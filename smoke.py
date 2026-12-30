"""Temporary synthetic input for software checks only. Never touches real outputs."""
import tempfile,shutil
from pathlib import Path
import pandas as pd
from main import ROOT,build
from verify import check

with tempfile.TemporaryDirectory() as folder:
    root=Path(folder)
    for file in ["analysis.sql","app.py"]:
        shutil.copy(ROOT/file,root)
    raw=root/"data"/"raw"
    raw.mkdir(parents=True)
    rows=[]
    for i in [1,2,3]:
        for n,date in enumerate(pd.date_range("2020-01-01",periods=90)):
            if n==70 and i==2:
                continue
            opened=int(date.weekday()!=6)
            rows.append([i,date.weekday()+1,date,opened*(100*i+n%15),opened*20,opened,n%2,"0",0])
    cols="Store DayOfWeek Date Sales Customers Open Promo StateHoliday SchoolHoliday".split()
    pd.DataFrame(rows+rows[:1],columns=cols).to_csv(raw/"train.csv",index=False)
    pd.DataFrame(dict(Store=[1,2,3],StoreType=["a","b","a"],CompetitionDistance=[12,None,40])).to_csv(raw/"store.csv",index=False)
    print("SYNTHETIC SOFTWARE TEST ONLY")
    build(root)
    check(root)
