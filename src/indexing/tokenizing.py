from typing import List, Dict
from src.models import MinimalSource
from pathlib import Path
import re
from collections import Counter
from tqdm import tqdm


class Tokenize:
    def extract_tokens(self, text: str) -> List[str]:
        stop_word = Path("src/indexing/stop_words.txt").read_text().splitlines()
        pattern = r"[A-Z]+(?=[A-Z][a-z]|$)|[A-Z]?[a-z]+|[0-9]+|[A-Z]+"
        chunk = re.findall(pattern, text)
        tokens = [
            word.lower()
            for word in chunk
            if word.lower() not in stop_word and len(word) > 1
        ]
        return tokens

    def create_tokenize_source(
        self, result_source: List[MinimalSource]
    ) -> List[List[str]]:
        
        chunks: List[List[str]] = []

        for source in tqdm(result_source, desc="Tokenizing", unit=" chunk"):
            chunks.append(self.extract_tokens(source.content))
        return chunks

    def calculate_tf(self, chunks: List[List[str]]) -> List[Counter]:
        """
        Calculate Term Frequency how many times a token appears in a single document

        Args:
            chunks: list of documents, each document is a list of tokens

        Return:
            term_freq: list of conter where each counter maps a token
            to its frequency in the corresponding document.
        """
        term_freq: List[Counter] = []
        for chunk in chunks:
            tf = Counter(chunk)
            term_freq.append(tf)
        return term_freq

    def calculate_df(self, chunks: List[List[str]]) -> Dict[str, int]:
        """
        Documment Frequency how many different document contain a token
        Args:
            chunks: list of documents, each document is a list of tokens
        Return:
            doc_freq: dictionary mapping each token to the number of documents
            it which it apears.
        """
        doc_freq: dict = {}
        for chunk in chunks:
            unique_chunk = set(chunk)
            for token in unique_chunk:
                if token in doc_freq:
                    doc_freq[token] += 1
                else:
                    doc_freq[token] = 1
        return doc_freq
