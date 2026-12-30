from src.models import (
    MinimalSource,
    StudentSearchResults,
    MinimalAnswer,
    StudentSearchResultsAndAnswer,
    RagDataset,
    AnsweredQuestion
)
from src.indexing.chunking import DocumentChunker
from src.file_manager import read_file, validate_data, save_file
from src.indexing.tokenizing import Tokenize
from src.indexing.bm25 import BM25
from src.retrieval import Retrieving
from src.search_dataset import SearchDataset
from src.generation import AnswerGeneration
from src.evaluation import Evaluate
from tqdm import tqdm
from typing import Any, Dict, List
from pathlib import Path


class Cli:
    """
    Provide command-line commands for the RAG pipeline.
    """

    def index(
        self,
        max_chunk_size: int = 2000,
        index_path: str = "data/raw",
        output_dir: str = "data/processed/",
    ) -> None:
        """
        Create document chunks, Build the inverted index, and save it.

        Args:
            max_chunk_size: Maximum size of each chunk
            index_path: Path to the directory containing source.
            output_dir: Directory where index files will be saved.
        """
        if (
            not isinstance(max_chunk_size, int)
            or isinstance(max_chunk_size, bool)
            or max_chunk_size <= 0
        ):
            raise ValueError("Error: chunk_size must be greater than 0")

        chunking = DocumentChunker(max_chunk_size, index_path, output_dir)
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
        k: int = 10,
        index_path: str = "data/processed/",
    ) -> None:
        """
        Retrieve the most relevant source chunks for a query.

        Args:
            query: Search query.
            k: Number of source chunks to retrieve.
            index_path: Path to the index directory.
        """
        if not query:
            raise ValueError("query must be not empty")

        if not isinstance(k, int) or isinstance(k, bool) or k <= 0:
            raise ValueError("K must be greater than 0.")
        retrieve = Retrieving(index_path)
        source_data: List[MinimalSource] = retrieve.retrieve_source(
            str(query), k)
        if not source_data:
            raise ValueError("Query nonsensical")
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
        """
        Retrieve relevant source chunks for all dataset questions.

        Args:
            dataset_path: Path to dataset file.
            k: Number of source chunks to retrieve.
            save_directory: Directory where search results will be saved.
            index_path: Path to the index directory.
        """

        if not isinstance(k, int) or isinstance(k, bool) or k <= 0:
            raise ValueError("K must be greater than 0.")

        search_dataset = SearchDataset(dataset_path, k, save_directory,
                                       index_path)
        result_student = search_dataset.retrieve_dataset().model_dump()
        output_file = Path(dataset_path).parts[-1]
        save_file(result_student, save_directory, output_file,
                  "SaveSearchDataset")
        print(
            "Ingestion complet! Search_dataset under"
            f" {save_directory + f'/{output_file}'}"
        )

    def answer(
        self,
        query: str = "WHAT IS LLM?",
        k: int = 10,
        index_path: str = "data/processed/",
    ) -> None:
        """
        Generate an answer using the retrieved source chunks.
        Args:
            query: Search query.
            k: Number of source chunks to retrieve.
            index_path: Path to the index directory.
        """

        if not query:
            raise ValueError("query must be not empty")

        if not isinstance(k, int) or isinstance(k, bool) or k <= 0:
            raise ValueError("K must be greater than 0.")

        retrieve = Retrieving(index_path)
        retrieved_chunks = retrieve.retrieve_source(str(query), k)
        generate = AnswerGeneration()
        prompt = generate.Gere_context_windows(retrieved_chunks)
        answer_generation = generate.generate_answer(str(query), prompt)
        print(f"Answer: {answer_generation}")

    def answer_dataset(
        self, student_search_results_path: str, save_directory: str
    ) -> None:
        """
        Generate answers for all questions using retrieved source chunks.

        Args:
            student_search_results_path: Path to the search results file.
            save_directory: Directory where answers will be save.
        """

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
            prompt = generate.Gere_context_windows(retrieved_chunks)
            answer = generate.generate_answer(str(query), prompt)
            answers.append(MinimalAnswer(**student_result.model_dump(),
                                         answer=answer))
        student_res_answer = StudentSearchResultsAndAnswer(
            search_results=answers, k=top_k
        ).model_dump()
        output_file = "student_res_answer.json"
        save_file(student_res_answer, save_directory, output_file,
                  "Answer_dataset")

        print(
            "Ingestion complet! answer_dataset under"
            f" {save_directory + f'/{output_file}'}"
        )

    def evaluate(self, student_search_results_path: str,
                 dataset_path: str) -> None:
        """
        Evaluate retrieval performance using Recall@k.

        Args:
            student_search_results_path: Path to the search results file.
            dataset_path: Path to the original dataset file.
        """

        # load and valid the list of StudentSearchResults questions
        student_res = read_file(student_search_results_path, "Evaluate")
        valid_student_res = validate_data(
            student_res, StudentSearchResults, "Evaluate"
        ).search_results

        # load and valid RagDataset questions
        dataset = read_file(dataset_path, "Evaluate")
        valid_dataset = validate_data(dataset, RagDataset,
                                      "Evaluate").rag_questions
        # validate answer dataset
        valid_answer_dataset = [
            q for q in valid_dataset if isinstance(q, AnsweredQuestion)
        ]
        if not valid_answer_dataset:
            raise ValueError("Invalid data for dataset in field evaluate")

        # calculate scores recalls
        scores: Dict[int, float] = Evaluate().calculate_recall(
            valid_answer_dataset, valid_student_res
        )
        print(f"Total number of questions: {len(valid_dataset)}")
        print(
            "Total number of questions with student sources:"
            f" {len(valid_student_res)}"
        )
        print("Evaluation Results")
        print("=" * 40)
        for k, score in scores.items():
            print(
                f"Recall@{k}: {(score / (len(valid_dataset))):.3f} "
                f"({((score / (len(valid_dataset))) * 100):.1f}%)"
            )
