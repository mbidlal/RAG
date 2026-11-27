from pathlib import Path
from typing import List, Dict, Any


class RecursiveTextSplitter:
    """Split text into smaller chunks using recursive separators."""

    def __init__(
        self,
        chunk_size: int,
        separators: List[str] = ["\n\n", "\n", " ", ""],
    ):
        """Initialize the text splitter.

        Args:
            chunk_size: Maximum size of each chunk.
            separators: Separators used to split the text.
        """
        self.chunk_size = chunk_size
        self.separators = separators

    def choose_separator(self, text: str) -> str | None:
        """
        Choose the first suitable separator found in the text.

        Args:
            text: Text to check for separators.

        Returns:
            The first suitable separator, or None if no separator is found.
        """
        # Check each separator
        for separator in self.separators:
            # Check the separator appears more than once
            if separator in text and separator in text[len(separator):]:
                return separator
        return None

    def split_with_separator(self, text: str, separator: str) -> List[str]:
        """
        Split text using the given separator.

        Args:
            text: Text to split.
            separator: Separator used to split the text.

        Returns:
            A list of text parts with the separator kept.
        """
        # Split the text using the separator
        parts: List[str] = text.split(separator)

        # Add separator to each part
        if parts[0] == "":
            return [separator + part for part in parts[1:]]
        else:
            return [parts[0]] + [separator + part for part in parts[1:]]

    def re_split_text(self, s_text):
        """
        Split text again if it is larger than the chunk size.

        Args:
            s_text: Text to split again.
        """
        # If the split_text still too big, split again
        if len(s_text) > self.chunk_size:

            separator = self.choose_separator(s_text)

            if not separator:
                text_parts = [
                    s_text[: self.chunk_size],
                    s_text[self.chunk_size:],
                ]
            else:
                text_parts = self.split_with_separator(s_text, separator)

            for part in text_parts:
                self.re_split_text(part)

        else:
            # check if text is small, keep it
            self.pieces_split.append(s_text)

    def split_text(self, text: str) -> List[str]:
        """
        Split text into pieces smaller than the chunk size.

        Args:
            text: Text to split.

        Returns:
            self.pieces_split: list of chunks spliting
        """
        # list of chunks_split
        self.pieces_split: List[str] = []

        # check if text is small, keep it
        if len(text) <= self.chunk_size:
            self.pieces_split.append(text)
            return self.pieces_split

        # choise the suitable separator
        separator: str | None = self.choose_separator(text)

        # Split the text by chunk_size
        if not separator:
            chunks_text: List[str] = [
                text[: self.chunk_size],
                text[self.chunk_size:],
            ]
        # Split the text using the separator
        else:
            chunks_text = self.split_with_separator(text, separator)

        # Split again if text still too big
        for s_text in chunks_text:
            self.re_split_text(s_text)

        return self.pieces_split

    def merge_splits(self, text: str, piece_split: List[str]) -> List[str]:
        """
        Merge small pieces into chunks up to the chunk size.

        Args:
            text: Text to split and merge.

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

    def position_tracking(self, text: str, piece_split: List[str]) -> List[Dict[str, Any]]:
        """
        Create documents with the position of each chunk in the text.

        Args:
            text: Original text used to create the chunks.

        Returns:
           documents: A list of dictionaries containing each chunk
           and its start and end indexes.
        """
        
        chunks = self.merge_splits(text, piece_split)
        documents: List[Dict[str, Any]] = []
        offset = 0
        for chunk in chunks:
            start_index = text.find(chunk, offset)
            end_index = start_index + (len(chunk) - 1)
            documents.append(
                {
                    "chunk": chunk,
                    "start_index": start_index,
                    "end_index": end_index
                })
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


# link = Path("data/raw/vllm-0.10.1/CMakeLists.txt")
# content = link.read_text(encoding="utf-8", errors="replace")

# splitter = RecursiveTextSplitter(chunk_size=2000)
# document = splitter.create_documents(content)
# for doc in document:
#     print(doc)
