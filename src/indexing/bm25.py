from typing import List, Dict, Any
from tqdm import tqdm
import math


class BM25:
    def __init__(self, b=0.75, k=1.5):
        self.b = b
        self.k = k

    def calculate_IDF(self, n_docs: int, df_token: int) -> float:
        docsNot_in = n_docs - df_token + 0.5
        df_smooth = df_token + 0.5
        idf = math.log(1 + (docsNot_in / df_smooth))
        return round(idf, 9)

    def calculate_TF(self, d_l: int, avgld: float, tf_doc: int):
        length_norm = (1 - self.b) + (self.b * (d_l / avgld))
        tf = tf_doc / (tf_doc + self.k * (length_norm))
        return tf

    def create_inverted_index(
        self, corpus: List[List[str]], path_index: str
    ) -> Dict[str, Any]:

        n_docs = len(corpus)
        #if n_docs == 0 raise error 
        avgld = sum(len(doc) for doc in corpus) / n_docs
        inverted_index = {}

        # build tf_raw
        for id_doc, doc in enumerate(corpus):
            for token in doc:
                if token not in inverted_index:
                    inverted_index[token] = {}
                if id_doc not in inverted_index[token]:
                    inverted_index[token][id_doc] = {}
                    inverted_index[token][id_doc]["tf_raw"] = 0
                inverted_index[token][id_doc]["tf_raw"] += 1

        # calcule tf_component and idf_doc
        for token, docs in tqdm(
            inverted_index.items(), desc="Inverted_index", unit=" token"
        ):
            df = len(docs)
            for doc_id, value in docs.items():
                d_l = len(corpus[doc_id])
                value["tf"] = self.calculate_TF(d_l, avgld, value["tf_raw"])
            docs["idf"] = self.calculate_IDF(n_docs, df)
        print(f"Ingestion complet! Indexed {n_docs} chunks under {path_index}")
        return inverted_index
