"""Incremental token index with absolute offsets (page 17, phases A and E).

A document is a list of lines (no newline inside). Tokenization is per line,
so an edit inside one line re-tokenizes only that line. Absolute offsets are
line start + offset inside the line. Three ways to keep line starts:

  fenwick  deferred offsets in a Fenwick tree: an edit costs O(log lines);
  eager    explicit absolute start of every token, shifted after each edit;
  full     re-tokenize and rebuild the whole document after each edit.

Every variant must give the same (id, absolute offset) sequence as a full
reconstruction; `check()` compares them.
"""
from .linecodec import edit_loss


class Fenwick:
    def __init__(self, values):
        self.n = len(values)
        self.t = [0] * (self.n + 1)
        for i, v in enumerate(values):
            self.add(i, v)

    def add(self, i, delta):
        i += 1
        while i <= self.n:
            self.t[i] += delta
            i += i & -i

    def prefix(self, i):
        """Sum of values[0:i]."""
        s = 0
        while i > 0:
            s += self.t[i]
            i -= i & -i
        return s

    def find(self, offset):
        """Largest i with prefix(i) <= offset (binary lifting)."""
        pos, rem = 0, offset
        step = 1 << self.n.bit_length()
        while step:
            nxt = pos + step
            if nxt <= self.n and self.t[nxt] <= rem:
                pos = nxt
                rem -= self.t[nxt]
            step >>= 1
        return pos


class TokenIndex:
    """tokenize(lines) -> list of token lists, each token a pair (id, length)."""

    def __init__(self, lines, tokenize, mode='fenwick'):
        if mode not in ('fenwick', 'eager', 'full'):
            raise ValueError(mode)
        self.lines = list(lines)
        self.tok = tokenize
        self.mode = mode
        self.tokens = tokenize(self.lines)
        self._rebuild_offsets()

    def _rebuild_offsets(self):
        sizes = [len(s) + 1 for s in self.lines]          # +1 for the newline
        if self.mode == 'fenwick':
            self.fw = Fenwick(sizes)
        else:
            self.starts, acc = [], 0
            for s in sizes:
                self.starts.append(acc)
                acc += s
            if self.mode == 'eager':
                self.abs = []
                for start, toks in zip(self.starts, self.tokens):
                    row, a = [], start
                    for _, m in toks:
                        row.append(a)
                        a += m
                    self.abs.append(row)

    def line_start(self, i):
        return self.fw.prefix(i) if self.mode == 'fenwick' else self.starts[i]

    def locate(self, offset):
        if self.mode == 'fenwick':
            i = self.fw.find(offset)
            return i, offset - self.fw.prefix(i)
        lo, hi = 0, len(self.starts) - 1                 # binary search on starts
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.starts[mid] <= offset:
                lo = mid
            else:
                hi = mid - 1
        return lo, offset - self.starts[lo]

    def insert(self, offset, text):
        """Insert text (no newline) at an absolute offset; return per-edit costs."""
        if '\n' in text:
            raise ValueError('single-line edits only')
        i, col = self.locate(offset)
        s = self.lines[i]
        if col > len(s):
            raise ValueError('offset points at a newline')
        new_line = s[:col] + text + s[col:]
        old = self.tokens[i]
        L = len(text)
        if self.mode == 'full':
            self.lines[i] = new_line
            self.tokens = self.tok(self.lines)
            self._rebuild_offsets()
            reread = sum(len(x) + 1 for x in self.lines)
            writes = sum(len(t) for t in self.tokens)
        else:
            new = self.tok([new_line])[0]
            self.lines[i] = new_line
            self.tokens[i] = new
            reread = len(new_line)
            if self.mode == 'fenwick':
                self.fw.add(i, L)
                writes = len(new)
            else:
                for j in range(i + 1, len(self.starts)):
                    self.starts[j] += L
                    row = self.abs[j]
                    for t in range(len(row)):
                        row[t] += L
                start, row, a = self.starts[i], [], self.starts[i]
                for _, m in new:
                    row.append(a)
                    a += m
                self.abs[i] = row
                writes = len(new) + sum(len(r) for r in self.abs[i + 1:]) + (len(self.starts) - i - 1)
        d, frags, window = edit_loss([m for _, m in old], [m for _, m in self.tokens[i]], col, L)
        return dict(line=i, col=col, D=d, fragments=frags, window=window, reread=reread, writes=writes)

    def materialize(self):
        out = []
        for i, toks in enumerate(self.tokens):
            a = self.line_start(i)
            for tid, m in toks:
                out.append((tid, a))
                a += m
        if self.mode == 'eager':
            flat = [a for row in self.abs for a in row]
            assert flat == [a for _, a in out], 'eager offsets out of sync'
        return out

    def check(self):
        """Compare with a full reconstruction of the same document."""
        ref = TokenIndex(self.lines, self.tok, 'full')
        return self.materialize() == ref.materialize()

    def text(self):
        return '\n'.join(self.lines) + '\n'
