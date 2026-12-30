install:
	@uv sync
run: index search_dataset evaluate

index:
	@uv run python3 -m src index --max_chunk_size 2000

search:
	@uv run python3 -m src search \
	--query "What is Contributing vLLM?" \
	--k 10 \
	--index_path data/processed/

search_dataset:
	@uv run python3 -m src search_dataset \
	--dataset_path data/datasets/AnsweredQuestions/dataset_docs_public.json \
	--k 10 \
	--save_directory data/output/search_results/UnansweredQuestions \
	--index_path data/processed/

answer:
	@uv run python3 -m src answer \
	--query "What is Contributing vLLM?" \
	--k 10 \
	--index_path data/processed/

answer_dataset:
	@uv run python3 -m src answer_dataset \
	--student_search_results_path data/output/search_results/UnansweredQuestions/dataset_docs_public.json \
	--save_directory data/output/search_results_and_answer/UnansweredQuestions 

evaluate:
	@uv run python3 -m src evaluate \
	--student_search_results_path data/output/search_results/UnansweredQuestions/dataset_docs_public.json \
	--dataset_path data/datasets/AnsweredQuestions/dataset_docs_public.json



debug:
	@uv run python3 -m pdb -m src

clean:
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@rm -rf .mypy_cache .pytest_cache

lint:
	@flake8 .
	@mypy . --warn-return-any \
	       --warn-unused-ignores \
	       --ignore-missing-imports \
	       --disallow-untyped-defs \
	       --check-untyped-defs
