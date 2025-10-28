import numpy as np, pandas as pd, joblib, os
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

os.makedirs('models', exist_ok=True)

# Synthetic dataset
np.random.seed(0)
N = 1000
income = np.random.gamma(3,10000,N)
family_size = np.random.poisson(3,N)+1
assets = np.random.gamma(2,5000,N)
liabilities = np.random.gamma(2,2000,N)
labels = ((income < 30000) & (assets < 20000)).astype(int)

df = pd.DataFrame({'income':income,'family_size':family_size,'assets':assets,'liabilities':liabilities,'label':labels})
X = df[['income','family_size','assets','liabilities']]
y = df['label']
X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=0.2,random_state=42)

pipe = Pipeline([('scale',StandardScaler()),('clf',RandomForestClassifier(n_estimators=100,random_state=42))])
pipe.fit(X_train,y_train)
print('Training complete')
joblib.dump(pipe,'models/eligibility_rf.pkl')
print('Saved model to models/eligibility_rf.pkl')
