# Source: https://github.com/ToRaAaAaAaaaaaa/atcoder-env
import math
from collections import deque, defaultdict, Counter
from heapq import heappop, heappush, heapify
from bisect import bisect_left, bisect_right, insort
import sys
from itertools import permutations, combinations, product, accumulate

sys.setrecursionlimit(1 << 20)   # 再帰を書くなら。基本は反復推奨（PyPyは深い再帰に弱い）
INF = 1 << 60
DIJ4 = [(-1, 0), (1, 0), (0, -1), (0, 1)]
DIJ8 = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]


# ===== ACL（AtCoderジャッジ標準装備。ローカルは既存の .venv を使う t.sh で実行）=====
# ⚠ ACL は 0-indexed！（自前クラス Graph/WGraph は 1-indexed のまま）
try:
    from atcoder.dsu import DSU                  # DSU(n); merge/same/size/leader/groups
    from atcoder.fenwicktree import FenwickTree  # FenwickTree(n); add(i,x) / sum(l,r)=[l,r)半開
    from atcoder.segtree import SegTree          # SegTree(op, e, v); set/get/prod(l,r)=[l,r)/all_prod
    from atcoder.lazysegtree import LazySegTree  # LazySegTree(op, e, mapping, composition, id_, v) 区間更新
    # 必要になったらコメント解除:
    from atcoder.scc import SCCGraph               # 強連結成分
    from atcoder.maxflow import MFGraph            # 最大流
    from atcoder.string import suffix_array, z_algorithm, lcp_array
    from atcoder.math import crt, floor_sum, inv_mod, pow_mod
    # 多重集合（削除できる集合）は from sortedcontainers import SortedList
except ImportError:                              # --with 無しのローカル実行では未定義（使う時に気づける）
    pass

class WGraph:
    """重み付きグラフ（1-indexed）。g = WGraph(N); g.add(u, v, w)（無向。有向は directed=True）。
    g.dijkstra(s) → 距離list D（0-indexed: 頂点vの距離は D[v-1]、未到達は INF）。負辺は不可。"""

    def __init__(self, n):
        self.n = n
        self.adj = [[] for _ in range(n)]

    def add(self, u, v, w, directed=False):
        u -= 1
        v -= 1
        self.adj[u].append((v, w))
        if not directed:
            self.adj[v].append((u, w))

    def dijkstra(self, start):
        D = [INF] * self.n
        s = start - 1
        D[s] = 0
        q = [(0, s)]
        while q:
            d, v = heappop(q)
            if d > D[v]:
                continue
            for u, w in self.adj[v]:
                nd = d + w
                if nd < D[u]:
                    D[u] = nd
                    heappush(q, (nd, u))
        return D

def output(a):
    return sys.stdout.write(a)
def Yes():
    return output("".join("Yes") + "\n")
def No():
    return output("".join("No") + "\n")

data = sys.stdin.buffer.read().split()
_it = iter(data)
def nx():
    """整数を1個読む。読むと自動で進むので num += の進め忘れが構造的に起きない"""
    return int(next(_it))
def nxs():
    """文字列を1個読む"""
    return next(_it).decode()
def nexts(n):
    """整数を n 個読んで list で返す。例) A = nexts(N)"""
    return [int(next(_it)) for _ in range(n)]
def nextstr(n):
    """文字列を n 個読んで list で返す"""
    return [next(_it).decode() for _ in range(n)]

'''
zsh "$HOME/Library/Preferences/atcoder-cli-nodejs/python/t.sh" "__DIR__"
zsh "$HOME/Library/Preferences/atcoder-cli-nodejs/python/addtest.sh" "__DIR__"
'''
