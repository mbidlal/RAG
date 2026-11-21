from typing import List
from pathlib import Path


class RecursiveTextSplitter:

    def __init__(
        self,
        chunk_size: int,
        separators: List[str] = ["\n\n", "\n", " ", ""],
    ):
        self.chunk_size = chunk_size
        self.separators = separators

    def choose_separator(self, text: str) -> str | None:
        # Check each separator
        for separator in self.separators:
            if separator == "":
                return separator
            # Check the separator appears more than once
            if separator in text and separator in text[len(separator):]:
                return separator
        return None

    def split_with_separator(self, text: str, separator: str) -> List[str]:
        # Split the text using the separator
        parts: List[str] = text.split(separator)

        #Add separator to each part
        if parts[0] == "":
            return [separator + part for part in parts[1:]]
        else:
            return [parts[0]] + [separator + part for part in parts[1:]]

    def re_split_text(self, s_text):

        # If the split_text still too big, split again
        if len(s_text) > self.chunk_size:

            separator: str = self.choose_separator(s_text)

            if separator == "":
                text_parts: List[str] = [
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

    def split_text(self, text: str) -> None:

        # check if text is small, keep it
        if len(text) <= self.chunk_size:
            return self.pieces_split.append(text)

        # choise the suitable separator
        separator: str | None = self.choose_separator(text)

        # Split the text by chunk_size
        if separator == "":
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

    def merge_splits(self):
        list_chunk = []
        chunk = ""
        for pice in self.pieces_split:
            if len(chunk + pice) <= self.chunk_size:
                chunk += pice
            else:
                list_chunk.append(chunk)
                chunk = pice
        
        if list_chunk:
            list_chunk.append(self.pieces_split[-1])
        return list_chunk 

    def position_tracking(self, text):
        self.pieces_split: List[str] = []
        self.split_text(text)
        metadata = self.merge_splits()
        print([len(res) for res in metadata])
        
        
    def create_documents(self, text: str):
        self.position_tracking(text)


link = Path("src/chunking/CODE_OF_CONDUCT.md")
content = link.read_text(encoding="utf-8", errors="replace")

splitter = RecursiveTextSplitter(chunk_size=15)
splitter.create_documents(content)
