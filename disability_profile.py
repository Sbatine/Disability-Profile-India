#!/usr/bin/env python3
"""Summarise the supplied India Census 2011 C-21 disability workbook.
Usage: python disability_profile.py DDW-0000C-21.xlsx --out results
Requires: pandas, openpyxl, matplotlib
C-21 contains disability, age, sex and marital status, not education/work fields.
"""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("workbook")
    ap.add_argument("--out",default="results")
    a=ap.parse_args(); out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    raw=pd.read_excel(a.workbook,header=None,sheet_name=0)
    df=raw.iloc[6:].copy()
    df.columns=["table","state_code","district_code","area","residence","disability","age"]+[f"c{i}" for i in range(7,28)]
    for c in ("c7","c8","c9"): df[c]=pd.to_numeric(df[c],errors="coerce")
    df["state_code"]=df["state_code"].astype(str).str.replace(r"\\.0$","",regex=True).str.zfill(2)
    types=df[(df.state_code=="00")&(df.residence=="Total")&(df.age=="Total")&(df.disability!="Total")][["disability","c7","c8","c9"]].copy()
    types.columns=["disability_type","persons","males","females"]
    types=types.sort_values("persons",ascending=False); types.to_csv(out/"india_disability_types.csv",index=False)
    states=df[(df.state_code!="00")&(df.residence=="Total")&(df.disability=="Total")&(df.age=="Total")][["area","c7","c8","c9"]].copy()
    states.columns=["state","disabled_total","males","females"]
    states["state"]=states.state.str.replace(r"^State - ","",regex=True)
    states=states.sort_values("disabled_total",ascending=False); states.to_csv(out/"state_disability_totals.csv",index=False)
    ages=df[(df.state_code=="00")&(df.residence=="Total")&(df.disability=="Total")&df.age.isin(["0-14","15-59","60+","Age not stated"])][["age","c7","c8","c9"]].copy()
    ages.columns=["age_group","persons","males","females"]; ages.to_csv(out/"india_age_profile.csv",index=False)
    p=types.sort_values("persons")
    plt.figure(figsize=(9,5)); plt.barh(p.disability_type,p.persons/1_000_000)
    plt.xlabel("People (millions)"); plt.title("Disabled population by type — India, Census 2011")
    plt.tight_layout(); plt.savefig(out/"disability_types.png",dpi=180); plt.close()
    p=states.head(10).sort_values("disabled_total")
    plt.figure(figsize=(9,5)); plt.barh(p.state,p.disabled_total/1_000_000)
    plt.xlabel("People (millions)"); plt.title("Largest state/UT counts — Census 2011")
    plt.tight_layout(); plt.savefig(out/"state_counts.png",dpi=180); plt.close()
    print("Results saved to",out.resolve())
if __name__=="__main__": main()
