from typing import List
from src.models import MinimalSource


class Augmentation:
    def __init__(self, retrieved_chunks: List[MinimalSource]):
        self.retrieved_chunks: List[MinimalSource] = retrieved_chunks
        self.sys_prompt: str = (
            "You are a helpful technical assistant\n"
            "Answer accurately using only the 'RETRIEVED CONTEXT'"
            "and never invent information.\n"
            "Use a professional tone and natural language.\n"
            "Keep explanations simple and clear.\n"
            "If the context doesn't contain the answer, "
            "say that you don't have enough information.\n"
            "RETRIEVED CONTEXT:"
        )
        self.prompt: str = self.build_prompt()

    def build_prompt(self):
        for id, chunk in enumerate(self.retrieved_chunks, 1):
            self.sys_prompt += f"\ncontext {id}:\n{chunk.content}"
        return self.sys_prompt
