import os
import sys

IN_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

WALL = 1
OPEN = 2
START = 3
EXIT = 4
DONE = 0

MAX_PAD = 122 * 122
_GRID = bytearray(WALL * MAX_PAD)
_FR: list[int] = []
_FN: list[int] = []
_XLATE = bytes.maketrans(b"#.SE", bytes([WALL, OPEN, START, EXIT]))


def find_input_path() -> str:
    for name in os.listdir(IN_DIR):
        if name.endswith(".in"):
            return os.path.join(IN_DIR, name)
    sys.exit(1)


def bfs_level(grid: bytearray, stride: int, start: int, end: int) -> int:
    fr = _FR
    fn = _FN
    fr.clear()
    fn.clear()
    fr.append(start)
    grid[start] = DONE
    level = 0
    while fr:
        level += 1
        fn.clear()
        for u in fr:
            up = u - stride
            g = grid[up]
            if g > 1:
                if up == end:
                    return level
                grid[up] = DONE
                fn.append(up)
            down = u + stride
            g = grid[down]
            if g > 1:
                if down == end:
                    return level
                grid[down] = DONE
                fn.append(down)
            left = u - 1
            g = grid[left]
            if g > 1:
                if left == end:
                    return level
                grid[left] = DONE
                fn.append(left)
            right = u + 1
            g = grid[right]
            if g > 1:
                if right == end:
                    return level
                grid[right] = DONE
                fn.append(right)
        fr, fn = fn, fr
    return -1


def solve_all(data: bytes) -> bytes:
    lines = data.splitlines()
    t = int(lines[0])
    out_parts: list[bytes] = []
    idx = 1
    grid = _GRID
    xlate = _XLATE
    for _ in range(t):
        dim = lines[idx]
        idx += 1
        sp = dim.find(32)
        r = int(dim[:sp])
        c = int(dim[sp + 1 :])
        stride = c + 2
        start = end = 0
        for col in range(stride):
            grid[col] = WALL
            grid[(r + 1) * stride + col] = WALL
        for row in range(1, r + 1):
            base = row * stride + 1
            row_b = lines[idx]
            idx += 1
            grid[base - 1] = WALL
            grid[base + c] = WALL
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