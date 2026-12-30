from src.file_manager import read_file, validate_data
from src.models import MinimalSource
from src.indexing.tokenizing import Tokenize
from typing import List, Dict, Any, Tuple


class Retrieving:
    """
    Retrieving the most relevant chunks using BM25 scores.
    """
    def __init__(self, index_dir: str) -> None:
        """
        Initialize the retriever and load the index data.

        Args:
            index_dir: Path to the directory containg the index files.

        Return:
            None
        """
        self.index_dir = index_dir
        self.index_sources, self.inverted_index = self.load_data()

    def load_data(self) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Load and validate the source chunks and inverted index.

        Return:
            index_sources, inverted_index : source chunks and inverted index.
        """

        # load index chunk from json file
        index_file_path = self.index_dir + "/index.json"
        index_sources: List[Dict[str, Any]] = []

        index_data = read_file(index_file_path, "Retrieving")
        for source_data in index_data:
            minimal_source = validate_data(
                source_data, MinimalSource, "Retrieving")
            index_sources.append(dict(minimal_source))

        # load inverted_index from json file
        inverted_file_path = self.index_dir + "/inverted_index.json"
        inverted_index = read_file(inverted_file_path, "Rerieving")
        return (index_sources, inverted_index)

    def calculate_bm25_scores(self, query_tokens: List[str]
                              ) -> Dict[str, float]:
        """
        Calculate BM25 scores for documents matching the query tokens.

        Args:
            query_tokens: List of tokens extracted from the query.

        Return:
            docs_scores: Document IDs and their BM25 scores.
        """
        docs_scores: Dict[str, float] = {}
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
        """
        Return the top k documents with the highest scores.

        Args:
            docs_scores: Document IDs and their scores.
            k: Maximum number of documents to return.

        Return:
            Top document IDs and their scores.
        """

        return sorted(
            docs_scores.items(), key=lambda item: item[1], reverse=True)[:k]

    def retrieve_source(self, query: str, k: int) -> List[MinimalSource]:
        """
        Retrieve the most relevant source chunks for a query.

        Args:
            query: Search query.
            k: Maximum number of documents to return.

        Return:
            result_source: Retrieved source chunks.
        """
        query_tokens: List[str] = Tokenize().extract_tokens(query)
        chunks_scores = self.calculate_bm25_scores(query_tokens)
        top_k = self.get_top_k(chunks_scores, k)
        result_source: List[MinimalSource] = []
        for id, _ in top_k:
            result_source.append(MinimalSource(**self.index_sources[int(id)]))
        return result_source
