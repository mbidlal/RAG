from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path

split = RecursiveCharacterTextSplitter(chunk_size = 15, chunk_overlap = 0 , keep_separator=True, strip_whitespace=False)

link = Path("src/chunking/CODE_OF_CONDUCT.md")
text = link.read_text(encoding="utf-8", errors="replace")

# result = split.split_text(text)
# print([len(res) for res in result])



content = split.create_documents([text])
for doc in content:
    print(len(doc.page_content), end=" ")

# print(repr(content))


