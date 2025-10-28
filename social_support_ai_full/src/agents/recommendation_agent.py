from src.llm.mistral_local import LocalLLM

class RecommendationAgent:
    def __init__(self):
        self.llm = LocalLLM()

    def generate_recommendation(self, eligibility_result, applicant_data):
        prompt = f"""
Applicant data (summary): {applicant_data.get('summary',{})}\n
Eligibility: {eligibility_result.get('pred_label')} confidence={eligibility_result.get('confidence')}\n
Provide a concise explanation of the decision and recommend upskilling or job matching options appropriate for the applicant. Keep answer short."""
        return self.llm.query(prompt)
