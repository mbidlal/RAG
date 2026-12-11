from typing import List, Dict
from src.models import MinimalSource
from collections import Counter
from tqdm import tqdm

STOP_WORDS = {
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "but",
    "by",
    "for",
    "if",
    "in",
    "into",
    "is",
    "it",
    "no",
    "not",
    "of",
    "on",
    "or",
    "such",
    "that",
    "the",
    "their",
    "then",
    "there",
    "these",
    "they",
    "this",
    "to",
    "was",
    "will",
    "with",
    "so",
    "nor",
    "yet",
    "because",
    "until",
    "while",
    "though",
    "although",
    "about",
    "against",
    "between",
    "through",
    "during",
    "before",
    "after",
    "above",
    "below",
    "up",
    "down",
    "out",
    "off",
    "over",
    "under",
    "me",
    "my",
    "myself",
    "we",
    "our",
    "ours",
    "ourselves",
    "you",
    "your",
    "yours",
    "yourself",
    "yourselves",
    "he",
    "him",
    "his",
    "himself",
    "she",
    "her",
    "hers",
    "herself",
    "its",
    "itself",
    "them",
    "theirs",
    "themselves",
    "what",
    "which",
    "who",
    "whom",
    "those",
    "am",
    "were",
    "been",
    "being",
    "have",
    "has",
    "had",
    "having",
    "do",
    "does",
    "did",
    "doing",
    "would",
    "should",
    "could",
    "ought",
    "may",
    "might",
    "must",
    "shall",
    "very",
    "also",
    "just",
    "now",
    "here",
    "when",
    "where",
    "why",
    "how",
    "all",
    "any",
    "both",
    "each",
    "few",
    "more",
    "most",
    "other",
    "some",
    "only",
    "own",
    "same",
    "than",
}


class Tokenize:
    def clean_text(self, text: str)-> str:
        result = ""
        for char in text:
            if char.isalnum():
                result += char
            else:
                result += " "
        return result
   
    def extract_tokens(self, text: str) -> List[str]:
        clean_text = self.clean_text(text)
        chunk = clean_text.split()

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
            chunk = self.extract_tokens(source.content)
            chunks.append(chunk)
        return chunks
    
