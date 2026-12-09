import os

IN_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

_WALK = bytes.maketrans(b"#.SE", b"\x00\x01\x01\x01")
_OPEN = 1
_F = 2
_B = 3


def _expand_walk(
    grid: bytearray, stride: int, src: list, dst: list, mark: int, meet: int
) -> bool:
    dst.clear()
    for u in src:
        up = u - stride
        g = grid[up]
        if g == meet:
            return True
        if g == _OPEN:
            grid[up] = mark
            dst.append(up)
        down = u + stride
        g = grid[down]
        if g == meet:
            return True
        if g == _OPEN:
            grid[down] = mark
            dst.append(down)
        left = u - 1
        g = grid[left]
        if g == meet:
            return True
        if g == _OPEN:
            grid[left] = mark
            dst.append(left)
        right = u + 1
        g = grid[right]
        if g == meet:
            return True
        if g == _OPEN:
            grid[right] = mark
            dst.append(right)
    return False


def _bfs_uni(grid: bytearray, stride: int, start: int, end: int, fr: list, fn: list) -> int:
    fr.clear()
    fn.clear()
    fr.append(start)
    grid[start] = 0
    level = 0
    while fr:
        level += 1
        fn.clear()
        for u in fr:
            up = u - stride
            g = grid[up]
            if up == end:
                return level
            if g:
                grid[up] = 0
                fn.append(up)
            down = u + stride
            g = grid[down]
            if down == end:
                return level
            if g:
                grid[down] = 0
                fn.append(down)
            left = u - 1
            g = grid[left]
            if left == end:
                return level
            if g:
                grid[left] = 0
                fn.append(left)
            right = u + 1
            g = grid[right]
            if right == end:
                return level
            if g:
                grid[right] = 0
                fn.append(right)
        fr, fn = fn, fr
    return -1


def _bfs_bidir(
    grid: bytearray, stride: int, start: int, end: int, fr: list, fn: list, br: list, bn: list
) -> int:
    fr.clear()
    fn.clear()
    br.clear()
    bn.clear()
    fr.append(start)
    br.append(end)
    grid[start] = _F
    grid[end] = _B
    lf = 0
    lb = 0
    while fr and br:
        if len(fr) <= len(br):
            lf += 1
            if _expand_walk(grid, stride, fr, fn, _F, _B):
                return lf + lb
            fr, fn = fn, fr
        else:
            lb += 1
            if _expand_walk(grid, stride, br, bn, _B, _F):
                return lf + lb
            br, bn = bn, br
    return -1


def solve_all(data: bytes) -> bytes:
    i = 0
    d = data
    n = len(d)
    grid_buf = bytearray()
    fr, fn, br, bn = [], [], [], []

    def read_int() -> int:
        nonlocal i
        v = 0
        while i < n:
            b = d[i]
            if 48 <= b <= 57:
                v = v * 10 + (b - 48)
                i += 1
            else:
                break
        return v

    t = read_int()
    i += 1
    out = []
    wall_row = None
    for _ in range(t):
        r = read_int()
        i += 1
        c = read_int()
        i += 1
        stride = c + 2
        cells = stride * (r + 2)
        if len(grid_buf) < cells:
            grid_buf = bytearray(cells)
        grid = grid_buf[:cells]
        if wall_row is None or len(wall_row) != stride:
            wall_row = b"\x00" * stride
        rows = []
        pos = i
        start = end = 0
        for row_i in range(r):
            line = d[pos : pos + c]
            pos += c + 1
            s = line.find(83)
            if s >= 0:
                start = (row_i + 1) * stride + 1 + s
            e = line.find(69)
            if e >= 0:
                end = (row_i + 1) * stride + 1 + e
            rows.append(b"\x00" + line.translate(_WALK) + b"\x00")
        i = pos
        body = wall_row + b"".join(rows) + wall_row
        grid[: len(body)] = body
        area = r * c
        if area < 4096:
            ans = _bfs_uni(grid, stride, start, end, fr, fn)
        else:
            ans = _bfs_bidir(grid, stride, start, end, fr, fn, br, bn)
        out.append(str(ans))
    return "\n".join(out).encode()


def main() -> None:
    in_name = None
    for name in os.listdir(IN_DIR):
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is None:
        os._exit(1)
    with open(os.path.join(IN_DIR, in_name), "rb") as f:
        data = f.read()
    body = solve_all(data)
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, in_name[:-3] + ".out"), "wb") as f:
        f.write(body)


if __name__ == "__main__":
    main()