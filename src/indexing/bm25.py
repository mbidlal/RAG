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

# from typing import List, Dict, Any
# from tqdm import tqdm
# from collections import Counter
# import math


# class BM25:
#     def __init__(self, chunks, b=0.75, k=1.5):
#         self.chunks = chunks
#         self.t_freq = self.calculate_tf()
#         self.d_freq = self.calculate_df()
#         self.n_docs = len(chunks)
#         self.b = b
#         self.k = k
#         self.avgld = sum(len(chunk) for chunk in self.chunks) / self.n_docs

#     def calculate_IDF(self, token) -> float:
#         docsNot_in = self.n_docs - self.d_freq[token] + 0.5
#         df_smooth = self.d_freq[token] + 0.5

#         idf = math.log(1 + (docsNot_in / df_smooth))
#         return round(idf, 9)

#     # def create_inverted_index(self):
#     #     inverted_index = {}
#     #     for id_doc, chunk in enumerate(self.chunks):
#     #         for token in chunk:
#     #             if token not in inverted_index:
#     #                 inverted_index[token] = {}
#     #             if id_doc not in inverted_index[token]:
#     #                 inverted_index[token][id_doc] = 0
#     #             inverted_index[token][id_doc] += 1
#     #     for token, value in inverted_index.items(): 
#     #         value["idf"] = self.calculate_IDF(len(value))
#     #     return inverted_index

#     def calculate_tf(self) -> List[Counter]:
#         """
#         Calculate Term Frequency how many times a token
#         appears in a single document

#         Args:
#             chunks: list of documents, each document is a list of tokens

#         Return:
#             term_freq: list of conter where each counter maps a token
#             to its frequency in the corresponding document.
#         """
#         term_freq = [Counter(chunk) for chunk in self.chunks]
#         return term_freq

#     def calculate_df(self) -> Counter[str]:
#         """
#         Documment Frequency how many different document contain a token
#         Args:
#             chunks: list of documents, each document is a list of tokens
#         Return:
#             doc_freq: dictionary mapping each token to the number of documents
#             it which it apears.
#         """
#         doc_freq: Counter = Counter()
#         for chunk in self.chunks:
#             doc_freq.update(set(chunk))
#         return doc_freq

#     def calculate_TF(self, token, chunk, id_docs):
#         length_norm = (1 - self.b) + (self.b * (len(chunk) / self.avgld))
#         tf_doc = self.t_freq[id_docs][token]
#         tf = tf_doc / (tf_doc + self.k * (length_norm))

#         return tf

#     def index_token(self, path_index: str) -> List[Dict[str, float]]:

#         indexing: List[Dict[str, float]] = []
#         id = 0
#         for chunk in tqdm(self.chunks, desc="indexing", unit=" chunk"):
#             token_index = {}
#             for token in set(chunk):
#                 idf = self.calculate_IDF(token)
#                 tf = self.calculate_TF(token, chunk, id)
#                 bm25 = idf * tf
#                 score = round(bm25, 8)
#                 token_index[token] = score
#             indexing.append(token_index)
#             id += 1
#         print(f"Ingestion complet! Indexed {self.n_docs} chunks under {path_index}")
#         return indexing

