from typing import List
from src.models import MinimalSource


class Augmentation:
    """
    Bulid a prompt using retrieved source chunks.
    """
    def __init__(self, retrieved_chunks: List[MinimalSource]) -> None:
        """
        Initialize the prompt with  retrieved chunks.

        Args:
            retrieved_chunks: retrieved source chunks
        """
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

    def build_prompt(self) -> str:
        """
        Add retrieved chunks to the system prompt.

        Return:
            Complete prompt containing the retrieved context.
        """
        for id, chunk in enumerate(self.retrieved_chunks, 1):
            self.sys_prompt += f"\ncontext {id}:\n{chunk.content}"
        return self.sys_prompt
