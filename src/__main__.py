from src.cli import Cli
import fire
import sys

if __name__ == "__main__":
    try:
        if len(sys.argv) == 1:
            raise ValueError("Missing arguments")
        input_args = {"index", "search", "search_dataset", "answer",
                      "answer_dataset", "evaluate", "--help"}
        if sys.argv[1] in input_args:
            fire.Fire(Cli())
        else:
            raise ValueError(f"Invalid command Choose either: {input_args}")
    except Exception as e:
        print("Error:", e)
        sys.exit(1)
    except KeyboardInterrupt:
        print("Operation cancelled by user.")
        sys.exit(130)
