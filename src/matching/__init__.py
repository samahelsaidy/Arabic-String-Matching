"""Algorithm registry shared by the byte and code-point front ends."""
from src.algorithms.aho_corasick import AhoCorasick
from src.algorithms.baselines import BuiltinFind, PyAhoCorasick, ahocorasick
from src.algorithms.bmh import BMH
from src.algorithms.kmp import KMP
from src.algorithms.naive import Naive

ALGORITHMS = {"naive": Naive, "kmp": KMP, "bmh": BMH, "ac": AhoCorasick, "builtin": BuiltinFind}
if ahocorasick is not None:
    ALGORITHMS["pyac"] = PyAhoCorasick
