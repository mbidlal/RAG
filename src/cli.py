from pathlib import Path

from src.indexing.chunking import DocumentChunker
from src.indexing.tokenizing import Tokenize
from src.indexing.bm25 import BM25
from src.retrieval import Retrieving
from src.models import MinimalSource,  StudentSearchResults
from src.search_dataset import SearchDataset
from src.augmentation import Augmentation
from src.generation import AnswerGeneration
from typing import List, Dict
import json
import os


class Cli:
    def __init__(self):
        self.tokenizing = Tokenize()

    def index(
        self,
        max_chunk_size: int = 2000,
        data_path: str = "data/raw",
        output_dir: str = "data/processed/",
    ):
        try:
            if max_chunk_size <= 0:
                raise ValueError(
                    "Error: max_chunk_size must be greater than 0"
                    )

            chunking = DocumentChunker(max_chunk_size, data_path, output_dir)
            result_source: List[MinimalSource] = chunking.create_chunks()
            corpus_tokenize: List[List[str]] = self.tokenizing.create_tokenize_source(
                result_source
            )
            self.bm25 = BM25()
            inverted_index = self.bm25.create_inverted_index(
                corpus_tokenize, output_dir
            )
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
            inverted_file = output_dir + "/inverted_index.json"
            with open(inverted_file, "w") as f:
                json.dump(inverted_index, f, indent=2)

        except ValueError as e:
            print(e)
            exit(1)
        except (FileNotFoundError, PermissionError, json.JSONDecodeError) as e:
            print(f"Error index part: file inverted index {e}")
            exit(1)

    def search(
        self,
        query: str = "WHAT IS LLM?",
        k: int = 1,
        index_path: str = "data/processed/",
    ):
        try:
            if not query:
                raise ValueError("query must be not empty")
            if k <= 0:
                raise ValueError("K must be greater than 0.")
        except ValueError as e:
            print(f"Error search part: {e}")
            exit(1)
        retrieve = Retrieving(index_path)
        source_data: List[MinimalSource] = retrieve.retrieve_source(query, k)
        for source in source_data:
            print(
                f"{source.file_path} [{source.first_character_index}: {source.last_character_index}]"
            )

    def search_datase(
        self,
        dataset_path: str = "data/data_set/AnsweredQuestions/dataset_docs_public.json",
        k: int = 10,
        save_directory: str = "data/output/search_results/UnansweredQuestions",
        index_path: str = "data/processed/",
    ):
        try:

            search_dataset = SearchDataset(dataset_path, k, save_directory, index_path)
            search_results = search_dataset.retrieve_dataset()
            result_student =  StudentSearchResults(search_results=search_results, k=k).model_dump()
            if save_directory:
                os.makedirs(save_directory, exist_ok=True)

            file = Path(dataset_path).parts[-1]
            output_file = save_directory + f"/{file}"
            with open(output_file, "w") as f:
                json.dump(result_student, f, indent=2)

        except (FileNotFoundError, PermissionError, json.JSONDecodeError) as e:
            print(e)

    def answer(
            self,
            query: str = "WHAT IS LLM?",
            k: int = 1,
            index_path: str = "data/processed/",
        ):  
        try:
            if not query:
                raise ValueError("query must be not empty")
            if k <= 0:
                raise ValueError("K must be greater than 0.")
            
            retrieve = Retrieving(index_path)
            retrieved_chunks: List[MinimalSource] = retrieve.retrieve_source(query, k)
            prompt = Augmentation(retrieved_chunks).prompt
            anser_generation = AnswerGeneration()
            anser_generation.generate_answer(query, prompt)
            
        except ValueError as e:
            print(f"Erorr: {e}")
            exit(1)
    
