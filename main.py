import os
import sys

IN_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

WALL = 1
OPEN = 2
START = 3
EXIT = 4
DONE = 0
BACK = 7

MAX_PAD = 122 * 122
_GRID = bytearray(WALL * MAX_PAD)
_FR: list[int] = []
_FN: list[int] = []
_BR: list[int] = []
_BN: list[int] = []
_XLATE = bytes.maketrans(b"#.SE", bytes([WALL, OPEN, START, EXIT]))


def find_input_path() -> str:
    for name in os.listdir(IN_DIR):
        if name.endswith(".in"):
            return os.path.join(IN_DIR, name)
    sys.exit(1)


def _expand(
    grid: bytearray,
    stride: int,
    src: list[int],
    dst: list[int],
    mark: int,
    meet: int,
) -> int | None:
    dst.clear()
    for u in src:
        up = u - stride
        g = grid[up]
        if g == meet:
            return up
        if g == OPEN:
            grid[up] = mark
            dst.append(up)
        down = u + stride
        g = grid[down]
        if g == meet:
            return down
        if g == OPEN:
            grid[down] = mark
            dst.append(down)
        left = u - 1
        g = grid[left]
        if g == meet:
            return left
        if g == OPEN:
            grid[left] = mark
            dst.append(left)
        right = u + 1
        g = grid[right]
        if g == meet:
            return right
        if g == OPEN:
            grid[right] = mark
            dst.append(right)
    return None


def bfs_level(grid: bytearray, stride: int, start: int, end: int) -> int:
    fr = _FR
    fn = _FN
    br = _BR
    bn = _BN
    fr.clear()
    fn.clear()
    br.clear()
    bn.clear()
    fr.append(start)
    br.append(end)
    grid[start] = DONE
    grid[end] = BACK
    lf = 0
    lb = 0
    while fr and br:
        if len(fr) <= len(br):
            lf += 1
            hit = _expand(grid, stride, fr, fn, DONE, BACK)
            if hit is not None:
                return lf + lb
            fr, fn = fn, fr
        else:
            lb += 1
            hit = _expand(grid, stride, br, bn, BACK, DONE)
            if hit is not None:
                return lf + lb
            br, bn = bn, br
    return -1


def solve_all(data: bytes) -> bytes:
    n = len(data)
    i = 0
    d = data

    def read_int() -> int:
        nonlocal i
        v = 0
        while True:
            b = d[i]
            if 48 <= b <= 57:
                v = v * 10 + (b - 48)
                i += 1
            else:
                break
        return v

    t = read_int()
    i += 1
    out_parts: list[bytes] = []
    grid = _GRID
    xlate = _XLATE
    for _ in range(t):
        r = read_int()
        i += 1
        c = read_int()
        i += 1
        stride = c + 2
        start = end = 0
        top = (r + 1) * stride
        for col in range(stride):
            grid[col] = WALL
            grid[top + col] = WALL
        for row in range(1, r + 1):
            base = row * stride + 1
            grid[base - 1] = WALL
            grid[base + c] = WALL
            row_b = d[i : i + c]
            i += c + 1
            chunk = row_b.translate(xlate)
            grid[base : base + c] = chunk
            for col in range(c):
                v = chunk[col]
                if v == START:
                    start = base + col
                elif v == EXIT:
                    end = base + col
        ans = bfs_level(grid, stride, start, end)
        out_parts.append(str(ans).encode())
    return b"\n".join(out_parts)


def main() -> None:
    in_path = find_input_path()
    fd = os.open(in_path, os.O_RDONLY)
    try:
        data = os.read(fd, 10_000_000)
    finally:
        os.close(fd)
    body = solve_all(data)
    out_name = os.path.basename(in_path)[:-3] + ".out"
    out_path = os.path.join(OUT_DIR, out_name)
    os.makedirs(OUT_DIR, exist_ok=True)
    fd = os.open(out_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.write(fd, body)
    finally:
        os.close(fd)


if __name__ == "__main__":
    main()