# import json
# from pydantic import ValidationError
# from typing import List, Dict, Any, Tuple
# from src.models import MinimalSource
# from src.indexing.tokenizing import Tokenize
# from src.indexing.bm25 import BM25


# class Retrieving:
#     def __init__(self, input_dir: str):
#         self.input_dir = input_dir
#         self.index_sources, self.inverted_index = self.load_data()

#     def load_data(self) -> Tuple[List[Dict[str, Any]], List[Dict[str, float]]]:
#         try:
#             # load index chunk from json file
#             index_file_path = self.input_dir + "/index.json"
#             with open(index_file_path, "r") as f:
#                 index_data = json.load(f)
#                 index_sources: List[Dict[str, Any]] = []
#                 for source_data in index_data:
#                     minimal_source = MinimalSource(**source_data)
#                     index_sources.append(dict(minimal_source))

#             # load score bm25 from json file
#             inverted_file_path = self.input_dir + "/.json"
#             with open(inverted_file_path, "r") as f:
#                 inverted_index: List[Dict[str, Any]] = json.load(f)
#         except ValidationError as e:
#             for error in e.errors():
#                 print(f"Error: {error['msg']}")
#                 exit(1)
#         except (FileNotFoundError, PermissionError, json.JSONDecodeError) as e:
#             print(f"Error: {e}")
#             exit(1)
#         return (index_sources, inverted_index)

#     def calculate_bm25_scores(self, query_tokens) -> List[Tuple[int, float]]:

#         chunks_scores: List[Tuple[int, float]] = []
#         for token in query_tokens:
#             if token in self.inverted_index:
#                 idf = self.inverted_index[token]["idf"]
#                 for doc_id, values in self.inverted_index[token].items():
#                     if doc_id == "idf":
#                         continue
#                     bm25 =  values["tf"] * idf
#                     score = round(bm25, 8)
#                     chunks_scores.append((int(doc_id), score))               
#         return chunks_scores

#     def get_top_k(self, chunks_scores, k:int) -> List[Tuple[int, float]]:
#         return sorted(chunks_scores, key=lambda chunk: chunk[1], reverse=True)[:k]

#     def retrieve_source(self, query:str, k: int):
#         query_tokens = Tokenize().extract_tokens(query)
#         chunks_scores = self.calculate_bm25_scores(query_tokens)
#         top_k = self.get_top_k(chunks_scores, k)
#         result_source = []
#         for id, _ in top_k:
#             result_source.append(MinimalSource(**self.index_sources[id]))
#         return result_source

import json
from src.models import MinimalSource
from pydantic import ValidationError
from typing import List, Dict, Any, Tuple
from .models import MinimalSource
from.indexing.tokenizing import Tokenize


class Retrieving:
    def __init__(self, input_dir: str):
        self.input_dir = input_dir
        self.index_sources, self.bm25_data = self.load_data()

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
            bm25_file_path = self.input_dir + "/bm25.json"
            with open(bm25_file_path, "r") as f:
                bm25_data: List[Dict[str, float]] = json.load(f)
        except ValidationError as e:
            for error in e.errors():
                print(f"Error: {error['msg']}")
                exit(1)
        # except FileNotFoundError as e:
        #     print(f"Error: {e}")
        #     exit(1)
        return (index_sources, bm25_data)

    def calculate_chunk_scores(self, query_tokens) -> List[Tuple[int, float]]:

        chunks_scores: List[Tuple[int, float]] = []
        for id, chunk in enumerate(self.bm25_data):
            chunk_score: int = 0
            for query_t in query_tokens:
                if query_t in chunk:
                    chunk_score += chunk[query_t]
            chunks_scores.append((id, chunk_score))
        return chunks_scores

    def get_top_k(self, chunks_scores, k:int) -> List[Tuple[int, float]]:
        return sorted(chunks_scores, key=lambda chunk: chunk[1], reverse=True)[:k]

    def retrieve_source(self, query:str, k: int):
        query_tokens = Tokenize().extract_tokens(query)
        chunks_scores = self.calculate_chunk_scores(query_tokens)
        top_k = self.get_top_k(chunks_scores, k)
        result_source = []
        for id, _ in top_k:
            result_source.append(MinimalSource(**self.index_sources[id]))
        return result_source
