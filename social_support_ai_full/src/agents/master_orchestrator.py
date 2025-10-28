import logging, time, json
from src.agents.data_extraction_agent import DataExtractionAgent
from src.agents.validation_agent import ValidationAgent
from src.agents.eligibility_agent import EligibilityAgent
from src.agents.recommendation_agent import RecommendationAgent
from src.agents.explain_agent import ExplainAgent
from src.services.redis_client import redis_client

logger = logging.getLogger(__name__)
REVIEW_QUEUE = "ssai:review:queue"
APPLICATION_HASH = "ssai:applications"

class MasterOrchestrator:
    def __init__(self):
        self.extractor = DataExtractionAgent()
        self.validator = ValidationAgent()
        self.eligibility = EligibilityAgent()
        self.recommender = RecommendationAgent()
        self.explainer = ExplainAgent()

    def run(self, application_id: str, file_paths: list, form: dict):
        start = time.time()
        extracted = self.extractor.run(application_id, file_paths, form)
        validation = self.validator.run(application_id, extracted, form)
        eligibility_result = self.eligibility.assess(application_id, extracted, validation)
        recommendation = self.recommender.generate_recommendation(eligibility_result, extracted)
        explanation = self.explainer.format(eligibility_result)

        review_required = False
        reasons = []
        if eligibility_result.get("confidence", 0.0) < 0.8:
            review_required = True
            reasons.append("low_confidence")
        if validation.get("discrepancy_score", 0.0) > 0.25:
            review_required = True
            reasons.append("high_discrepancy")
        if validation.get("fraud_flag", False):
            review_required = True
            reasons.append("fraud_flag")

        record = {
            "application_id": application_id,
            "extracted_summary": extracted.get("summary", {}),
            "validation": validation,
            "eligibility": eligibility_result,
            "recommendation": recommendation,
            "explanation": explanation,
            "review_required": review_required,
            "review_reasons": reasons,
            "timestamp": time.time()
        }

        redis_client.hset(APPLICATION_HASH, application_id, json.dumps(record))
        if review_required:
            redis_client.lpush(REVIEW_QUEUE, json.dumps({"application_id": application_id, "reasons": reasons, "ts": time.time()}))

        logger.info("Processed application %s in %.2fs (review_required=%s)", application_id, time.time()-start, review_required)
        return record
