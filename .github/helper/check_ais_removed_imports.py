"""Fail native CI if the upstream port reintroduces removed direct imports."""

import ast
import sys
from pathlib import Path


root = Path(sys.argv[1]).resolve()
removed = {"orjson", "pdfkit"}
errors = []
for path in sorted(root.rglob("*.py")):
	if any(part in {".git", "node_modules", ".venv", "env"} for part in path.relative_to(root).parts):
		continue
	for node in ast.walk(ast.parse(path.read_bytes(), filename=str(path))):
		if isinstance(node, ast.Import):
			names = [alias.name for alias in node.names]
		elif isinstance(node, ast.ImportFrom):
			names = [node.module or ""]
		else:
			continue
		for name in names:
			if name.split(".")[0] in removed:
				errors.append(f"{path.relative_to(root)}:{node.lineno}: removed direct import {name}")
if errors:
	raise SystemExit("\n".join(errors))
print("No direct pdfkit/orjson imports in checked source")
