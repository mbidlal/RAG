from src.models import MinimalSource
from typing import Any, List
import sys
try:
    from transformers import AutoModelForCausalLM, AutoTokenizer
except KeyboardInterrupt:
    print("Operation cancelled by user.")
    sys.exit(130)


class AnswerGeneration:
    """
    Generate answer using the Qwen language model.
    """

    def __init__(self) -> None:
        """
        Load the tokenizer and language model.
        """
        self.model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-0.6B")
        self.tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen3-0.6B")
        self.token_window = self.model.config.max_position_embeddings
        self.sys_prompt = str(
            "You are a helpful technical assistant. "
            "Answer using only the RETRIEVED CONTEXT. "
            "Do not invent or assume information. "
            "Be clear, simple and professional. "
            "If the context doesn't contain the answer, say so."
            "\nRETRIEVED CONTEXT:\n"
        )

    def Gere_context_windows(self, retrieved_chunks: List[MinimalSource]
                             ) -> str:
        """
        Build a prompt whithin the model's token limit.

        Args:
            retrieved_chunks: Retrieved source chunks.
        Return:
            prompt: Prompt containing chunk that whithin the token limit.
        """
        ceiling = self.token_window - 10960
        # truncating
        prompt = self.sys_prompt
        for chunk in retrieved_chunks:
            total_ids = len(self.tokenizer.encode(chunk.content))
            if ceiling <= 0:
                break
            if total_ids <= ceiling:
                prompt += chunk.content + "\n"
                ceiling -= total_ids
            else:
                continue
        return prompt

    def generate_answer(self, query: str, prompt: str) -> str:
        """
        Generate an answer using the query and prompt.

        Args:
            query: User's question.
            prompt: prompt containing the retrieved context.

        Return:
            answer: Generated answer.
        """
        messages = [
            {"role": "system", "content": prompt},
            {"role": "user", "content": query},
        ]

        text: Any = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
        model_inputs = self.tokenizer([text], return_tensors="pt")["input_ids"]

        generate_id = self.model.generate(model_inputs,
                                          max_new_tokens=300)[0].tolist()

        output_ids = generate_id[len(model_inputs[0]):]
        answer = self.tokenizer.decode(output_ids, skip_special_tokens=True)
        return str(answer)
