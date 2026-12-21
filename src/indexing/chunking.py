from src.extraction import extract_files
from src.strategy_chunk.recursive_character import RecursiveTextSplitter
from src.strategy_chunk.python_code import PythonCode
from src.models import MinimalSource
from typing import List, Dict, Any
from pydantic import ValidationError
from tqdm import tqdm
import json
import os


class DocumentChunker:
    """
    Create chunks from files and save the index.
    """

    def __init__(self, max_chunk: int, data_path: str, output_dir: str) -> None:
        """
        Initialize the document chunker

        Args:
            max_chunk: Maximum size of each chunk
            data_path: Path to the directory containing the files
        """
        self.max_chunk = max_chunk
        self.data_path = data_path
        self.output_dir = output_dir

    def save_index(self, source_result: List[MinimalSource]) -> None:
        """
        save validated source chunks as Json.

        Returns:
            None
        """
        try:
            if self.output_dir:
                os.makedirs(self.output_dir, exist_ok=True)
            

            output_file = self.output_dir + "/index.json"
            index_result = [source.model_dump() for source in source_result]
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(index_result, f, ensure_ascii= False, indent=2)

        except (FileNotFoundError, PermissionError, json.JSONDecodeError) as e:
            print(f"Error: file indexing {e}")

    def create_chunks(self) -> List[MinimalSource]:
        """
        create chunks from files and store their source inforamtion.

        Returns:
            source_result: A List of MinimalSource objects
        """

        data: List[Dict[str, Any]] = extract_files(self.data_path)
        source_result = []

        for d_line in tqdm(data, desc="Chunking", unit=" file"):
            path = d_line["link"]
            suffix: str = d_line["suffix"]
            content: str = d_line["file_content"]
            if suffix in [".txt", ".md"]:
                splitter = RecursiveTextSplitter(self.max_chunk)
            elif suffix == ".py":
                splitter = PythonCode(self.max_chunk)
            else:
                continue
            documents = splitter.create_documents(content)
            for doc in documents:
                try:
                    source_result.append(
                        MinimalSource(
                            file_path=path,
                            first_character_index=doc["start_index"],
                            last_character_index=doc["end_index"],
                            content=doc["chunk"],
                        )
                    )
                except ValidationError as e:
                    for error in e.errors():
                        print(f"Error Input Files : {error['msg']}")
                        exit(1)
        self.save_index(source_result)
        return source_result
