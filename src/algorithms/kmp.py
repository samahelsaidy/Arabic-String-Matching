"""Knuth-Morris-Pratt with Knuth's optimised failure function."""


def failure_function(pattern):
    """f[j] is the pattern position to try after a mismatch at j (-1: advance the text)."""
    m = len(pattern)
    f = [-1] * (m + 1)
    k = -1
    for j in range(m):
        while k >= 0 and pattern[j] != pattern[k]:
            k = f[k]
        k += 1
        nxt = j + 1
        if nxt < m and pattern[nxt] == pattern[k]:
            f[nxt] = f[k]
        else:
            f[nxt] = k
    return f


class KMP:
    """k patterns are handled with k passes over the text."""

    def __init__(self, patterns):
        self.patterns = list(patterns)
        self.failure = [failure_function(p) for p in self.patterns]

    def search(self, text):
        hits = []
        for pid, (p, f) in enumerate(zip(self.patterns, self.failure)):
            m = len(p)
            if m == 0 or m > len(text):
                continue
            j = 0
            for i, c in enumerate(text):
                while j >= 0 and p[j] != c:
                    j = f[j]
                j += 1
                if j == m:
                    hits.append((i + 1 - m, pid))
                    j = f[m]
        return hits

    def count_operations(self, text):
        """Symbol comparisons (separate from search so that timing is not affected)."""
        comparisons = 0
        for p, f in zip(self.patterns, self.failure):
            m = len(p)
            if m == 0 or m > len(text):
                continue
            j = 0
            for c in text:
                while j >= 0:
                    comparisons += 1
                    if p[j] == c:
                        break
                    j = f[j]
                j += 1
                if j == m:
                    j = f[m]
        return {"comparisons": comparisons, "shifts": 0}
