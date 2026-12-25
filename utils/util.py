import json
from pathlib import Path

def read_file(path: Path):
    content = None
    with open(file=path, mode="r", encoding='utf-8') as file:
        content = file.read()

    return content
            
def write_to_file(path: Path, content: object, is_json: bool = False):
    with open(file=path, mode="w", encoding='utf-8') as file:
        if is_json:
            json.dump(obj=content, fp=file, ensure_ascii=True, indent=4)
        else:
            if content is not None:
                file.write(content)

def writeb_to_file(path: Path, content: object, is_json: bool = False):
    with open(file=path, mode="wb") as file:
        if is_json:
            json.dump(obj=content, fp=file, ensure_ascii=True, indent=4)
        else:
            if content is not None:
                file.write(content)

