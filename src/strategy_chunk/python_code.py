from typing import List, Dict, Any
from .helper import ChunkHelper


class PythonCode(ChunkHelper):
    """
    Split python code into fixe_size chunk.
    """
    
    def __init__(self, chunk_size: int) -> None:
        """
        Initialize the chunk size.
        
        Args:
            chunk_size: Maximum size of each chunk.
        
        Return:
            None
        """
        super().__init__(chunk_size)

    def split_fixed_size(self, code: str) -> List[str]:
        """
        Split code into chunks of a fixed size.
        
        Args:
            code: python source code.

        return:
            list_split: list of code chunks.

        """
        list_split:List[str] = []
        
        while len(code) > self.chunk_size:
            list_split.append(code[: self.chunk_size])
            code = code[self.chunk_size :]
        if code:
            list_split.append(code)
        return list_split

    def create_documents(self, code: str) -> List[Dict[str, Any]]:
        """
        Create chunks and track thier positions.
        
        Args:
            code: python source code.
        
        Return:
            documents: Chunks with thier positions. 
        """
        piece_split = self.split_fixed_size(code)
        documents: List[Dict[str, Any]] = self.position_tracking(code, piece_split)
        return documents
