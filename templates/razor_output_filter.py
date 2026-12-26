"""Compact noisy CLI stdout: keeps summary, errors, and exact line bounds."""
import sys
from pathlib import Path


def compact_log(text: str, max_lines: int = 40) -> str:
    lines = text.splitlines()
    hits = [f"L{i}: {l[:160]}" for i, l in enumerate(lines, 1) if any(k in l.lower() for k in ("error", "fail", "warn", "panic", "traceback"))]
    head = lines[:8]
    tail = lines[-8:] if len(lines) > 16 else []
    out = [f"[razor] {len(lines)} lines -> {len(hits)} diagnostic hits"]
    out.extend(head)
    if hits:
        out.append("--- diagnostics ---")
        out.extend(hits[:max_lines])
    if tail:
        out.append("--- tail ---")
        out.extend(tail)
    return "\n".join(out)


if __name__ == "__main__":
    data = Path(sys.argv[1]).read_text(encoding="utf-8", errors="ignore") if len(sys.argv) > 1 else sys.stdin.read()
    print(compact_log(data))
