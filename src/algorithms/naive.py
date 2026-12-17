"""Textbook naive matcher (baseline).

Shared semantics of every matcher in this project: report all occurrences,
overlapping ones included, as (start_index, pattern_index). An empty pattern
matches nothing. Text and patterns may be `bytes` or `str`.
"""


class Naive:
    def __init__(self, patterns):
        self.patterns = list(patterns)

    def search(self, text):
        hits, n = [], len(text)
        for pid, p in enumerate(self.patterns):
            m = len(p)
            if m == 0 or m > n:
                continue
            for i in range(n - m + 1):
                j = 0
                while j < m and text[i + j] == p[j]:
                    j += 1
                if j == m:
                    hits.append((i, pid))
        return hits
