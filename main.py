"""Minimum Spanning Tree Blitz solver: exact Kruskal, packed edges.

Reads the only /input/<id>.in (or $MAKEFUN_INPUT_DIR), writes the
matching /output/<id>.out; stdin/stdout fallback for local runs.
Input: n m, then m undirected edges u v w (0 <= w < 2**62, loops and
repeated edges occur). Output: exact MST total weight, or -1 when the
graph is disconnected (n == 1 answers 0).

Each non-loop edge is packed into one int (w << 32) | (u << 16) | v, so
sorting is a fast int sort and weights decode only for taken edges.
Dense graphs (m > 8n) heapify and pop in weight order instead, stopping
when the tree closes; heapq is imported only on that path. Union-find
uses iterative path halving with union by size and stops at n-1 taken.
"""
import os
import sys


def solve(data):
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
        if u != v
    ]
    del a, data
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    if len(edges) > 8 * n:
        from heapq import heapify, heappop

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
        names = [x for x in os.listdir(in_dir) if x.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            answer = solve(f.read())
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
            f.write(b"%d\n" % answer)
    else:
        data = sys.stdin.buffer.read()
        if data.split():
            sys.stdout.write("%d\n" % solve(data))


if __name__ == "__main__":
    main()
