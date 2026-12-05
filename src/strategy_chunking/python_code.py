from pathlib import Path
from typing import List, Dict, Any
from src.strategy_chunking.recursive_character import RecursiveTextSplitter


class PythonCode(RecursiveTextSplitter):
    def __init__(self, chunk_size: int) -> None:
        self.chunk_size = chunk_size

    def split_fix_chunk(self, text: str) -> List[str]:
        list_split:List[str] = []
        
        while len(text) > self.chunk_size:
            list_split.append(text[: self.chunk_size])
            text = text[self.chunk_size :]
        if text:
            list_split.append(text)
        return list_split

    def create_documents(self, code: str) -> List[Dict[str, Any]]:
        piece_split = self.split_fix_chunk(code)
        documents: List[Dict[str, Any]] = self.position_tracking(code, piece_split)
        return documents
