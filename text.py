import bm25s
from src.indexing.tokenizing import Tokenize
from src.indexing.bm25 import BM25
import uuid
from pydantic import BaseModel
from typing import List

# corpus = [
#     "cat dog animal",
#     "feline pet",
#     "python programming"
# ]

# tokenizer = bm25s.tokenization.Tokenizer()
# corpus_tokens = tokenizer.tokenize(corpus)
# print(corpus_tokens)
# retriever = bm25s.BM25()
# retriever.index(corpus_tokens)

# vocab = tokenizer.get_vocab_dict()
# for word, token_id in vocab.items():
#     scores = retriever.get_scores([token_id])

#     print(f"Token: {word}")
#     print(f"ID: {token_id}")
#     print(f"Scores: {scores}")
#     print("-" * 30)


#  corpus_tokens = Tokenize().create_
# print(uuid.uuid4())tokenize_source(corpus)
# tf =  Tokenize().calculate_tf(corpus_tokens)
# df = Tokenize().calculate_df(corpus_tokens)
# bm = BM25(tf, df, corpus_tokens).index_token("dd")
# print(bm)
class L1(BaseModel):
    id:int
    quetion:str
class L2(L1):
    answer:str

class Info(BaseModel):
    res: List[L1 | L2]

objl1= L1(id=1, quetion="what is mean llm?")
objl2= L2(id=1, quetion="what is mean llm?", answer="llm is")

inf = Info(res=[objl1, objl2])
print(inf.res)