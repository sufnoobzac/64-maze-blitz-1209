import os
import sys
from array import array

WALL = 35
IN_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
MAX_PAD = 122 * 122
_Q = array("I", (0 for _ in range(MAX_PAD)))
_DIST = array("H", (0 for _ in range(MAX_PAD)))
_GRID = bytearray(b"#" * MAX_PAD)


def find_input_path() -> str:
    for name in os.listdir(IN_DIR):
        if name.endswith(".in"):
            return os.path.join(IN_DIR, name)
    sys.exit(1)


def bfs(grid: bytearray, stride: int, start: int, end: int) -> int:
    dist = _DIST
    q = _Q
    head = 0
    tail = 1
    touched = []
    q[0] = start
    dist[start] = 1
    touched.append(start)
    while head < tail:
        u = q[head]
        head += 1
        d = dist[u]
        ur = u // stride
        for off in (-stride, stride, -1, 1):
            v = u + off
            if off in (-1, 1) and v // stride != ur:
                continue
            if grid[v] == WALL or dist[v]:
                continue
            if v == end:
                for p in touched:
                    dist[p] = 0
                return d
            dist[v] = d + 1
            touched.append(v)
            q[tail] = v
            tail += 1
    for p in touched:
        dist[p] = 0
    return -1


def solve_all(data: bytes) -> bytes:
    lines = data.splitlines()
    t = int(lines[0])
    out_parts: list[bytes] = []
    idx = 1
    for _ in range(t):
        dim = lines[idx]
        idx += 1
        sp = dim.find(32)
        r = int(dim[:sp])
        c = int(dim[sp + 1 :])
        stride = c + 2
        grid = _GRID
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
            grid[base : base + c] = row_b
            for col in range(c):
                ch = row_b[col]
                if ch == 83:
                    start = base + col
                elif ch == 69:
                    end = base + col
        ans = bfs(grid, stride, start, end)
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