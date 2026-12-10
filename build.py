import json,random
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from pathlib import Path
# Fictional institutions, deliberately no claims about actual admissions.
r=random.Random(2372)
majors=['Computer Science','Business','Nursing','Engineering','Education','Biology']
rows=[]
for i in range(60):
 g=i%3; cost=max(3000,round(r.gauss([6500,14500,29000][g],1800)/100)*100); size=max(1000,round(r.gauss([4500,16000,32000][g],2500)))
 rows.append(dict(id=i+1,name=f'Demo College {i+1:02}',cost=cost,size=size,grad=round(min(.95,max(.2,r.gauss([.45,.65,.78][g],.06))),2),state=['Texas','Louisiana','Oklahoma'][i%3 if i%5==0 else 0],major=r.sample(majors,3),transfer=i%7!=0,gpa=round(r.uniform(2,3.5),1)))
X=np.array([[x['cost'],x['size'],x['grad']] for x in rows]); train=np.arange(45); test=np.arange(45,60); scaler=StandardScaler().fit(X[train]); A=scaler.transform(X); model=KMeans(n_clusters=3,random_state=2372,n_init=20).fit(A[train]); labels=model.predict(A)
for x,l in zip(rows,labels):x['cluster']=int(l)
metrics={'train':45,'test':15,'silhouette':round(float(silhouette_score(A[test],labels[test])),3),'inertia':round(float(model.inertia_),3),'centers':model.cluster_centers_.tolist(),'mean':scaler.mean_.tolist(),'scale':scaler.scale_.tolist()}
Path(__file__).with_name('data.js').write_text('const DATA='+json.dumps(rows)+';\nconst MODEL='+json.dumps(metrics)+';\n')
print(metrics)
