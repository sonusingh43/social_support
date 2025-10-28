import joblib
import numpy as np
from src.models.inference import predict

class EligibilityAgent:
    def __init__(self, model_path='models/eligibility_rf.pkl'):
        try:
            self.model = joblib.load(model_path)
        except:
            self.model = None

    def assess(self, application_id: str, extracted: dict, validation: dict):
        # call common inference helper (predict)
        return predict(application_id, extracted, validation)
