#!/usr/bin/env python3
"""Generate the figures used by the Census 2011 disability profile report."""
from pathlib import Path
import argparse
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

CATS = ["In-Seeing", "In-Hearing", "In-Speech", "In-Movement",
        "Mental-Retardation", "Mental-Illness", "Any-Other", "Multiple-Disability"]

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--c21', required=True)
    p.add_argument('--outputs', default='outputs')
    p.add_argument('--charts', default='outputs/charts')
    a = p.parse_args()
    out, charts = Path(a.outputs), Path(a.charts)
    charts.mkdir(parents=True, exist_ok=True)
    raw = pd.read_excel(a.c21, header=None).iloc[6:].copy()
    raw.columns = ['table','state_code','district_code','area','residence','disability','age'] + [f'c{i}' for i in range(7,28)]
    for c in ['c7','c8','c9']:
        raw[c] = pd.to_numeric(raw[c], errors='coerce')
    for c in ['state_code','district_code']:
        raw[c] = raw[c].astype(str).str.replace(r'\.0$', '', regex=True).str.zfill(2 if c=='state_code' else 3)

    nat = raw[(raw.state_code=='00') & (raw.district_code=='000') & (raw.residence=='Total') & (raw.age=='Total') & raw.disability.isin(CATS)][['disability','c7']].copy()
    nat.columns=['category','persons']; nat=nat.sort_values('persons')
    nat.to_csv(out/'india_disability_categories.csv', index=False)
    plt.figure(figsize=(9,5)); plt.barh(nat.category, nat.persons/1e6); plt.xlabel('Persons (millions)'); plt.title('India: persons with disabilities by category (C-21)'); plt.tight_layout(); plt.savefig(charts/'01_india_disability_categories.png',dpi=180); plt.close()

    state = raw[(raw.state_code!='00') & (raw.district_code=='000') & (raw.residence=='Total') & (raw.disability=='Total') & (raw.age=='Total')][['state_code','area','c7']].copy()
    state.columns=['state_code','state','disabled_total']; state['state']=state.state.str.replace(r'^(State|Union Territory) - ','',regex=True)
    state.nlargest(10,'disabled_total').sort_values('disabled_total').to_csv(out/'top10_state_counts.csv',index=False)
    top=state.nlargest(10,'disabled_total').sort_values('disabled_total')
    plt.figure(figsize=(9,5)); plt.barh(top.state,top.disabled_total/1e6); plt.xlabel('Persons (millions)'); plt.title('Top 10 State/UT absolute counts (C-21)'); plt.tight_layout(); plt.savefig(charts/'02_top_states_counts.png',dpi=180); plt.close()

    shares=pd.read_csv(out/'state_category_shares.csv',index_col=0)
    membership=pd.read_csv(out/'cluster_membership.csv',index_col=0)
    X=StandardScaler().fit_transform(shares[CATS]); coords=PCA(n_components=2,random_state=42).fit_transform(X)
    pc=pd.DataFrame(coords,columns=['PC1','PC2'],index=shares.index).join(membership[['cluster']])
    pc.to_csv(out/'pca_coordinates.csv')
    plt.figure(figsize=(8,6))
    for cl,g in pc.groupby('cluster'):
        plt.scatter(g.PC1,g.PC2,label=f'Cluster {cl}')
    plt.xlabel('Principal component 1'); plt.ylabel('Principal component 2'); plt.title('PCA display of State/UT disability profiles'); plt.legend(); plt.tight_layout(); plt.savefig(charts/'03_pca_clusters.png',dpi=180); plt.close()

    sil=pd.read_csv(out/'silhouette_scores.csv')
    plt.figure(figsize=(7,4)); plt.plot(sil.k,sil.silhouette,marker='o'); plt.xlabel('Number of clusters (k)'); plt.ylabel('Silhouette score'); plt.title('K-means silhouette by k'); plt.tight_layout(); plt.savefig(charts/'04_silhouette_by_k.png',dpi=180); plt.close()

    edu=pd.read_csv(out/'C29_education_UP.csv')
    edu=edu[edu.education.astype(str).str.strip().isin(['Literate','Illiterate'])]
    plt.figure(figsize=(6,4)); plt.bar(edu.education.str.strip(),edu.disabled_persons/1e6); plt.ylabel('Persons (millions)'); plt.title('Uttar Pradesh: literacy status (C-29)'); plt.tight_layout(); plt.savefig(charts/'05_up_literacy.png',dpi=180); plt.close()

    work=pd.read_csv(out/'C23_work_UP.csv')
    total=work[work.disability_type.astype(str).str.strip()=='Total'].iloc[0]
    vals=[total.main_workers,total.marginal_workers,total.non_workers]
    plt.figure(figsize=(6,4)); plt.bar(['Main workers','Marginal workers','Non-workers'],[v/1e6 for v in vals]); plt.ylabel('Persons (millions)'); plt.title('Uttar Pradesh: work status (C-23)'); plt.xticks(rotation=12); plt.tight_layout(); plt.savefig(charts/'06_up_work_status.png',dpi=180); plt.close()

    groups=work[work.disability_type.astype(str).str.strip()!='Total'].copy()
    groups['combined_work_share']=100*(groups.main_workers+groups.marginal_workers)/groups.total_disabled
    groups.to_csv(out/'C23_work_shares_by_disability_UP.csv',index=False)
    plt.figure(figsize=(8,4)); plt.bar(groups.disability_type,groups.combined_work_share); plt.ylabel('Main + marginal workers (%)'); plt.title('Uttar Pradesh: work participation by disability group (C-23)'); plt.xticks(rotation=20,ha='right'); plt.tight_layout(); plt.savefig(charts/'07_up_work_by_disability.png',dpi=180); plt.close()
    print(f'Created 7 charts in {charts.resolve()}')

if __name__ == '__main__':
    main()
