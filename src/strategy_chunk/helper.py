from typing import List, Dict, Any


class ChunkHelper:

    def __init__(self, chunk_size: int) -> None:
        """
        Initialize the chunk size.

        Args:
            chunk_size: Maximum size of each chunk.

        Return:
            None
        """
        self.chunk_size = chunk_size

    def merge_splits(self, piece_split: List[str]) -> List[str]:
        """
        Merge small pieces into chunks up to the chunk size.

        Args:
            piece_split: list of chunks spliting

        Returns:
            list_chunk: A list of merged text chunks.
        """

        list_chunk = []
        chunk = ""
        if len(piece_split) == 1:
            return piece_split

        for pice in piece_split:
            if len(chunk + pice) <= self.chunk_size:
                chunk += pice
            else:
                list_chunk.append(chunk)
                chunk = pice

        if chunk:
            list_chunk.append(chunk)
        return list_chunk

    def position_tracking(
        self, text: str, path: str, piece_split: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Create documents with the position of each chunk in the text.

        Args:
            text: Original text used to create the chunks.
            piece_split: list of chunks spliting

        Returns:
           documents: A list of dictionaries containing each chunk
           and its start and end indexes.
        """

        chunks = self.merge_splits(piece_split)
        documents: List[Dict[str, Any]] = []
        offset = 0
        for chunk in chunks:
            start_index = text.find(chunk, offset)
            end_index = start_index + len(chunk)
            documents.append(
                {
                    "file_path": path,
                    "first_character_index": start_index,
                    "last_character_index": end_index,
                    "content": chunk,
                }
            )
            offset = end_index
        return documents
