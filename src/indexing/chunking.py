from src.file_manager import extract_files, validate_data, save_file
from src.strategy_chunk.recursive_character import RecursiveTextSplitter
from src.strategy_chunk.python_code import PythonCode
from src.models import MinimalSource
from typing import Any, List, Dict
from pydantic import BaseModel
from tqdm import tqdm


class DocumentChunker:
    """
    Create chunks from files and save the index.
    """

    def __init__(self, max_chunk: int, data_path: str, output_dir: str):
        """
        Initialize the document chunker.

        Args:
            max_chunk: Maximum size of each chunk.
            data_path: Path to the directory containing the files.
            output_dir: Directory where the index will be saved.
        """
        self.max_chunk = max_chunk
        self.data_path = data_path
        self.output_dir = output_dir

    def create_chunks(self) -> List[Dict[str, Any]]:
        """
        create chunks from files, validate them, and save the index.

        Returns:
            source_result: A List of validated source information.
        """

        data: List[Dict[str, str]] = extract_files(self.data_path)
        source_result: List[Dict[str, Any]] = []
        splitter: RecursiveTextSplitter | PythonCode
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
            documents = splitter.create_documents(content, path)
            for doc in documents:
                data_model: BaseModel = validate_data(
                    doc, MinimalSource, "chunking"
                    )
                source_result.append(data_model.model_dump())

        save_file(source_result, self.output_dir, "index.json", "chunking")
        return source_result
