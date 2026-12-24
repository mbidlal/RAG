from pathlib import Path

from src.indexing.chunking import DocumentChunker
from src.file_manager import read_file, validate_data, save_file
from src.indexing.tokenizing import Tokenize
from src.indexing.bm25 import BM25
from src.retrieval import Retrieving
from src.models import (
    MinimalSource,
    StudentSearchResults,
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
from typing import Any, Dict, List
import json
import os


class Cli:

    def index(
        self,
        chunk_size: int = 2000,
        index_path: str = "data/raw",
        output_dir: str = "data/processed/",
    ):

        if chunk_size <= 0:
            raise ValueError("Error: chunk_size must be greater than 0")

        chunking = DocumentChunker(chunk_size, index_path, output_dir)
        result_source: List[Dict[str, Any]] = chunking.create_chunks()

        corpus_tokenize = Tokenize().create_tokenize(result_source)
        inverted_index = BM25().create_inverted_index(corpus_tokenize)
        save_file(inverted_index, output_dir, "inverted_index.json", "index")
        print(
            f"Ingestion complet! Indexed {len(result_source)}"
            f" chunks under {output_dir}"
        )

    def search(
        self,
        query: str = "WHAT IS LLM?",
        k: int = 1,
        index_path: str = "data/processed/",
    ) -> None:
        if not query:
            raise ValueError("query must be not empty")
        if k <= 0:
            raise ValueError("K must be greater than 0.")
        retrieve = Retrieving(index_path)
        source_data: List[MinimalSource] = retrieve.retrieve_source(query, k)
        for source in source_data:
            print(
                f"{source.file_path} [{source.first_character_index}: "
                f"{source.last_character_index}]"
            )

    def search_dataset(
        self,
        dataset_path: str = (
            "data/dataset/AnsweredQuestions/dataset_docs_public.json"
        ),
        k: int = 10,
        save_directory: str = "data/output/search_results/UnansweredQuestions",
        index_path: str = "data/processed/",
    ) -> None:
        if k <= 0:
            raise ValueError("K must be greater than 0.")

        search_dataset = SearchDataset(dataset_path, k, save_directory,
                                       index_path)
        result_student = search_dataset.retrieve_dataset().model_dump()
        output_file = Path(dataset_path).parts[-1]
        save_file(
            result_student, save_directory, output_file, "SaveSearchDataset"
            )
        print("Ingestion complet! Search_dataset under"
              f" {save_directory + f'/{output_file}'}")

    def answer(
        self,
        query: str = "WHAT IS LLM?",
        k: int = 1,
        index_path: str = "data/processed/",
    ) -> None:
        if not query:
            raise ValueError("query must be not empty")
        if k <= 0:
            raise ValueError("K must be greater than 0.")

        retrieve = Retrieving(index_path)
        retrieved_chunks = retrieve.retrieve_source(query, k)
        prompt = Augmentation(retrieved_chunks).prompt
        answer_generation = AnswerGeneration().generate_answer(query, prompt)
        print(f"Answer: {answer_generation}")

    def answer_dataset(self, student_search_results_path: str,
                       save_directory: str) -> None:

        # load ana validate the list of StudentSearchResults
        student_search_res = read_file(student_search_results_path,
                                       "Answer_dataset")
        validated_results: StudentSearchResults = validate_data(
            student_search_res, StudentSearchResults, "Answer_dataset"
            )

        search_results = validated_results.search_results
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
        ).model_dump()
        output_file = "student_res_answer.json"
        save_file(student_result_answer, save_directory,
                  output_file, "Answer_dataset")

        print("Ingestion complet! answer_dataset under"
              f" {save_directory + f'/{output_file}'}")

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
