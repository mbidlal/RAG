from pathlib import Path
from typing import List, Dict, Any
import ast


class PythonCode:
    def __init__(self, chunk_size: int) -> None:
        self.chunk_size = chunk_size

    def position_tracking(
        self, node: ast, code: str, text_split: List[str]
    ) -> Dict[str, Any]:
        s = node.lineno - 1
        e = node.end_lineno - 1
        while s > 0:
            if text_split[s - 1].lstrip(" \t").startswith(("\n", "#")):
                s -= 1
            else:
                break

        start = sum(len(line) for line in text_split[:s])
        end = sum(len(line) for line in text_split[:e])
        end += node.end_col_offset

        return {
            "chunk": code[start:end],
            "len_chunk": len(code[start:end]),
            "start_index": start,
            "end_index": end - 1,
        }

    def process_nodes(self, parent):
        print(self.list_split)
        print("hani jit hhh htal ghda")

    def generate_body(self, code):
        self.list_split = []
        text_split = code.splitlines(keepends=True)
        tree = ast.parse(code)
        # print(ast.dump(tree, indent=2))
        for parent in tree.body:
            metadata: Dict[str, Any] = self.position_tracking(parent, code, text_split)
            if metadata["len_chunk"] <= self.chunk_size:
                self.list_split.append(metadata)
                print(self.list_split)
            else:
                self.process_nodes(parent)



link = Path("src/chunking/code.py")
code = link.read_text(encoding="utf-8", errors="replace")
pythone_code = PythonCode(chunk_size=146)
pythone_code.generate_body(code)

# for node in ast.walk(tree):
#     #  Expr
#     # Import
#     # ImportFrom
#     #  ClassDef
#     #  ast.AsyncFunctionDef
#     #   ast.FunctionDef

#     # ast.If
#     # ast.For
#     # ast.While
#     # ast.Try
#     # ast.With
#     if isinstance(
#         node,
#         (
#             ast.ClassDef,
#             ast.FunctionDef,
#             ast.For,
#             ast.Import,
#             ast.ImportFrom,
#             ast.Assign,
#         ),
#     ):
#         metadata = position_tracking(node, text_split, code)
#         print(metadata)
# if isinstance(parent, (ast.Expr, ast.ClassDef, ast.FunctionDef)):
#     print(position_tracking(parent, text_split, code))
#     #     print()
#     print(parent)
#         # for child in parent.body:
#         #     # if isinstance(child, ast.FunctionDef):
#         #     #     print(child.name)

#         #     #     for decorator in child.decorator_list:
#         #     #         print(
#         #     #             type(decorator).__name__,
#         #     #             decorator.lineno,
#         #     #             decorator.end_col_offset,
#         #     #         )
# varaible_body = (ast.Expr, ast.Import, ast.ImportFrom, ast.ClassDef,ast.FunctionDef, ast.AsyncFunctionDef)
