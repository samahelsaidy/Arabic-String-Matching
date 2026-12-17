"""Run the benchmark: --mode demo (no download), quick, or full."""
import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from src.benchmarks import runner  # noqa: E402

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--mode", choices=["demo", "quick", "full"], default="quick")
parser.add_argument("--fresh", action="store_true", help="delete earlier results of this mode first")
parser.add_argument("--time-limit", type=float, help="stop after this many seconds (run again to resume)")
args = parser.parse_args()
runner.run(args.mode, args.fresh, args.time_limit)
