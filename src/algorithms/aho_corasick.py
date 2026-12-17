"""Aho-Corasick: a trie of all patterns with failure links (one pass over the text)."""
from collections import deque


class AhoCorasick:
    def __init__(self, patterns):
        self.patterns = list(patterns)
        self.goto = [{}]      # state -> {symbol: next state}
        self.fail = [0]
        self.out = [()]       # state -> ids of all patterns ending here
        for pid, pattern in enumerate(self.patterns):
            if len(pattern) == 0:
                continue
            state = 0
            for c in pattern:
                nxt = self.goto[state].get(c)
                if nxt is None:
                    nxt = len(self.goto)
                    self.goto[state][c] = nxt
                    self.goto.append({})
                    self.fail.append(0)
                    self.out.append(())
                state = nxt
            self.out[state] += (pid,)
        self._link()

    def _link(self):
        """Breadth-first construction of failure links and inherited outputs."""
        queue = deque(self.goto[0].values())
        while queue:
            u = queue.popleft()
            for c, v in self.goto[u].items():
                f = self.fail[u]
                while f and c not in self.goto[f]:
                    f = self.fail[f]
                self.fail[v] = self.goto[f].get(c, 0)
                self.out[v] += self.out[self.fail[v]]
                queue.append(v)

    def search(self, text):
        hits = []
        goto, fail, out = self.goto, self.fail, self.out
        lengths = [len(p) for p in self.patterns]
        state = 0
        for i, c in enumerate(text):
            while True:
                nxt = goto[state].get(c)
                if nxt is not None:
                    state = nxt
                    break
                if state == 0:
                    break
                state = fail[state]
            if out[state]:
                for pid in out[state]:
                    hits.append((i + 1 - lengths[pid], pid))
        return hits

    def count_operations(self, text):
        """Goto look-ups, including those repeated after following a failure link."""
        lookups, state = 0, 0
        for c in text:
            while True:
                lookups += 1
                if c in self.goto[state]:
                    state = self.goto[state][c]
                    break
                if state == 0:
                    break
                state = self.fail[state]
        return {"comparisons": lookups, "shifts": 0}
