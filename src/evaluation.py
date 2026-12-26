from typing import List, Dict

from tqdm import tqdm
from src.models import AnsweredQuestion, MinimalSearchResults, MinimalSource


class Evaluate:
    def check_overlap(self, start_ref: int, end_ref: int,
                      start_retrieval: int, end_retrieval: int) -> bool:

        intersection = min(end_ref, end_retrieval) - max(start_ref,
                                                         start_retrieval)
        union = max(end_ref, end_retrieval) - min(start_ref, start_retrieval)
        iou = intersection / union
        if iou > 0.05:
            return True
        else:
            return False

    def recall_reference(
        self,
        reference_source: List[MinimalSource],
        retrieved_sources: List[MinimalSource],
    ) -> float:
        count = 0
        if not reference_source:
            return 1
        for ref_source in reference_source:
            for retr_source in retrieved_sources:
                if ref_source.file_path == retr_source.file_path:
                    if self.check_overlap(
                        ref_source.first_character_index,
                        ref_source.last_character_index,
                        retr_source.first_character_index,
                        retr_source.last_character_index,
                    ):
                        count += 1
                        break
        return count / len(reference_source)

    def calculate_recall(self, dataset: List[AnsweredQuestion],
                         student_res: List[MinimalSearchResults]
                         ) -> Dict[int, float]:

        reference = {d.question_id: d.sources for d in dataset}
        retrieval = {r.question_id: r.retrieved_sources for r in student_res}
        scores: Dict[int, float] = {}
        for k in tqdm((1, 3, 5, 10), desc="Evaluate", unit=" recall"):
            score_ref: float = 0.0
            for question_id, source in retrieval.items():
                if question_id in reference:
                    score_ref += self.recall_reference(
                        reference[question_id], source[:k]
                    )
                else:
                    raise KeyError(f"KeyError: {question_id}")
            scores[k] = score_ref
        return scores
