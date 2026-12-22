from typing import Any, List, Dict
from pathlib import Path
from pydantic import BaseModel, ValidationError
import json
import os


def extract_files(link: str) -> List[Dict[str, str]]:
    """
    Extract .txt, .py, and .md files from a directory.

    Args:
        link: Path to the directory containing the files.

    Returns:
        A list of dictionaries containing each file's path,
    suffix, and content.
    """

    root = Path(link)

    if not root.exists() or not root.is_dir():
        raise OSError(f"extract part: Invalid directory {root}")

    data: List[Dict[str, str]] = []

    for path in root.rglob("*"):

        if path.is_file() and path.suffix in (".txt", ".py", ".md"):
            content = path.read_text(encoding="utf-8", errors="replace")
            data.append(
                {
                    "link": str(path),
                    "suffix": path.suffix,
                    "file_content": content
                }
            )
    return data


def read_file(path: str, field: str) -> Any:
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

    except OSError as e:
        raise OSError(f"Error: read_file FileSystemes in field {field} {e}")

    except json.JSONDecodeError as e:
        raise ValueError(f"Error: read_file json in field {field} {e}")

    return data


def validate_data(data: Any, model: type[BaseModel], field: str) -> BaseModel:
    try:
        data_model: BaseModel = model.model_validate(data)

    except ValidationError as error:
        for e in error.errors():
            print(
                f"Error: invalid data in field {field} {e['loc'][0]}:"
                f" {e['type']} - {e['msg']}"
            )
        exit(1)

    return data_model


def save_file(object: Any, folder: str, output_file: str, field: str) -> None:
    if folder:
        os.makedirs(folder, exist_ok=True)
    output_file = folder + f"/{output_file}"
    try:

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(object, f, indent=2)

    except OSError as e:
        raise OSError(f"Error: save_file FileSystemes in field {field} {e}")
