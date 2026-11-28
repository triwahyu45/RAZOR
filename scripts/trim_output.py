#!/usr/bin/env python3
"""trim_output.py — Strip ANSI codes, collapse duplicates, preserve errors/warnings, and bound log lines."""

from __future__ import annotations

import argparse
import re
import sys

ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
KEEP_RE = re.compile(r"(error|fail|failed|exception|traceback|warn|warning|pass|passed|critical|fatal)", re.I)


def compress_text(raw: str, max_lines: int = 40) -> tuple[str, dict[str, int]]:
    clean_lines: list[str] = []
    prev = None
    dup_count = 0

    for line in raw.splitlines():
        s = ANSI_RE.sub("", line).rstrip()
        if not s:
            continue
        if s == prev:
            dup_count += 1
            continue
        if dup_count:
            clean_lines.append(f"... (repeated {dup_count}x)")
            dup_count = 0
        clean_lines.append(s)
        prev = s
    if dup_count:
        clean_lines.append(f"... (repeated {dup_count}x)")

    if len(clean_lines) <= max_lines:
        out_lines = clean_lines
    else:
        head_n = max(4, max_lines // 4)
        tail_n = max(6, max_lines // 3)
        head = clean_lines[:head_n]
        tail = clean_lines[-tail_n:]
        mid = [l for l in clean_lines[head_n:-tail_n] if KEEP_RE.search(l)]
        budget = max(0, max_lines - len(head) - len(tail))
        mid_kept = mid[:budget]
        omitted = len(clean_lines) - len(head) - len(mid_kept) - len(tail)
        out_lines = head + ([f"... ({omitted} routine lines omitted) ..."] if omitted > 0 else []) + mid_kept + tail

    out = "\n".join(out_lines)
    stats = {
        "in_bytes": len(raw.encode("utf-8")),
        "out_bytes": len(out.encode("utf-8")),
        "in_lines": len(raw.splitlines()),
        "out_lines": len(out_lines),
        "est_tokens_saved": max(0, (len(raw) - len(out)) // 4),
    }
    return out, stats


def main() -> None:
    p = argparse.ArgumentParser(description="Compress noisy CLI logs while preserving errors/warnings.")
    p.add_argument("file", nargs="?", help="Optional file path (defaults to stdin)")
    p.add_argument("--max-lines", type=int, default=40, help="Max output lines (default: 40)")
    p.add_argument("--stats", action="store_true", help="Print compression stats to stderr")
    args = p.parse_args()

    raw = open(args.file, encoding="utf-8", errors="replace").read() if args.file else sys.stdin.read()
    out, stats = compress_text(raw, max_lines=max(10, args.max_lines))
    print(out)
    if args.stats:
        pct = (1 - stats["out_bytes"] / stats["in_bytes"]) * 100 if stats["in_bytes"] else 0.0
        print(
            f"[RAZOR] {stats['in_lines']} -> {stats['out_lines']} lines | "
            f"{pct:.1f}% smaller (~{stats['est_tokens_saved']} tokens saved)",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
