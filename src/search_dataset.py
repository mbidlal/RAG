from src.file_manager import read_file, validate_data
from src.models import RagDataset, MinimalSearchResults, StudentSearchResults
from src.retrieval import Retrieving
from tqdm import tqdm


class SearchDataset:
    """
    Retrieve source chunks for all question in a dataset.
    """
    def __init__(self, dataset_path: str, k: int,
                 save_directory: str, index_dir: str) -> None:

        """
        Initialize the search dataset.

        Args:
            dataset_path: Path to the dataset file.
            k: Maximum number of documents to return.
            save_directory: Directory where search results will be save.
            index_dir: Path to the directory containing the index files.
        """

        self.dataset_path = dataset_path
        self.k = k
        self.save_dir = save_directory
        self.index_dir = index_dir
        self.dataset = self.load_valaid_dataset()

    def load_valaid_dataset(self) -> RagDataset:
        """
        Load and validate the search dataset.

        Return:
            dataset: Validated dataset.
        """
        data = read_file(self.dataset_path, "Load SearchDataset")
        dataset = validate_data(data, RagDataset, "Load SearchDataset")
        return dataset

    def retrieve_dataset(self) -> StudentSearchResults:
        """
        Retrieve relevant source chunks for each dataset question.

        Returns:
            valid_student_search_res: Search results for all question.
        """
        search_results = []

        retrieve = Retrieving(self.index_dir)
        for data in tqdm(
            self.dataset.rag_questions, desc="Search_dataset", unit=" question"
        ):
            retrieved_sources = retrieve.retrieve_source(
                data.question, self.k
            )
            source_result = {
                "question_id": data.question_id,
                "question": data.question,
                "retrieved_sources": retrieved_sources
            }
            valid_source_res = validate_data(
                source_result, MinimalSearchResults, "RetrievalSearchDataset"
                )
            search_results.append(valid_source_res)
        student_search_res = {"search_results": search_results, "k": self.k}
        valid_student_search_res = validate_data(
            student_search_res, StudentSearchResults, "RetrievalSearchDataset"
        )
        return valid_student_search_res
