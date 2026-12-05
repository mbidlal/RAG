from typing import List, Dict
import math
from tqdm import tqdm
import time
import logging

class BM25:
    def __init__(self, t_freq, d_freq, chunks, b=0.75, k=1.5):
        self.t_freq = t_freq
        self.d_freq = d_freq
        self.n_docs = len(chunks)
        self.b = b
        self.k = k
        self.chunks = chunks
        self.avgld = sum(len(chunk) for chunk in self.chunks) / self.n_docs

    def calculate_IDF(self, token):
        df_token = self.d_freq[token]
        docsNot_in = self.n_docs - df_token + 0.5
        df_smooth = df_token + 0.5

        idf = math.log(1 + (docsNot_in / df_smooth))
        return idf

    def calculate_TF(self, token, chunk, id_docs):
        length_norm = (1 - self.b) + (self.b * (len(chunk) / self.avgld))

        tf_doc = self.t_freq[id_docs][token]
        tf = tf_doc / (tf_doc + self.k * (length_norm))

        return tf

    def index_token(self, path_index: str) -> List[Dict[str, float]]:

        indexing: List[Dict[str, float]] = []
        id = 0
        for chunk in tqdm(self.chunks, desc="indexing", unit=" chunk"):
            unique_chunk = set(chunk)
            token_index = {}
            for token in unique_chunk:
                start = time.perf_counter()
                idf = self.calculate_IDF(token)
                print(f"IDF processing {time.perf_counter() - start}")
                start = time.perf_counter()
                tf = self.calculate_TF(token, chunk, id)
                print(f"TF processing {time.perf_counter() - start}")
                bm25 = idf * tf
                score = round(bm25, 8)
                token_index[token] = score
            indexing.append(token_index)
            id += 1
        print(f"Ingestion complet! Indexed {(self.n_docs)} chunks under {path_index}")
        return indexing
