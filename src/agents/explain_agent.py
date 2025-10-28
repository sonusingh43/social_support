import joblib, shap, numpy as np, os
MODEL_PATH = os.getenv('ELIG_MODEL_PATH','models/eligibility_rf.pkl')

class ExplainAgent:
    def __init__(self):
        try:
            self.model = joblib.load(MODEL_PATH)
            self.explainer = shap.Explainer(self.model) if self.model is not None else None
        except Exception:
            self.model = None
            self.explainer = None

    def format(self, eligibility_result: dict):
        vals = eligibility_result.get('input_vector')
        if vals is None or self.explainer is None:
            return {'summary': 'No SHAP explanation available.'}
        try:
            shap_vals = self.explainer(np.array(vals).reshape(1,-1))
            base = float(shap_vals.base_values)
            sv = shap_vals.values[0]
            coefs = []
            for i, v in enumerate(sv):
                coefs.append({'feature_index': i, 'shap_value': float(v)})
            top = sorted(coefs, key=lambda x: abs(x['shap_value']), reverse=True)[:5]
            return {'base_value': base, 'top_features': top}
        except Exception as e:
            return {'summary': f'Explainer error: {str(e)}'}
