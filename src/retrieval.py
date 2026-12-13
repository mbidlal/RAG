import json
from pydantic import ValidationError
from typing import List, Dict, Any, Tuple
from src.models import MinimalSource
from src.indexing.tokenizing import Tokenize
from src.indexing.bm25 import BM25


class Retrieving:
    def __init__(self, input_dir: str):
        self.input_dir = input_dir
        self.index_sources, self.inverted_index = self.load_data()

    def load_data(self) -> Tuple[List[Dict[str, Any]], List[Dict[str, float]]]:
        try:
            # load index chunk from json file
            index_file_path = self.input_dir + "/index.json"
            with open(index_file_path, "r") as f:
                index_data = json.load(f)
                index_sources: List[Dict[str, Any]] = []
                for source_data in index_data:
                    minimal_source = MinimalSource(**source_data)
                    index_sources.append(dict(minimal_source))

            # load score bm25 from json file
            inverted_file_path = self.input_dir + "/inverted_index.json"
            with open(inverted_file_path, "r") as f:
                inverted_index: List[Dict[str, Any]] = json.load(f)
        except ValidationError as e:
            for error in e.errors():
                print(f"Error: {error['msg']}")
                exit(1)
        except (FileNotFoundError, PermissionError, json.JSONDecodeError) as e:
            print(f"Error: {e}")
            exit(1)
        return (index_sources, inverted_index)

    def calculate_bm25_scores(self, query_tokens) -> List[Tuple[int, float]]:
        docs_scores = {}
        for query in query_tokens:
            if query in self.inverted_index:
                idf = self.inverted_index[query]["idf"]
                for doc_id, values in self.inverted_index[query].items():
                    if doc_id == "idf":
                        continue
                    if doc_id not in docs_scores:
                        docs_scores[doc_id] = 0
                    score = values["tf"] * idf
                    docs_scores[doc_id] += round(score, 8)
        return docs_scores
    def get_top_k(self, docs_scores: Dict[str, float], k:int) -> List[Tuple[str, float]]:
        return sorted(docs_scores.items(), key=lambda item: item[1], reverse=True)[:k]

    def retrieve_source(self, query:str, k: int):
        query_tokens = Tokenize().extract_tokens(query)
        chunks_scores = self.calculate_bm25_scores(query_tokens)
        top_k = self.get_top_k(chunks_scores, k)
        result_source = []
        for id, _ in top_k:
            result_source.append(MinimalSource(**self.index_sources[int(id)]))
        return result_source
