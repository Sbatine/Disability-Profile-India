#!/usr/bin/env python3
"""Exploratory ML analysis of Census 2011 C-21 disability data.

Run:
  pip install pandas openpyxl matplotlib scikit-learn
  python disability_ml.py DDW-0000C-21.xlsx --out results

Method:
  * Build one row per State/UT using district code 000.
  * Convert disability-type counts to within-state shares.
  * Standardize the eight shares and fit K-means for k=2..6.
  * Compare candidate models with the silhouette coefficient.
  * Save CSV tables and figures.

Important: C-21 has no education or employment outcome variables. This script
does not claim to predict educational or employment outcomes.
"""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.decomposition import PCA

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("workbook",help="Path to the Census C-21 Excel workbook")
    parser.add_argument("--out",default="results")
    args=parser.parse_args()
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)

    df=pd.read_excel(args.workbook,header=None).iloc[6:].copy()
    df.columns=["table","state_code","district_code","area","residence","disability","age"]+[f"c{i}" for i in range(7,28)]
    for c in ("c7","c8","c9"): df[c]=pd.to_numeric(df[c],errors="coerce")
    df["state_code"]=df.state_code.astype(str).str.replace(r"\\.0$","",regex=True).str.zfill(2)
    df["district_code"]=df.district_code.astype(str).str.replace(r"\\.0$","",regex=True).str.zfill(3)

    totals=df[(df.state_code!="00")&(df.district_code=="000")&(df.residence=="Total")&(df.disability=="Total")&(df.age=="Total")][["state_code","area","c7"]].copy()
    totals.columns=["state_code","state","disabled_total"]
    totals["state"]=totals.state.str.replace(r"^State - ","",regex=True)
    type_rows=df[(df.state_code!="00")&(df.district_code=="000")&(df.residence=="Total")&(df.age=="Total")&(df.disability!="Total")][["state_code","disability","c7"]]
    wide=type_rows.pivot(index="state_code",columns="disability",values="c7").reset_index()
    data=totals.merge(wide,on="state_code",how="inner")
    type_cols=[c for c in wide.columns if c!="state_code"]
    share_cols=[]
    for col in type_cols:
        name=col+"_share"
        data[name]=data[col]/data["disabled_total"]
        share_cols.append(name)
    data.to_csv(out/"state_disability_profile.csv",index=False)

    X=StandardScaler().fit_transform(data[share_cols])
    results=[]
    fitted={}
    for k in range(2,7):
        model=KMeans(n_clusters=k,random_state=42,n_init=20)
        labels=model.fit_predict(X)
        score=silhouette_score(X,labels)
        results.append({"k":k,"silhouette_score":score})
        fitted[k]=(model,labels)
    metrics=pd.DataFrame(results)
    metrics.to_csv(out/"model_validation_scores.csv",index=False)
    best_k=int(metrics.sort_values(["silhouette_score","k"],ascending=[False,True]).iloc[0]["k"])
    model,labels=fitted[best_k]
    data["cluster"]=labels+1
    data.to_csv(out/"state_disability_clusters.csv",index=False)

    national=df[(df.state_code=="00")&(df.district_code=="000")&(df.residence=="Total")&(df.age=="Total")]
    total=int(national[national.disability=="Total"].c7.iloc[0])
    nt=national[national.disability!="Total"][["disability","c7"]].copy()
    nt.columns=["disability_type","persons"]
    nt["share_percent"]=nt.persons/total*100
    nt.sort_values("persons",ascending=False).to_csv(out/"national_disability_types.csv",index=False)

    p=nt.sort_values("persons")
    plt.figure(figsize=(9,5)); plt.barh(p.disability_type,p.persons/1_000_000)
    plt.xlabel("People (millions)"); plt.title("Disability categories — India, Census 2011")
    plt.tight_layout(); plt.savefig(out/"national_disability_types.png",dpi=180); plt.close()

    p=totals.sort_values("disabled_total",ascending=False).head(10).sort_values("disabled_total")
    plt.figure(figsize=(9,5)); plt.barh(p.state,p.disabled_total/1_000_000)
    plt.xlabel("People (millions)"); plt.title("Ten largest State/UT disability counts")
    plt.tight_layout(); plt.savefig(out/"top_states.png",dpi=180); plt.close()

    plt.figure(figsize=(7,5)); plt.plot(metrics.k,metrics.silhouette_score,marker="o")
    plt.xlabel("Number of clusters (k)"); plt.ylabel("Silhouette score")
    plt.title("K-means model comparison"); plt.xticks(metrics.k)
    plt.tight_layout(); plt.savefig(out/"silhouette_comparison.png",dpi=180); plt.close()

    coords=PCA(n_components=2,random_state=42).fit_transform(X)
    plt.figure(figsize=(8,5.5))
    plt.scatter(coords[:,0],coords[:,1],c=data.cluster,cmap="tab10",s=55)
    for i,row in data.iterrows():
        plt.annotate(row.state.title(),(coords[i,0],coords[i,1]),fontsize=6)
    plt.xlabel("Principal component 1"); plt.ylabel("Principal component 2")
    plt.title(f"State/UT disability profiles — K-means k={best_k}")
    plt.tight_layout(); plt.savefig(out/"cluster_pca.png",dpi=180); plt.close()

    print("Rows (State/UT):",len(data))
    print("Best k by silhouette:",best_k)
    print(metrics.to_string(index=False))
    print("Saved files to",out.resolve())

if __name__=="__main__":
    main()
