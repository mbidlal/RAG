install:
	@uv sync
run:
	@uv run python3 src/chunking/recursive_character.py
# 	@uv run python3 -m src index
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