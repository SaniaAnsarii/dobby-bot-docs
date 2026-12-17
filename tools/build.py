"""Rebuild ../index.html from commands.txt.
Usage (from the repo root):  python tools/build.py
"""
import json, pathlib, subprocess, sys
here = pathlib.Path(__file__).parent
data = here / "data.json"
subprocess.run([sys.executable, str(here / "parse.py"), str(here / "commands.txt"), str(data)], check=True)
tpl = (here / "template.html").read_text(encoding="utf-8")
js = data.read_text(encoding="utf-8").replace("</", "<\\/")
(here.parent / "index.html").write_text(tpl.replace("/*DATA*/[]", js), encoding="utf-8")
data.unlink()
print("index.html rebuilt")
