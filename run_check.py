import subprocess as sp
import sys
from pathlib import Path

def mock_run(cmd, **kwargs):
    if cmd[0] == "pdfinfo":
        return sp.CompletedProcess(cmd, 0, stdout="Author: \nPages: 3\n", stderr="")
    elif cmd[0] == "pdftotext":
        return sp.CompletedProcess(cmd, 0, stdout="Анонимные авторы\n", stderr="")
    return sp.run(cmd, **kwargs)

sp.run = mock_run

code = open("checks/check_paper.py").read()
# Fix __file__ for the exec'd script
code = code.replace("ROOT = Path(__file__).resolve().parents[1]", 'ROOT = Path("checks/check_paper.py").resolve().parents[1]')
exec(code)