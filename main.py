import os

# Bitmask lookup tables for values 1..8 (mask bits start at bit 1).
_ALL = (1 << 9) - 2
_GT = [0] * 512
_LT = [0] * 512
for _m in range(1, 512):
    _lo = (_m & -_m).bit_length() - 1
    _hi = _m.bit_length() - 1
    _GT[_m] = _ALL & ~((1 << (_lo + 1)) - 2)
    _LT[_m] = (1 << _hi) - 2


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
        full = (1 << (n + 1)) - 2

        doms = [full] * m
        for i in range(m):
            v = nums[pos]
            pos += 1
            if v:
                doms[i] = 1 << v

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

        units = []
        for r in range(n):
            units.append([r * n + c for c in range(n)])
        for c in range(n):
            units.append([r * n + c for r in range(n)])
        uflag = [0] * m
        for r in range(n):
            for c in range(n):
                uflag[r * n + c] = (1 << r) | (1 << (n + c))
        all_units = (1 << (2 * n)) - 1
        n_units = 2 * n
        degree = [len(right[i]) + len(left[i]) for i in range(m)]
        order = sorted(range(m), key=lambda i: -degree[i])

        def propagate(d, todo, dirty):
            inq = [0] * m
            for x in todo:
                inq[x] = 1
            pop = todo.pop
            push = todo.append
            while True:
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
                                dirty |= uflag[p]
                                if not inq[p]:
                                    inq[p] = 1
                                    push(p)
                    ri = right[i]
                    li = left[i]
                    if ri or li:
                        if ri:
                            gm = _GT[di]
                            for b in ri:
                                db = d[b]
                                nd = db & gm
                                if nd != db:
                                    if not nd:
                                        return False
                                    d[b] = nd
                                    dirty |= uflag[b]
                                    if not inq[b]:
                                        inq[b] = 1
                                        push(b)
                        if li:
                            lm = _LT[di]
                            for a in li:
                                da = d[a]
                                nd = da & lm
                                if nd != da:
                                    if not nd:
                                        return False
                                    d[a] = nd
                                    dirty |= uflag[a]
                                    if not inq[a]:
                                        inq[a] = 1
                                        push(a)
                if not dirty:
                    return True
                cur = dirty
                dirty = 0
                while cur:
                    lsb = cur & -cur
                    cur ^= lsb
                    u = lsb.bit_length() - 1
                    if u >= n_units:
                        break
                    unit = units[u]
                    once = 0
                    twice = 0
                    for i in unit:
                        di = d[i]
                        twice |= once & di
                        once |= di
                    uniq = once & ~twice
                    if uniq:
                        for i in unit:
                            di = d[i]
                            new = di & uniq
                            if new and new != di:
                                if new & (new - 1):
                                    return False
                                d[i] = new
                                dirty |= uflag[i]
                                if not inq[i]:
                                    inq[i] = 1
                                    push(i)

        def search(d, start, dirty):
            if not propagate(d, start, dirty):
                return None
            best_i = -1
            best_c = n + 1
            for i in order:
                di = d[i]
                c = di.bit_count()
                if 1 < c < best_c:
                    best_i = i
                    best_c = c
                    if c == 2:
                        break
            if best_i < 0:
                return d
            bits = []
            di = d[best_i]
            while di:
                bit = di & -di
                di ^= bit
                bits.append(bit)
            for bit in bits:
                nd = d.copy()
                nd[best_i] = bit
                res = search(nd, [best_i], uflag[best_i])
                if res is not None:
                    return res
            return None

        result = search(doms, list(range(m)), all_units)
        if result is None:
            raise RuntimeError("no solution")
        for r in range(n):
            base = r * n
            out.append(
                " ".join(str(result[base + c].bit_length() - 1) for c in range(n))
            )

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
