from typing import Any, Dict, List

from tqdm import tqdm


from ..d0_pipeline import Helpers
from ..d0_pipeline import Retrival

from .models import (
    MinimalSearchResults, MinimalSource, StudentSearchResults, RagDataset
)
from .retrieval import Retrieving

from .indexing.tokenizing import Tokenize

def search_dataset(
        out_idx_path: str = "data/processed/",
        # out_bm25s_idx_path: str = "data/processed/bm25s_index",
        k: int = 5,
        dataset_path: str = (
                    "data/datasets/AnsweredQuestions/dataset_docs_public.json"
                            ),
        save_directory: str = "data/output/search_results/UnansweredQuestions",
                  ) -> None:
    """
        CLI for searching top text parts for all questions in a
                                                dataset file and saves them.

        Args:
            k (int): Number of top results per question.
            dataset_path (str): Path to questions JSON file.
            save_directory (str): Folder to save result files.
            out_idx_path (str): Path to index JSON file.
            out_bm25s_idx_path (str): Path to BM25 search index.
    """

    # --------------------------- if the top_k <= 0 ---------------------------
    if k <= 0:
        raise Exception("Error during retriving: k must be > 0")
    # -------------------------- the retrival object --------------------------
    # try:
    #     r: Retrival = Retrieving()
    # except Exception:
    #     raise Exception(
    #                     "Error during retriving: the indexing step not "
    #                     "executed or the index paths are wrong"
    #                    )
    # ---------------- load the dataset for get the questions -----------------
    project_dataset = Helpers().read_json_content(dataset_path)
    project_dataset_obj: RagDataset = RagDataset(**project_dataset)
    # ------------ build the MinimalSearchResults for each query --------------
    lst_min_search_res: List[MinimalSearchResults] = []
    for i in tqdm(
                    project_dataset_obj.rag_questions,
                    desc="Searching dataset",
                    unit=" question"
                 ):
        query: str = i.question
        question_id: str = i.question_id
        query_token = Tokenize().extract_tokens(query)
        r = Retrieving(query_token, k, out_idx_path)
        top_k_chnks = r.get_top_k()
        top_k_chnks: List[MinimalSource] = r.get_top_k_chunks(query, k)
        min_search_res: MinimalSearchResults = r.get_minimal_search_results(
                                                                question_id,
                                                                query,
                                                                top_k_chnks
                                                                           )
        lst_min_search_res.append(min_search_res)
    # -------- build the StudentSearchResults object and dump to dict ---------
    student_search_res: StudentSearchResults = r.get_student_search_results(
                                                            lst_min_search_res,
                                                            k
                                                                           )
    student_res: Dict[str, Any] = student_search_res.model_dump()
    # ----------------- get the json filename of the metadata -----------------
    json_filename: str = dataset_path.split("/")[-1]
    # ---------------------- save the res in a json file ----------------------
    Helpers().save_meta_to_a_json_file(
                                        student_res,
                                        save_directory + f"/{json_filename}"
                                      )
    # -------------------------------------------------------------------------
    print(f"Operation complete. the search datased is under {save_directory}")
    # -------------------------------------------------------------------------
    return None
