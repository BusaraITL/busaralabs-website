"""Local review only. Never update the manifest from this check."""

from pathlib import Path
import json, sys, tempfile
from build import build

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assurance/g0"))
from boundary import inspect

with tempfile.TemporaryDirectory() as folder:
    out = Path(folder) / "public"
    build(out)
    inspect(
        out, json.loads(Path(__file__).with_name("local-manifest.json").read_text())
    )
    print(len(list(out.iterdir())), "local artifact files match draft digest list")
