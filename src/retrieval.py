from src.file_manager import read_file, validate_data
from src.models import MinimalSource
from src.indexing.tokenizing import Tokenize
from typing import List, Dict, Any, Tuple


class Retrieving:
    def __init__(self, input_dir: str):
        self.input_dir = input_dir
        self.index_sources, self.inverted_index = self.load_data()

    def load_data(self) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:

        # load index chunk from json file
        index_file_path = self.input_dir + "/index.json"
        index_sources: List[Dict[str, Any]] = []

        index_data = read_file(index_file_path, "Retrieving")
        for source_data in index_data:
            minimal_source = validate_data(
                source_data, MinimalSource, "Retrieving")
            index_sources.append(dict(minimal_source))

        # load inverted_index from json file
        inverted_file_path = self.input_dir + "/inverted_index.json"
        inverted_index = read_file(inverted_file_path, "Rerieving")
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

    def get_top_k(self, docs_scores: Dict[str, float], k: int
                  ) -> List[Tuple[str, float]]:

        return sorted(
            docs_scores.items(), key=lambda item: item[1], reverse=True)[:k]

    def retrieve_source(self, query: str, k: int) -> List[MinimalSource]:
        query_tokens = Tokenize().extract_tokens(query)
        chunks_scores = self.calculate_bm25_scores(query_tokens)
        top_k = self.get_top_k(chunks_scores, k)
        result_source: List[MinimalSource] = []
        for id, _ in top_k:
            result_source.append(MinimalSource(**self.index_sources[int(id)]))
        return result_source
