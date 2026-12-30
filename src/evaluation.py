from src.models import AnsweredQuestion, MinimalSearchResults, MinimalSource
from typing import List, Dict
from tqdm import tqdm


class Evaluate:
    """
    Evaluate retrieval performance using source overlap.
    """
    def check_overlap(self, start_ref: int, end_ref: int,
                      start_retrieval: int, end_retrieval: int) -> bool:
        """
        Check if two source ranges overlap enough.

        Args:
            start_ref: Start position of the reference source.
            end_ref: End position of the reference source.
            start_retrieval: Start position of the retrieved source.
            end_retrieval: End position of the retrieved source.

        Return:
            iou: True if the overlap is greater than 0.05.
        """
        intersection = min(end_ref, end_retrieval) - max(start_ref,
                                                         start_retrieval)
        union = max(end_ref, end_retrieval) - min(start_ref, start_retrieval)
        iou = intersection / union
        if iou >= 0.05:
            return True
        else:
            return False

    def recall_reference(
        self,
        reference_source: List[MinimalSource],
        retrieved_sources: List[MinimalSource],
    ) -> float:
        """
        Calcule recall for a single question.

        Args:
            reference_source: Expected source chunks.
            retrieved_sources: Retrieved source chunks.

        Return:
            count / len(reference_source): Number of relevant retrieved source
            over total numbers of reference sources.
        """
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
        """
        Calculae Recall@k for different retievalal top_k.

        Args:
            dataset: Questions with reference sources.
            student_res: Questions with  retrieved sources.
        Return:
            scores: Recall scores for k values 1, 3, 5 and 10.
        """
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
