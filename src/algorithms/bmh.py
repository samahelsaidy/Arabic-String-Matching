"""Boyer-Moore-Horspool. The bad-symbol table is a dict for bytes and code points alike."""


def shift_table(pattern):
    """Distance from the last occurrence of each symbol (final position excluded) to the end."""
    m = len(pattern)
    return {pattern[j]: m - 1 - j for j in range(m - 1)}


class BMH:
    """k patterns are handled with k passes over the text."""

    def __init__(self, patterns):
        self.patterns = list(patterns)
        self.tables = [shift_table(p) for p in self.patterns]

    def search(self, text):
        hits, n = [], len(text)
        for pid, (p, table) in enumerate(zip(self.patterns, self.tables)):
            m = len(p)
            if m == 0 or m > n:
                continue
            last, last_index, shift = p[m - 1], m - 1, table.get
            i, limit = 0, n - m
            while i <= limit:
                c = text[i + last_index]
                if c == last:
                    j = 0
                    while j < last_index and text[i + j] == p[j]:
                        j += 1
                    if j == last_index:
                        hits.append((i, pid))
                i += shift(c, m)
        return hits

    def count_operations(self, text):
        comparisons = shifts = 0
        n = len(text)
        for p, table in zip(self.patterns, self.tables):
            m = len(p)
            if m == 0 or m > n:
                continue
            i = 0
            while i <= n - m:
                c = text[i + m - 1]
                comparisons += 1
                shifts += 1
                if c == p[m - 1]:
                    for j in range(m - 1):
                        comparisons += 1
                        if text[i + j] != p[j]:
                            break
                i += table.get(c, m)
        return {"comparisons": comparisons, "shifts": shifts}
