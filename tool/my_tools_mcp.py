from __future__ import annotations
import json
import re
import sys
from pathlib import Path

try:
    from mcp.server.fastmcp import FastMCP
except ImportError:
    try:
        from mcp.server.mcpserver import MCPServer as FastMCP
    except ImportError:
        class FastMCP:
            def __init__(self, name: str) -> None:
                self.name = name
            def tool(self):
                return lambda f: f
            def run(self) -> None:
                sys.exit("нет пакета mcp")

if sys.platform == "win32":
    for _stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            _stream.reconfigure(encoding="utf-8")
        except Exception:
            pass

mcp = FastMCP("my-tools")

# ЗДЕСЬ МЫ ПОМЕНЯЛИ ЛОГИКУ ПОД ПРОЕКТ (Проверка ID UniProt)
def check_ids(text: str) -> list[dict]:
    """Ищет валидные ID UniProt (например, Q9ZVD0) и возвращает список."""
    pattern = r'\b[A-Z][0-9][A-Z0-9]{4}\b'
    found = []
    for number, line in enumerate(text.splitlines(), start=1):
        for m in re.finditer(pattern, line):
            found.append({"line": number, "text": m.group(0), "note": "Валидный ID UniProt"})
    return found

@mcp.tool()
def check_uniprot_ids(path: str) -> str:
    """Проверить текст статьи на наличие корректных идентификаторов UniProt (ID белков).
    Вызывать, когда нужно убедиться, что в тексте нет опечаток в ID.
    
    path — путь к файлу относительно папки проекта.
    Возвращает JSON: число найденных ID и их список.
    """
    f = Path(path).expanduser()
    if not f.is_file():
        return json.dumps({"error": f"нет файла {path}"}, ensure_ascii=False)
    found = check_ids(f.read_text(encoding="utf-8", errors="replace"))
    return json.dumps({"file": path, "findings": len(found), "items": found}, ensure_ascii=False, indent=1)

def selftest() -> None:
    bad = "Белок Q9ZVD0 и белок Q01474."
    found = check_ids(bad)
    assert len(found) == 2, found
    print("check_uniprot_ids: проверки пройдены; пример:", json.dumps(found[0], ensure_ascii=False))

if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif "--lint" in sys.argv:
        print(check_uniprot_ids(sys.argv[sys.argv.index("--lint") + 1]))
    else:
        mcp.run()