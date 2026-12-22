from typing import List, Dict, Any
from .helper import ChunkHelper


class RecursiveTextSplitter(ChunkHelper):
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
        super().__init__(chunk_size)
        self.separators = separators

    def choose_separator(self, text: str) -> str:
        """
        Choose the first suitable separator found in the text.

        Args:
            text: Text to check for separators.

        Returns:
            The first suitable separator, or None if no separator is found.
        """
        # check each seperator exisit after the first characters
        for sep in self.separators:
            if sep in text[len(sep):]:
                return sep
        return ""

    def split_with_separator(self, text: str, sep: str) -> List[str]:
        """
        Split text using the given separator.

        Args:
            text: Text to split.
            separator: Separator used to split the text.

        Returns:
            A list of text parts with the separator kept.
        """

        parts: List[str] = text.split(sep)

        # Add separator to each part
        if parts[0] == "":
            return [sep + part for part in parts[1:]]
        else:
            return [parts[0]] + [sep + part for part in parts[1:]]

    def re_split_text(self, text: str) -> None:
        """
        Split text into pieces smaller than the chunk size.

        Args:
            text: Text to split.

        Returns:
            self.pieces_split: list of chunks spliting
        """

        # check if text is small, keep it
        if len(text) <= self.chunk_size:
            self.pieces_split.append(text)
            return

        # choise the suitable separator
        sep: str = self.choose_separator(text)

        # Split the text by chunk_size
        if sep == "":
            chunks_text: List[str] = [
                text[: self.chunk_size],
                text[self.chunk_size:],
            ]
        # Split the text using the separator
        else:
            chunks_text = self.split_with_separator(text, sep)

        # Split again if text still too big
        for chunk in chunks_text:
            if len(chunk) <= self.chunk_size:
                self.pieces_split.append(chunk)
            else:
                self.re_split_text(chunk)

    def create_documents(self, text: str, path: str) -> List[Dict[str, Any]]:
        """
        Create documents from the given text.

        Args:
            text: Original text to process.

        Returns:
            A list of documents containing chunks and their positions.
        """
        self.pieces_split: List[str] = []
        self.re_split_text(text)
        documents: List[Dict[str, Any]] = self.position_tracking(
            text, path, self.pieces_split
        )
        return documents
