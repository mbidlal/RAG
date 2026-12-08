from typing import List, Dict
from src.models import MinimalSource
from pathlib import Path
import re
from collections import Counter
from tqdm import tqdm

STOP_WORDS = {
    "an", "and", "are", "as", "at", "be", "but",
    "by", "for", "if", "in", "into", "is", "it",
    "no", "not", "of", "on", "or", "such", "that",
    "the", "their", "then", "there", "these", "they",
    "this", "to", "was", "will", "with", "so", "nor",
    "yet", "because", "until", "while", "though",
    "although", "about", "against", "between", "through",
    "during", "before", "after", "above", "below", "up",
    "down", "out", "off", "over", "under", "me", "my",
    "myself", "we", "our", "ours", "ourselves", "you",
    "your", "yours", "yourself", "yourselves", "he", "him",
    "his", "himself", "she", "her", "hers", "herself",
    "its", "itself", "them", "theirs", "themselves",
    "what", "which", "who", "whom", "those", "am", "were",
    "been", "being", "have", "has", "had", "having", "do",
    "does", "did", "doing", "would", "should", "could",
    "ought", "may", "might", "must", "shall", "very",
    "also", "just", "now", "here", "when", "where", "why",
    "how", "all", "any", "both", "each", "few", "more",
    "most", "other", "some", "only", "own", "same", "than"
}
class Tokenize:
    def extract_tokens(self, text: str) -> List[str]:
        pattern = r"[A-Z]+(?=[A-Z][a-z]|$)|[A-Z]?[a-z]+|[0-9]+|[A-Z]+"
        chunk = re.findall(pattern, text)
        tokens = [
            word.lower()
            for word in chunk
            if word.lower() not in STOP_WORDS and len(word) > 1
        ]
        return tokens

    def create_tokenize_source(
        self, result_source: List[MinimalSource]
    ) -> List[List[str]]:
        chunks: List[List[str]] = []

        for source in tqdm(result_source, desc="Tokenizing", unit=" chunk"):
            chunk = self.extract_tokens(source)
            chunks.append(chunk)
        return chunks

    def create_vocabulary(self, corpus_tokenize: List[List[str]]):
        vocabulary = {}
        token_id = 0
        for doc in corpus_tokenize:
            for token in doc:
                if token not in vocabulary:
                    vocabulary[token] = token_id
                    token_id += 1
        return vocabulary
    
    def create_inverted_index(self, vocabulary, corpus_tokenize):
        inverted_index = []
        for token_id, token in enumerate(vocabulary):
            for doc in corpus_tokenize:
                print(token)
                print(doc)
                term_freq = doc.count(token)
                print(term_freq)
                exit(0)
        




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
