from transformers import AutoModelForCausalLM, AutoTokenizer


class AnswerGeneration:
    def __init__(self):
        self.tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen3-0.6B")
        self.model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-0.6B")

    def generate_answer(self, query: str, prompt: str):
        messages = [
            {"role": "system", "content": prompt},
            {"role": "user", "content": query},
        ]

        text = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
        model_inputs = self.tokenizer([text], return_tensors="pt")["input_ids"].to(self.model.device)
        # <|endoftext|>
        generate_id = self.model.generate(model_inputs, max_new_tokens=200)[0].tolist()
        output_ids = generate_id[len(model_inputs[0]):]
        respose =  self.tokenizer.decode(output_ids, skip_special_tokens=True)
        return respose


        
