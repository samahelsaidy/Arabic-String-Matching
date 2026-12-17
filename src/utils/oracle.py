"""Independent correctness oracle: hash every text window and look it up in a set.

It shares no code and no technique with the matchers under test.
"""


def oracle(text, patterns):
    wanted = {}
    for pid, p in enumerate(patterns):
        if len(p):
            wanted.setdefault(len(p), {}).setdefault(p, []).append(pid)
    hits = []
    for m, table in wanted.items():
        for i in range(len(text) - m + 1):
            for pid in table.get(text[i:i + m], ()):
                hits.append((i, pid))
    return sorted(hits)
