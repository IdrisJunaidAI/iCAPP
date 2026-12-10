"""Read-only quality evidence for the public data and model release."""
from collections import Counter
from real_ml import fingerprint, raw_features
from import_scorecard import STATES

def quality_snapshot(catalog, model, index):
    schools=catalog['institutions'] if catalog else []
    n=len(schools)
    ids={s['id'] for s in schools}
    states={s['state'] for s in schools}
    complete=sum(raw_features(s) is not None for s in schools)
    missing=sum(s.get('tuition_in') is None or s.get('tuition_out') is None for s in schools)
    zero=sum(s.get('tuition_in')==0 or s.get('tuition_out')==0 for s in schools)
    levels={}
    for level in ('1','2','3'):
        group=[s for s in schools if s.get('level')==level]
        levels[level]={'total':len(group),'model_eligible':sum(raw_features(s) is not None for s in group)}
    same_model=bool(catalog and model and model.get('catalog_sha256')==fingerprint(catalog))
    same_index=bool(catalog and index and catalog.get('field_sha256') and index.get('archive_sha256')==catalog['field_sha256'])
    checks=[
        {'id':'DQ-01','name':'National jurisdiction coverage','status':'pass' if states==STATES else 'attention','observed':len(states),'expected':51},
        {'id':'DQ-02','name':'Unique institution identifiers','status':'pass' if n and len(ids)==n else 'attention','observed':len(ids),'expected':n},
        {'id':'DQ-03','name':'Tuition field completeness','status':'attention' if missing or not n else 'pass','observed':missing,'expected':0},
        {'id':'DQ-04','name':'Reported zero tuition requires verification','status':'attention' if zero or not n else 'pass','observed':zero,'expected':0},
        {'id':'ML-01','name':'Model artifact matches catalog fingerprint','status':'pass' if same_model else 'attention','observed':same_model,'expected':True},
        {'id':'PR-01','name':'Program index matches source archive','status':'pass' if same_index else 'attention','observed':same_index,'expected':True},
    ]
    return {'catalog_count':n,'model_eligible':complete,'missing_tuition':missing,'zero_tuition':zero,'coverage_by_level':levels,
        'source':catalog.get('provider') if catalog else None,'institution_release':catalog.get('institution_release') if catalog else None,
        'tuition_year':catalog.get('tuition_year') if catalog else None,'program_release':index.get('release') if same_index else None,
        'program_records':index.get('records') if same_index else None,'model_version':model.get('version') if same_model else None,
        'catalog_sha256':model.get('catalog_sha256') if same_model else None,
        'model_metrics':{k:model.get(k) for k in ('train_count','test_count','test_silhouette','test_davies_bouldin','holdout_inference_agreement')} if same_model else None,
        'checks':checks,'risk_register':[
          {'id':'R01','risk':'Historical data mistaken for current eligibility or price','severity':'high','control':'Verify official school, program, aid and licensing requirements before action.'},
          {'id':'R02','risk':'Missing or zero tuition and uneven model coverage','severity':'high','control':'Exclude incomplete features from similarity; retain discovery; investigate unusual values.'},
          {'id':'R03','risk':'Generated claims may not be supported even with valid citation IDs','severity':'high','control':'Default retrieval; optional authorized generation; source review and human decision.'},
          {'id':'R04','risk':'Local decision history can be lost or modified','severity':'medium','control':'Export evidence; do not use as a regulated or immutable audit record.'}
        ],'scope':'On-demand snapshot checks, not continuous monitoring or compliance certification. Attention flags require interpretation; no student data is collected here.'}
