from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path

split = RecursiveCharacterTextSplitter(chunk_size = 2000, chunk_overlap = 0 , keep_separator=True, strip_whitespace=False, add_start_index = True)

link = Path("data/raw/vllm-0.10.1/README.md")
text = link.read_text(encoding="utf-8", errors="replace")


content = split.create_documents([text])
for doc in content:
    print({doc.page_content, doc.metadata["start_index"], doc.metadata["start_index"] + (len(doc.page_content)- 1)})

# print(repr(content))


