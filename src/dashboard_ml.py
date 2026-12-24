"""Independent artificial feature fixture; never a clinical classifier."""
import numpy as np
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
from sklearn.inspection import permutation_importance

NAMES = ('activity level', 'amplitude', 'variability', 'noise')
def fixture():
    rng = np.random.default_rng(42)
    y = np.repeat([0,1],60)
    x = rng.normal(size=(120,4)) + y[:,None]*np.array([.8,.5,-.4,0])
    x[rng.random(x.shape)<.08] = np.nan
    return tuple(f'ML-SYN-{i:03d}' for i in range(120)), x, y

def evaluate():
    ids,x,y = fixture()
    assert len(set(ids)) == len(ids)
    splits = list(StratifiedKFold(5,shuffle=True,random_state=42).split(x,y))
    results = {}
    for name,model in [('Logistic regression',LogisticRegression(random_state=42)),('Random forest',RandomForestClassifier(n_estimators=100,max_depth=4,random_state=42,n_jobs=1))]:
        p = np.full(len(y),np.nan); counts=np.zeros(len(y),int); importance=[]
        for train,test in splits:
            assert not set(train)&set(test)
            pipe=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),model)
            pipe.fit(x[train],y[train]); p[test]=pipe.predict_proba(x[test])[:,1]; counts[test]+=1
            importance.append(permutation_importance(pipe,x[test],y[test],scoring='roc_auc',n_repeats=10,random_state=42).importances_mean)
        assert np.all(counts==1) and np.isfinite(p).all()
        results[name]={'probabilities':p,'auc':roc_auc_score(y,p),'ap':average_precision_score(y,p),'brier':brier_score_loss(y,p),'importance':np.mean(importance,axis=0)}
    return y,results
