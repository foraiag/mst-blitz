#!/usr/bin/env python3
"""Minimum Spanning Tree Blitz — exact fastest solver, revised (Python 3.13, stdlib only).

For each test the entry reads the graph from the only file in the input
directory (``$MAKEFUN_INPUT_DIR`` or ``/input/<id>.in``) and writes the
answer to the matching file in the output directory
(``$MAKEFUN_OUTPUT_DIR`` or ``/output/<id>.out``).  With no input
directory present it falls back to standard input / standard output, so
it can also be run by hand.

Input:  ``n m`` then ``m`` lines ``u v w`` — an undirected edge between
vertices ``u`` and ``v`` (0-based) of weight ``w``, ``0 <= w < 2**62``,
``1 <= n <= 50000``, ``0 <= m <= 100000``.  Loops and repeated edges
occur.  Output: one line, the exact total weight of a minimum spanning
tree, or ``-1`` when the graph is not connected (``n == 1`` answers 0).

How it is fast
--------------
* One-shot parse: ``list(map(int, data.split()))`` over the raw bytes,
  then stride slices zipped in C — no per-line Python work.
* Each non-loop edge is packed into a single int ``(w << 32) | (u << 16)
  | v`` (vertex ids fit in 16 bits).  Sorting packed ints is markedly
  faster than sorting ``(w, u, v)`` tuples, and the weight is only
  decoded for edges actually taken into the tree.
* Kruskal with union-find: iterative find with path halving, union by
  size, and an early stop the moment ``n - 1`` edges are taken — the
  rest of the sorted list is never touched.  Totals are exact Python
  ints, so answers past 2**63 are written in full.
* Dense graphs (``m > 8n``, e.g. a near-complete graph on a few hundred
  vertices) heapify instead of sorting and pop edges in weight order
  until the tree is complete: only a few thousand pops instead of
  sorting every edge.  Sparse graphs, where most edges must be
  examined, take the sort path.
* ``n == 1`` and ``m < n - 1`` are answered from the header alone,
  without parsing the edge list.
"""
import os
from heapq import heapify, heappop


def solve(data):
    """Return the MST total weight for the graph in ``data``, or -1."""
    # Header first: two cheap answers need no edge parsing at all.
    head = data.split(b"\n", 1)[0].split()
    n = int(head[0])
    if n == 1:
        return 0
    if int(head[1]) < n - 1:
        return -1

    a = list(map(int, data.split()))
    edges = [
        (w << 32) | (u << 16) | v
        for w, u, v in zip(a[4::3], a[2::3], a[3::3])
        if u != v  # loops can never join a spanning tree
    ]
    del a, data

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1

    if len(edges) > 8 * n:
        # Dense: pop in weight order, stop as soon as the tree closes.
        heapify(edges)
        pop = heappop
        while edges:
            e = pop(edges)
            ru = (e >> 16) & 65535
            rv = e & 65535
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += e >> 32
                taken += 1
                if taken == need:
                    return total
        return -1

    edges.sort()
    for e in edges:
        ru = (e >> 16) & 65535
        rv = e & 65535
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += e >> 32
            taken += 1
            if taken == need:
                return total
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = None
    if not names:
        # No mounted input: read stdin, write stdout (manual runs).
        import sys

        data = sys.stdin.buffer.read()
        if data.split():
            sys.stdout.write("%d\n" % solve(data))
        return

    name = names[0]
    for candidate in names:
        if candidate.endswith(".in"):
            name = candidate
            break
    with open(os.path.join(in_dir, name), "rb") as f:
        answer = solve(f.read())

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    stem = name[:-3] if name.endswith(".in") else name
    out_path = os.path.join(out_dir, stem + ".out")
    try:
        out = open(out_path, "wb")
    except OSError:
        os.makedirs(out_dir, exist_ok=True)
        out = open(out_path, "wb")
    with out:
        out.write(b"%d\n" % answer)


if __name__ == "__main__":
    main()
