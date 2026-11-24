from typing import List, Dict, Union
from pathlib import Path
import shutil  #/////////////////////////////////////////////////


def extract_files(link: str) -> List[Dict[str, Union[str, int]]]:
    """
    Extract .txt, .py, and .md files from a directory.

    Args:
        link: Path to the directory containing the files.

    Returns:
        A list of dictionaries containing each file's path,
    suffix, and content.
    """

    # convert path from a string to a Path object
    root: Path = Path(link)

    # check path exists
    if not root.exists():
        raise FileNotFoundError(f"[Errno 2] No such file or directory:{root}")

    # check the path is a directory
    if not root.is_dir():
        raise NotADirectoryError(f"[Errno 20] Not a directory: {root}")

    # store information about the file found
    data: List[Dict[str, Union[str, int]]] = []

    # search recursively through the directory and its subdirectories.
    for path in root.rglob("*"):
        if any(p.startswith(".") for p in path.parts):
            continue
        if path.is_file() and path.suffix in (".txt", ".py", ".md"):
            # add after delette /////////////////////////////////////////////////////
            if path.suffix == ".py":
                shutil.copy(path, "data/file_python")

            content = path.read_text(encoding="utf-8", errors="replace")
            data.append({"link": str(path), "suffix": path.suffix,
                         "file_content": content})

    return data

extract_files("data/raw")