from pathlib import Path
from typing import List, Dict, Any
import ast
from recursive_character import RecursiveTextSplitter

class PythonCode(RecursiveTextSplitter):
    def __init__(self, chunk_size: int) -> None:
        self.chunk_size = chunk_size

    def info_node(
        self, node: ast, code: str, text_split: List[str]
    ) -> Dict[str, Any]:
        s = node.lineno - 1
        e = node.end_lineno - 1
        while s > 0:
            if text_split[s - 1].lstrip(" \t").startswith(("\n", "#", "@")):
                s -= 1
            else:
                break
        start = sum(len(line) for line in text_split[:s])
        end = sum(len(line) for line in text_split[:e])
        end += node.end_col_offset + 1
        

        return {
            "chunk": code[start:end],
            "type": node,
            "len_chunk": len(code[start:end]),
            "start_index": start,
            "end_index": end - 1,
        }

    def split_large_chunk(self, text:str) -> None:
        while len(text) > self.chunk_size:
            self.list_split.append(text[:self.chunk_size])
            text = text[self.chunk_size:]
        if text:
            self.list_split.append(text)

    def get_header(self, node: ast, text_split: List[str])-> None:
        end = node.lineno - 1
        s = end
        while s > 0:
                    if text_split[s - 1].lstrip(" \t").startswith(("\n", "#", "@")):
                        s -= 1
                    else:
                        break
        start = s
        header = ""
        while start <= end:
            header += text_split[start]
            start += 1
        self.split_large_chunk(header)
    

    def process_nodes(self, parent, code:str, text_split:List[str]) -> None:
            if hasattr(parent, "body") or hasattr(parent, "orelse"):
                for child in parent.body:
                    metadata: Dict[str, Any] = self.info_node(child, code, text_split)
                    if metadata["len_chunk"] <= self.chunk_size:
                        self.list_split.append(metadata["chunk"])
                    else:
                        self.get_header(child, text_split)
                        self.process_nodes(child, code, text_split)
            else:
                metadata: Dict[str, Any] = self.info_node(parent, code, text_split)
                if metadata["len_chunk"] <= self.chunk_size:
                    self.list_split.append(metadata)
                else:
                    self.split_large_chunk(metadata["chunk"])

    def generate_body(self, code:str)-> List[str]:
        self.list_split = []
        text_split = code.splitlines(keepends=True)
        tree = ast.parse(code)
        for parent in tree.body:
            metadata: Dict[str, Any] = self.info_node(parent, code, text_split)
            if metadata["len_chunk"] <= self.chunk_size:
                self.list_split.append(metadata["chunk"])
            else:
                self.get_header(parent, text_split)
                self.process_nodes(parent, code, text_split)
        return self.list_split
    
    def create_documents(self, code: str) -> List[Dict[str, Any]]:
        piece_split =  self.generate_body(code)
        #print(piece_split)
        documents: List[Dict[str, Any]] =  self.position_tracking(code, piece_split)
        return documents


link = Path("src/chunking/code.py")
code = link.read_text(encoding="utf-8", errors="replace")
pythone_code = PythonCode(chunk_size=20)
documents = pythone_code.create_documents(code)

for doc in documents:
    print(doc)