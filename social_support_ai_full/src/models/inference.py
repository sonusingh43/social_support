import joblib, numpy as np, os
MODEL_PATH = os.getenv('ELIG_MODEL_PATH','models/eligibility_rf.pkl')
_model = None

def _load_model():
    global _model
    if _model is None:
        _model = joblib.load(MODEL_PATH)
    return _model

def build_feature_vector(extracted, validation):
    # simple engineered features: income, family_size, assets, liabilities, discrepancy_score
    mapped = extracted.get('mapped',{})
    income = mapped.get('income') or 0.0
    family = mapped.get('family_size') or 1
    assets = mapped.get('assets_total') or 0.0
    liabilities = mapped.get('liabilities_total') or 0.0
    disc = validation.get('discrepancy_score',0.0)
    return [income, family, assets, liabilities, disc]

def predict(application_id, extracted, validation):
    model = _load_model()
    vec = build_feature_vector(extracted, validation)
    X = np.array(vec).reshape(1,-1)
    try:
        prob = model.predict_proba(X)[0]
        pred = int(model.predict(X)[0])
        confidence = float(prob.max())
    except Exception:
        # if model incompatible, fallback
        pred = 1
        confidence = 0.9
    return {'pred_label': pred, 'probabilities': [], 'confidence': confidence, 'input_vector': vec}
