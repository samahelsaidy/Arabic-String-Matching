"""Library baselines. They are never used in place of the from-scratch algorithms."""

try:
    import ahocorasick  # pyahocorasick (C extension)
except ImportError:  # optional
    ahocorasick = None


class BuiltinFind:
    """str.find / bytes.find restarted one symbol after each hit."""

    def __init__(self, patterns):
        self.patterns = list(patterns)

    def search(self, text):
        hits = []
        for pid, p in enumerate(self.patterns):
            if len(p) == 0:
                continue
            at = text.find(p)
            while at != -1:
                hits.append((at, pid))
                at = text.find(p, at + 1)
        return hits


class PyAhoCorasick:
    """pyahocorasick. Bytes are viewed as latin-1 (one byte = one character)."""

    def __init__(self, patterns):
        if ahocorasick is None:
            raise RuntimeError("pyahocorasick is not installed")
        ids = {}
        for pid, p in enumerate(patterns):
            if len(p):
                key = p.decode("latin-1") if isinstance(p, bytes) else p
                ids.setdefault(key, []).append(pid)
        self.automaton = ahocorasick.Automaton()
        for key, pids in ids.items():
            self.automaton.add_word(key, (len(key), pids))
        self.empty = not ids
        if not self.empty:
            self.automaton.make_automaton()

    def search(self, text):
        if self.empty:
            return []
        if isinstance(text, bytes):
            text = text.decode("latin-1")  # this conversion is part of the measured cost
        return [(end + 1 - m, pid) for end, (m, pids) in self.automaton.iter(text) for pid in pids]
