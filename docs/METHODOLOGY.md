# Methodology
- **Semantics:** all overlapping matches as (start, pattern id); an empty pattern matches nothing.
- **Representations:** `bytes` (UTF-8), `codepoints` (Python `str`), and a control, `int_codepoints`
  (list of integers, one pattern only), which avoids creating one-character string objects.
- **Correctness:** `src/utils/oracle.py` hashes text windows. Every matcher must agree with it before it is timed.
- **Instances** (seed 2026): *main* (4 books per language, 65,536 code points, m = 4, 8, 16 for one pattern and
  k = 10, 100, 1000 for m = 8, two pattern sets), *scaling* (2^13 to 2^19), *params* (m = 2 to 32; present,
  absent, frequent).
- **Limits:** naive and KMP run k ≤ 10, Horspool and built-in find k ≤ 100 (one pass per pattern is too slow).
- **Timing:** `perf_counter_ns`, garbage collector off, 2 warm-ups, 11 repetitions (5 in quick/demo), samples of
  at least about 2 ms, random interleaving, median and IQR. Search only; build and conversion time are separate.
  The process is not pinned to a core. pyahocorasick on bytes includes a latin-1 view conversion.
- **Memory:** `tracemalloc` allocation while building the matcher (text storage excluded).
- **Statistics:** Wilcoxon signed-rank on paired instances, Holm correction per table, geometric mean ratio with
  bootstrap 95 % interval, rank-biserial correlation. Arabic vs English: exact permutation test on per-book means.
- **Caveat:** instances from one book are correlated, so paired p-values are optimistic.
