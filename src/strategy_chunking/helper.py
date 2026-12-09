from typing import List, Dict, Any

class ChunkHelper:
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
        self, text: str, piece_split: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Create documents with the position of each chunk in the text.

        Args:
            text: Original text used to create the chunks.
            piece_split:

        Returns:
           documents: A list of dictionaries containing each chunk
           and its start and end indexes.
        """

        chunks = self.merge_splits(piece_split)
        documents: List[Dict[str, Any]] = []
        offset = 0
        for chunk in chunks:
            start_index = text.find(chunk, offset)
            end_index = start_index + (len(chunk) - 1)
            documents.append(
                {"chunk": chunk, "start_index": start_index, "end_index": end_index}
            )
            offset = start_index + len(chunk)
        return documents

    def create_documents(self, text: str) -> List[Dict[str, Any]]:
        """
        Create documents from the given text.

        Args:
            text: Original text to process.

        Returns:
            A list of documents containing chunks and their positions.
        """
        piece_split = self.split_text(text)
        documents: List[Dict[str, Any]] = self.position_tracking(text, piece_split)
        return documents
