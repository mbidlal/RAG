install:
	@uv sync
run:
	@uv run python3 -m src index

index:
	@uv run python3 -m src index --max_chunk_size 2000

search:
	@uv run python3 -m src search \
	--query "What is Contributing vLLM?" \
	--k 10 \
	--index_path "data/processed/"

search_datase:
	@uv run python3 -m src search_datase \
	--dataset_path data/data_set/AnsweredQuestions/dataset_docs_public.json \
	--k 10 \
	--save_directory data/output/search_results/UnansweredQuestions \
	--index_path data/processed/

answer:
	@uv run python3 -m src answer \
	--query "What is Contributing vLLM?" \
	--k 10 \
	--index_path "data/processed/"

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
