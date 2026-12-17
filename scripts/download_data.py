"""Download and verify the pinned corpora, then clean them."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from src.utils import corpus  # noqa: E402

for s in corpus.prepare():
    print(f"{s['id']:12} {s['code_points']:>9} code points {s['bytes']:>9} bytes  alphabet={s['alphabet']}")
