from pathlib import Path

doc = Path("test.txt").read_text(encoding="utf-8")

print(doc)