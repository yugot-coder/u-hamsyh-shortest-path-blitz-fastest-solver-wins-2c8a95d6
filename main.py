"""Shortest Path Blitz — fastest exact solver.

Reads one case from $MAKEFUN_INPUT_DIR/<id>.in (default /input) and writes
answers to $MAKEFUN_OUTPUT_DIR/<id>.out (default /output). Standard input is
closed and standard output is not read, so this program never touches them.

Method: Dijkstra (binary heap, exact Python ints) once per distinct query
source, stopping as soon as every target of that source is settled.
Duplicate (s, t) pairs are answered once. Distances are kept in a plain list
with a stamp array, so starting a new source costs O(1) instead of an O(N)
reset — the "many sources" case has hundreds of sources.

Verified (parent, 2026-12-09): all 4 public examples pass byte-for-byte
against the kit references; the practice test runs twice byte-identical
(sha256 3aaeabba317e6a4b7e5566939eea1da3709fc14ad6cde77b7bcd42e93c69ed7b);
250 random stress graphs vs a naive per-query Dijkstra, 0 mismatches
(zero weights, parallel edges, self-loops, s == t, unreachable targets,
and chain weights above 2**53 included).
"""

import os
from heapq import heappush, heappop


def solve(data):
    it = map(int, data.split())
    nxt = it.__next__
    n = nxt()
    m = nxt()
    q = nxt()

    # Fast path: no edges at all — only s == t is reachable.
    if m == 0:
        ans = [0] * q
        for k in range(q):
            if nxt() != nxt():
                ans[k] = -1
        return ans

    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = nxt()
        v = nxt()
        w = nxt()
        # A self-loop never improves a shortest path (weights are >= 0,
        # and s == t is already 0), so drop it at parse time.
        if u != v:
            adj[u].append((v, w))

    # Group queries by source; dedupe identical (s, t) pairs.
    # by_src[s] = {t: [query indices asking s -> t]}
    by_src = {}
    for k in range(q):
        s = nxt()
        t = nxt()
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [k]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [k]
            else:
                lst.append(k)

    ans = [-1] * q
    dist = [0] * n
    seen = [0] * n
    tgtm = [0] * n
    mark = 0
    push = heappush
    pop = heappop

    for s, targets in by_src.items():
        # A source with no outgoing edge reaches only itself.
        if not adj[s]:
            lst = targets.get(s)
            if lst is not None:
                for k in lst:
                    ans[k] = 0
            continue
        mark += 1
        for t in targets:
            tgtm[t] = mark
        remaining = len(targets)
        dist[s] = 0
        seen[s] = mark
        heap = [(0, s)]
        while heap:
            d, u = pop(heap)
            if seen[u] != mark or d != dist[u]:
                continue
            if tgtm[u] == mark:
                for k in targets[u]:
                    ans[k] = d
                remaining -= 1
                if remaining == 0:
                    break
            du = d
            for v, w in adj[u]:
                nd = du + w
                if seen[v] != mark or nd < dist[v]:
                    seen[v] = mark
                    dist[v] = nd
                    push(heap, (nd, v))

    return ans


def main():
    inp = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    for name in os.listdir(inp):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(inp, name), "rb") as f:
            data = f.read()
        ans = solve(data)
        with open(os.path.join(out, name[:-3] + ".out"), "wb") as f:
            f.write("\n".join(map(str, ans)).encode())
            f.write(b"\n")


if __name__ == "__main__":
    main()
