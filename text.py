import bm25s
from src.indexing.tokenizing import Tokenize
from src.indexing.bm25 import BM25

corpus = [
    "cat dog animal",
    "feline pet",
    "python programming"
]

tokenizer = bm25s.tokenization.Tokenizer()
corpus_tokens = tokenizer.tokenize(corpus)
print(corpus_tokens)
retriever = bm25s.BM25()
retriever.index(corpus_tokens)

vocab = tokenizer.get_vocab_dict()
for word, token_id in vocab.items():
    scores = retriever.get_scores([token_id])

    print(f"Token: {word}")
    print(f"ID: {token_id}")
    print(f"Scores: {scores}")
    print("-" * 30)


corpus_tokens = Tokenize().create_tokenize_source(corpus)
tf =  Tokenize().calculate_tf(corpus_tokens)
df = Tokenize().calculate_df(corpus_tokens)
bm = BM25(tf, df, corpus_tokens).index_token("dd")
print(bm)
