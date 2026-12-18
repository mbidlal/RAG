from typing import List
from src.models import AnsweredQuestion, MinimalSearchResults
class Evaluate:
    def check_overlap(self, start_ref, end_ref, start_retrieval, end_retrieval):
        intersection = min(end_ref, end_retrieval) - max(start_ref, start_retrieval)
        union = ""

    def calculate_recall(self, reference:List[AnsweredQuestion], retrieval: List[MinimalSearchResults]):
        info_retrieval = {r.question_id:r.retrieved_sources for r in retrieval}
        
        for ref in reference:
            if ref.question_id in info_retrieval:
                retrieved_sources = info_retrieval[ref.question_id]
                ref.sources 
                