from pathlib import Path

from src.indexing.chunking import DocumentChunker
from src.indexing.tokenizing import Tokenize
from src.indexing.bm25 import BM25
from src.retrieval import Retrieving
from src.models import (
    MinimalSource,
    StudentSearchResults,
    MinimalSearchResults,
    MinimalAnswer,
    StudentSearchResultsAndAnswer,
    RagDataset,
)
from src.search_dataset import SearchDataset
from src.augmentation import Augmentation
from src.generation import AnswerGeneration
from src.evaluation import Evaluate
from pydantic import ValidationError
from tqdm import tqdm
from typing import Dict, List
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
                raise ValueError("Error: max_chunk_size must be greater than 0")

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

    def search_dataset(
        self,
        dataset_path: str = "data/dataset/AnsweredQuestions/dataset_docs_public.json",
        k: int = 10,
        save_directory: str = "data/output/search_results/UnansweredQuestions",
        index_path: str = "data/processed/",
    ):
        try:

            search_dataset = SearchDataset(dataset_path, k, save_directory, index_path)
            search_results = search_dataset.retrieve_dataset()
            result_student = StudentSearchResults(
                search_results=search_results, k=k
            ).model_dump()
            if save_directory:
                os.makedirs(save_directory, exist_ok=True)

            file = Path(dataset_path).parts[-1]
            output_file = save_directory + f"/{file}"
            print(output_file)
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
            answer_generation = AnswerGeneration().generate_answer(query, prompt)
            print(f"Answer: {answer_generation}")

        except ValueError as e:
            print(f"Erorr: {e}")
            exit(1)

    def answer_dataset(self, student_search_results_path: str, save_directory: str):
        try:
            with open(student_search_results_path, "r") as f:
                student_search_results = json.load(f)
                validated_results: StudentSearchResults = (
                    StudentSearchResults.model_validate(student_search_results)
                )
            search_results: MinimalSearchResults = validated_results.search_results

            top_k = validated_results.k
            generate = AnswerGeneration()
            answers = []
            for student_result in tqdm(
                search_results, desc="AnswerDataset", unit=" question"
            ):
                retrieved_chunks = student_result.retrieved_sources
                query = student_result.question
                prompt = Augmentation(retrieved_chunks).prompt
                answer = generate.generate_answer(query, prompt)
                answers.append(
                    MinimalAnswer(**student_result.model_dump(), answer=answer)
                )
            student_result_answer = StudentSearchResultsAndAnswer(
                search_results=answers, k=top_k
            )
            if save_directory:
                os.makedirs(save_directory, exist_ok=True)
            output_file = save_directory + "/student_result_answer.json"
            with open(output_file, "w") as f:
                json.dump(student_result_answer, f)
        except (FileNotFoundError, PermissionError, json.JSONDecodeError) as e:
            print(f"Error in anser_dataset file: {e}")
        except ValidationError as e:
            for error in e.errors():
                print(
                    f"Error in anser_dataset validated_results: {error['msg']} {error['type']}"
                )
                exit(1)

    def evaluate(self, student_search_results_path: str, dataset_path: str):
        try:
            with open(student_search_results_path, "r") as f:
                student_results = json.load(f)
                valid_student_res = StudentSearchResults.model_validate(
                    student_results
                ).search_results
            with open(dataset_path, "r") as f:
                dataset = json.load(f)
                valid_dataset = RagDataset.model_validate(dataset).rag_questions
            scores: Dict[int, float] = Evaluate().calculate_recall(
                valid_dataset, valid_student_res
            )
            print(f"Total number of questions: {len(valid_dataset)}")
            print(
                f"Total number of questions with student sources: {len(valid_student_res)}"
            )
            print("Evaluation Results")
            print("=" * 40)
            for k, score in scores.items():
                print(
                    f"Recall@{k}: {(score / (len(valid_dataset))):.3f} ({((score / (len(valid_dataset))) * 100):.1f}%)"
                )

        except (FileNotFoundError, PermissionError, json.JSONDecodeError) as e:
            print(f"Error in evaluate file: {e}")
        except ValidationError as e:
            for error in e.errors():
                print(f"Error in evaluate validated_results: {error}")
                exit(1)
