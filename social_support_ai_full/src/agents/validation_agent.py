import re
from difflib import SequenceMatcher
from src.services.neo4j_client import Neo4jClient

neo4j = Neo4jClient()

def fuzzy_ratio(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

class ValidationAgent:
    def __init__(self):
        pass

    def _extract_numeric(self, text: str):
        if not text:
            return None
        m = re.search(r"([0-9]{1,3}(?:[,\.][0-9]{3})*(?:\.[0-9]+)?)", text.replace(' ', ''))
        if m:
            try:
                return float(m.group(1).replace(',', ''))
            except:
                return None
        return None

    def run(self, application_id: str, extracted: dict, form: dict):
        discrepancies = {}
        score_components = []

        form_addr = form.get('address') or ''
        id_addr = extracted.get('mapped', {}).get('id_address', '')
        credit_addr = extracted.get('mapped', {}).get('credit_address', '')

        addr_scores = []
        for a,b in [(form_addr, id_addr), (form_addr, credit_addr), (id_addr, credit_addr)]:
            if a and b:
                addr_scores.append(fuzzy_ratio(a,b))
        addr_mean = sum(addr_scores)/len(addr_scores) if addr_scores else 1.0
        discrepancies['address'] = {'pairs_count': len(addr_scores), 'mean_similarity': addr_mean}
        score_components.append(1.0 - addr_mean)

        declared = self._extract_numeric(str(form.get('income','') or ''))
        bank_income_est = extracted.get('mapped', {}).get('bank_estimated_income') or None
        credit_income = extracted.get('mapped', {}).get('credit_report_income') or None
        inc_discrep = 0.0
        fields = {'declared': declared, 'bank_estimated': bank_income_est, 'credit_report': credit_income}
        if declared and bank_income_est:
            diff = abs(declared - bank_income_est)/(max(declared, bank_income_est)+1e-9)
            fields['declared_vs_bank_diff'] = diff
            inc_discrep = max(inc_discrep, diff)
        if declared and credit_income:
            diff = abs(declared - credit_income)/(max(declared, credit_income)+1e-9)
            fields['declared_vs_credit_diff'] = diff
            inc_discrep = max(inc_discrep, diff)

        discrepancies['income'] = fields
        score_components.append(inc_discrep)

        family_mismatches = []
        family_records = extracted.get('mapped', {}).get('family_members', [])
        for mem in family_records:
            existing = neo4j.upsert_person(application_id, mem)
            if existing and existing.get('conflict'):
                family_mismatches.append(existing.get('conflict_detail'))

        discrepancies['family_mismatches'] = family_mismatches
        if family_mismatches:
            score_components.append(0.5)

        fraud_flag = False
        id_numbers = extracted.get('mapped', {}).get('id_numbers', [])
        if len(set(id_numbers)) > 1 and form.get('national_id') and form['national_id'] not in id_numbers:
            fraud_flag = True

        discrepancy_score = min(1.0, sum(score_components)/max(1, len(score_components)))
        return {'discrepancy_score': discrepancy_score, 'discrepancies': discrepancies, 'fraud_flag': fraud_flag, 'family_mismatches': family_mismatches}
