"""Fit a reproducible national K Means model and export JSON for Render."""
import json, math, os
from pathlib import Path
from collections import Counter
import numpy as np
from sklearn.cluster import KMeans
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, davies_bouldin_score
from real_ml import FEATURES, fingerprint, raw_features, vector, segment
ROOT=Path(__file__).resolve().parent

def train(catalog):
    if catalog.get('provider')!='IPEDS': raise ValueError('This model version requires IPEDS institutional level and ownership codes.')
    records=[s for s in catalog['institutions'] if raw_features(s) is not None]
    if len(records)<1000: raise ValueError('Too few complete training records')
    train_rows,test_rows=train_test_split(records,test_size=.2,random_state=2372,stratify=[s['level'] for s in records])
    a=np.array([raw_features(s) for s in train_rows]); b=np.array([raw_features(s) for s in test_rows])
    scaler=StandardScaler().fit(a[:,:2])
    a[:,:2]=scaler.transform(a[:,:2]); b[:,:2]=scaler.transform(b[:,:2])
    km=KMeans(n_clusters=4,random_state=2372,n_init=20).fit(a)
    labels=km.predict(b)
    model=dict(version='1.0',algorithm='KMeans',seed=2372,k=4,features=FEATURES,catalog_sha256=fingerprint(catalog),
      provider=catalog['provider'],institution_release=catalog['institution_release'],field_release=catalog['field_release'],tuition_year=catalog['tuition_year'],
      catalog_count=len(catalog['institutions']),complete_count=len(records),excluded_count=len(catalog['institutions'])-len(records),
      train_count=len(train_rows),test_count=len(test_rows),mean=scaler.mean_.tolist(),scale=scaler.scale_.tolist(),centers=km.cluster_centers_.tolist(),
      test_silhouette=round(float(silhouette_score(b,labels)),6),test_davies_bouldin=round(float(davies_bouldin_score(b,labels)),6),
      test_cluster_counts={str(i+1):int((labels==i).sum()) for i in range(4)},
      coverage_by_level={level:{'total':sum(s.get('level')==level for s in catalog['institutions']),'complete':sum(s['level']==level for s in records)} for level in ('1','2','3')})
    model['clusters']=[]
    for i in range(4):
        group=[s for s in train_rows if segment(vector(s,model),model)==i]
        model['clusters'].append(dict(cluster=i+1,train_count=len(group),
          median_tuition_in=float(np.median([s['tuition_in'] for s in group])),
          median_tuition_out=float(np.median([s['tuition_out'] for s in group])),
          levels=dict(Counter(s['level'] for s in group)),ownership=dict(Counter(s['ownership'] for s in group))))
    # Validate exported inference agrees with sklearn on all held-out records.
    assert [segment(vector(s,model),model) for s in test_rows]==labels.tolist()
    model['holdout_inference_agreement']=1.0
    return model

if __name__=='__main__':
    catalog=json.loads((ROOT/'scorecard_catalog.json').read_text())
    model=train(catalog)
    target=ROOT/'real_model.json'; tmp=target.with_suffix('.tmp')
    tmp.write_text(json.dumps(model,indent=2,allow_nan=False)+'\n')
    os.replace(tmp,target)
    print(json.dumps(model,indent=2))
