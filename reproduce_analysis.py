#!/usr/bin/env python3
"""Reproduce the Census 2011 disability profile analysis.
Inputs: C-21 workbook and converted XLSX versions of C-29 and C-23.
Dependencies: pandas, numpy, matplotlib, scikit-learn, openpyxl.
"""
from pathlib import Path
import argparse, itertools
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.metrics import silhouette_score, adjusted_rand_score
from sklearn.preprocessing import StandardScaler

CATS=["In-Seeing","In-Hearing","In-Speech","In-Movement","Mental-Retardation","Mental-Illness","Any-Other","Multiple-Disability"]
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--c21",required=True); ap.add_argument("--c29",required=True); ap.add_argument("--c23",required=True)
    ap.add_argument("--out",default="results"); a=ap.parse_args()
    out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    raw=pd.read_excel(a.c21,header=None)
    raw=raw.iloc[6:].copy()
    raw.columns=["table","state_code","district_code","area","residence","disability","age"]+[f"c{i}" for i in range(7,28)]
    for c in ["c7","c8","c9"]: raw[c]=pd.to_numeric(raw[c],errors="coerce")
    raw["state_code"]=raw.state_code.astype(str).str.replace(r"\\.0$","",regex=True).str.zfill(2)
    raw["district_code"]=raw.district_code.astype(str).str.replace(r"\\.0$","",regex=True).str.zfill(3)
    state=raw[(raw.state_code!="00")&(raw.district_code=="000")&(raw.residence=="Total")&(raw.disability=="Total")&(raw.age=="Total")][["state_code","area","c7"]].copy()
    state.columns=["state_code","state","disabled_total"]
    state["state"]=state.state.str.replace(r"^(State|Union Territory) - ","",regex=True)
    cats=raw[(raw.state_code!="00")&(raw.district_code=="000")&(raw.residence=="Total")&(raw.age=="Total")&raw.disability.isin(CATS)][["state_code","disability","c7"]]
    wide=cats.pivot(index="state_code",columns="disability",values="c7").reindex(columns=CATS)
    state=state.set_index("state_code")
    shares=wide.div(state.disabled_total,axis=0)
    shares.to_csv(out/"state_category_shares.csv")
    scaler=StandardScaler(); X=scaler.fit_transform(shares[CATS])
    inertia=[]; sil=[]
    for k in range(2,7):
        m=KMeans(n_clusters=k,random_state=42,n_init=20).fit(X)
        inertia.append({"k":k,"inertia":m.inertia_})
        sil.append({"k":k,"silhouette":silhouette_score(X,m.labels_)})
    pd.DataFrame(inertia).to_csv(out/"elbow_inertia.csv",index=False)
    pd.DataFrame(sil).to_csv(out/"silhouette_scores.csv",index=False)
    plt.figure(); plt.plot([x["k"] for x in inertia],[x["inertia"] for x in inertia],marker="o")
    plt.xlabel("Number of clusters (k)"); plt.ylabel("Within-cluster sum of squares")
    plt.title("Elbow plot — K-means, Census 2011 C-21"); plt.tight_layout(); plt.savefig(out/"elbow_plot.png",dpi=180); plt.close()
    k=6; labels=KMeans(n_clusters=k,random_state=42,n_init=20).fit_predict(X)
    membership=state[["state"]].copy(); membership["cluster"]=labels+1; membership.to_csv(out/"cluster_membership.csv")
    cp=shares.copy(); cp["cluster"]=labels+1
    prof=cp.groupby("cluster")[CATS].mean(); prof["n_states"]=cp.groupby("cluster").size()
    prof.to_csv(out/"cluster_profiles.csv")
    runs=[]; seedlabels=[]
    for seed in range(30):
        lab=KMeans(n_clusters=k,random_state=seed,n_init=20).fit_predict(X)
        seedlabels.append(lab); runs.append(silhouette_score(X,lab))
    pair=[adjusted_rand_score(x,y) for x,y in itertools.combinations(seedlabels,2)]
    pd.DataFrame([{"runs":30,"silhouette_mean":np.mean(runs),"silhouette_sd":np.std(runs,ddof=1),
                   "pairwise_ARI_mean":np.mean(pair),"pairwise_ARI_min":np.min(pair)}]).to_csv(out/"stability.csv",index=False)
    ward=AgglomerativeClustering(n_clusters=k,linkage="ward").fit_predict(X)
    pd.DataFrame([{"method":"K-means","silhouette":silhouette_score(X,labels)},
                  {"method":"Ward","silhouette":silhouette_score(X,ward)},
                  {"method":"K-means vs Ward","ARI":adjusted_rand_score(labels,ward)}]).to_csv(out/"method_comparison.csv",index=False)
    # C-29 / C-23 are Uttar Pradesh-only tables; retain source labels and aggregate total rows.
    e=pd.read_excel(a.c29,header=None).iloc[6:].copy()
    e=e[(e.iloc[:,5].astype(str).str.strip()=="Total")]
    eout=e.iloc[:,[5,6,7,8,9]].copy(); eout.columns=["residence","education","disabled_persons","males","females"]
    eout.to_csv(out/"C29_education_UP.csv",index=False)
    w=pd.read_excel(a.c23,header=None).iloc[7:].copy()
    w=w[(w.iloc[:,5].astype(str).str.strip()=="Total")&(w.iloc[:,7].astype(str).str.strip()=="Total")]
    wout=w.iloc[:,[6,8,11,14,17]].copy(); wout.columns=["disability_type","total_disabled","main_workers","marginal_workers","non_workers"]
    wout.to_csv(out/"C23_work_UP.csv",index=False)
    print("Completed. National C-21 clusters plus descriptive Uttar Pradesh C-29/C-23 tables saved.")
if __name__=="__main__": main()
