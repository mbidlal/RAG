import json
from src.models import MinimalSource
from pydantic import ValidationError
from typing import List, Dict, Any, Tuple


class Retrieving:
    def __init__(self, query: str, k: int, input_file: str):
        self.query = query
        self.k = k
        self.input_file = input_file

    def load_data(self) -> Tuple[List[Dict[str, Any]], List[Dict[str, float]]]:
        try:
            # load index chunk from json file
            index_file_path = self.input_file + "/index.json"
            with open(index_file_path, "r") as f:
                index_data = json.load(f)
                index_sources: List[Dict[str, Any]] = []
                for source_data in index_data:
                    minimal_source = MinimalSource(**source_data)
                    index_sources.append(dict(minimal_source))

            # load score bm25 from json file
            bm25_file_path = self.input_file + "/bm25.json"
            with open(bm25_file_path, "r") as f:
                bm25_data = json.load(f)
        except ValidationError as e:
            for error in e.errors():
                print(f"Error: {error['msg']}")
                exit(1)
        except FileNotFoundError as e:
            print(f"Error: {e}")
            exit(1)
        return (index_sources, bm25_data)
    
