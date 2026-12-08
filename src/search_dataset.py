import json
from src.models import RagDataset, MinimalSearchResults, StudentSearchResults
from src.retrieval import Retrieving
from pydantic import ValidationError
from tqdm import tqdm


class SearchDataset:
    def __init__(self, dataset_path: str, k: int, save_directory: str, index_path):
        self.dataset_path = dataset_path
        self.k = k
        self.save_dir = save_directory
        self.index_path = index_path
        self.dataset = self.load_valaid_dataset()

    def load_valaid_dataset(self):
        try:
            with open(self.dataset_path, "r") as f:
                data = json.load(f)
                dataset = RagDataset(**data)

        except ValidationError as e:
            for error in e.errors():
                print(f"Error in data_set valition: {error['msg']}")
                exit(1)
        except (FileNotFoundError, PermissionError, json.JSONDecodeError) as e:
            print(f"Error in data_set_files: {e}")
            exit(1)
        return dataset

    def retrieve_dataset(self):
        search_results = []
        try:
            for data in tqdm(
                self.dataset.rag_questions, desc="DataSet", unit=" question"
            ):
                retrieved_sources = Retrieving("data/processed/").retrieve_source(
                    data.question, self.k
                )
                result_source = MinimalSearchResults(
                    question_id=data.question_id,
                    question=data.question,
                    retrieved_sources=retrieved_sources,
                )
                search_results.append(result_source)
            student_search_result = StudentSearchResults(
                search_results=search_results, k=self.k
            )
        except ValidationError as e:
            for error in e.errors():
                print(f"Error retrieval dataset: {error['msg']}")
                exit(1)
        return student_search_result.model_dump()
