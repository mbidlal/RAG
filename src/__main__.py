from src.cli import Cli
import fire
import sys

if __name__ == "__main__":
    try:
        if len(sys.argv) == 1:
            raise ValueError("Missing arguments")
        if sys.argv[1] in ["index", "search", "search_datase", "answer","--help"]:
            cli = Cli()
            fire.Fire(cli)
        else:
            raise ValueError("Invalid command Choose either 'index' or 'search'")
    except ValueError as e:
        print("Error:", e)
        exit(1)
