from typing import Any

from transformers import AutoModelForCausalLM, AutoTokenizer


class AnswerGeneration:
    """
    Generate answer using the Qwen language model.
    """
    def __init__(self) -> None:
        """
        Load the tokenizer and language model.
        """
        self.tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen3-0.6B")
        self.model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-0.6B")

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
        # end of secence <|endoftext|>
        generate_id = self.model.generate(model_inputs,
                                          max_new_tokens=200)[0].tolist()

        output_ids = generate_id[len(model_inputs[0]):]
        answer = self.tokenizer.decode(output_ids, skip_special_tokens=True)
        return str(answer)
