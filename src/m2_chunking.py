from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_text_splitters import PythonCodeTextSplitter
from .models import MinimalSource
from typing import List, Dict
from tqdm import tqdm
from pathlib import Path
import json
import os
from src.extraction import extract_files

class DocumentChunker:
    def __init__(self, max_chunk_size: int, path_data: str):
        self.max_chunk_size: int = max_chunk_size 
        self.path_data = path_data
 

    def chunks(self) -> List[Dict[str, str]]:

        data = extract_files(self.path_data)
        result_source = []
        """stop here"""

        for d in tqdm(data, desc="chunking", unit=" files"):
            path = d["link"]
            suffix = d["suffix"]
            content = d["file_content"]

            if suffix in (".txt", ".md"):
                splitter = RecursiveCharacterTextSplitter(
                    chunk_size=max_chunk_size,
                    chunk_overlap=int(max_chunk_size * 0.1),
                    add_start_index=True,
                )
            elif suffix == ".py":
                splitter = PythonCodeTextSplitter(
                    chunk_size=max_chunk_size,
                    chunk_overlap=int(max_chunk_size * 0.1),
                    add_start_index=True,
                )
            document = splitter.create_documents([content])
            for doc in (document):
                source = {
                    "file_path":
                    path, 
                    "first_char":
                    doc.metadata["start_index"],
                    "last_char":
                    (doc.metadata["start_index"] + len(doc.page_content)) - 1,
                    "page_content":
                    doc.page_content
                }
                result_source.append(source)
        return result_source

    def minimal_source(
            self, result_source: List[Dict[str, str]]) -> List[MinimalSource]:

        min_source = []

        for s in result_source:
            m_source = MinimalSource(file_path=s["file_path"],
                                     first_character_index=s["first_char"],
                                     last_character_index=s["last_char"])
            min_source.append(m_source)
        return min_source

    def output_json(self, result_source):
        output_dir = Path("data/processed")

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        output_file = output_dir / "source.json"
        with open(output_file, "w") as f:
            json.dump(result_source, f, indent=4)

    def index(self, max_chunk_size: int = 2000, path_data: str = "data/raw"):
        result = []
        result_source = self.chunks(max_chunk_size, path_data)
        m_source = self.minimal_source(result_source)

        for source in m_source:
            path = source.file_path
            first_char = source.first_character_index
            last_char = source.last_character_index
            with open(path, 'r') as f:
                content = f.read(first_char - last_char + 1)
            result.append({"file_path":path,
                           "first_character_index":first_char,
                           "last_character_index":last_char,
                           "content": content})
        self.output_json(result)
        
