import os
import sys


def solve_batch(data):
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out = []

    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        m = n * n
        full = (1 << (n + 1)) - 2  # bits 1..n

        doms = [full] * m
        for i in range(m):
            v = nums[pos]
            pos += 1
            if v:
                doms[i] = 1 << v

        # less_mask[v]: values strictly less than v
        less_mask = [0] * (n + 2)
        for v in range(n + 2):
            less_mask[v] = (1 << v) - 2 if v >= 1 else 0
        greater_mask = [0] * (n + 2)
        for v in range(n + 2):
            greater_mask[v] = full ^ ((1 << (v + 1)) - 2) if v <= n else 0

        right = [[] for _ in range(m)]
        left = [[] for _ in range(m)]
        for _ in range(k):
            r1 = nums[pos]
            c1 = nums[pos + 1]
            r2 = nums[pos + 2]
            c2 = nums[pos + 3]
            pos += 4
            a = r1 * n + c1
            b = r2 * n + c2
            # value(a) < value(b)
            right[a].append(b)
            left[b].append(a)

        peers = []
        for r in range(n):
            for c in range(n):
                lst = []
                base = r * n
                for cc in range(n):
                    if cc != c:
                        lst.append(base + cc)
                for rr in range(n):
                    if rr != r:
                        lst.append(rr * n + c)
                peers.append(lst)

        def propagate(d, todo):
            inq = [0] * m
            for x in todo:
                inq[x] = 1
            pop = todo.pop
            push = todo.append
            while todo:
                i = pop()
                inq[i] = 0
                di = d[i]
                if not di:
                    return False
                if not (di & (di - 1)):
                    for p in peers[i]:
                        dp = d[p]
                        if dp & di:
                            dp ^= di
                            if not dp:
                                return False
                            d[p] = dp
                            if not inq[p]:
                                inq[p] = 1
                                push(p)
                ri = right[i]
                li = left[i]
                if ri or li:
                    min_i = (di & -di).bit_length() - 1
                    max_i = di.bit_length() - 1
                    if ri:
                        gm = greater_mask[min_i]
                        for b in ri:
                            db = d[b]
                            nd = db & gm
                            if nd != db:
                                if not nd:
                                    return False
                                d[b] = nd
                                if not inq[b]:
                                    inq[b] = 1
                                    push(b)
                    if li:
                        lm = less_mask[max_i]
                        for a in li:
                            da = d[a]
                            nd = da & lm
                            if nd != da:
                                if not nd:
                                    return False
                                d[a] = nd
                                if not inq[a]:
                                    inq[a] = 1
                                    push(a)
            return True

        def search(d, start):
            if not propagate(d, start):
                return None
            best_i = -1
            best_c = n + 1
            for i, di in enumerate(d):
                c = di.bit_count()
                if 1 < c < best_c:
                    best_i = i
                    best_c = c
                    if c == 2:
                        break
            if best_i < 0:
                return d
            di = d[best_i]
            while di:
                bit = di & -di
                di ^= bit
                nd = d.copy()
                nd[best_i] = bit
                res = search(nd, [best_i])
                if res is not None:
                    return res
            return None

        result = search(doms, list(range(m)))
        if result is None:
            raise RuntimeError("no solution")
        for r in range(n):
            row = []
            base = r * n
            for c in range(n):
                row.append(str(result[base + c].bit_length() - 1))
            out.append(" ".join(row))

    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for f in os.listdir(in_dir):
        if f.endswith(".in"):
            name = f
            break
    if name is None:
        return
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    text = solve_batch(data)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w", encoding="utf-8") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
