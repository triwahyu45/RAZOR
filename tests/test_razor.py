import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from trim_output import compress_text  # noqa: E402


def main() -> None:
    noisy = ["\x1b[32m[INFO] compiling module...\x1b[0m" for _ in range(180)]
    noisy.insert(90, "\x1b[31mERROR: undefined symbol 'pid_gain' at main.cpp:42\x1b[0m")
    noisy.append("FAILED: 1 test failed")
    raw = "\n".join(noisy)

    out, stats = compress_text(raw, max_lines=40)
    assert "ERROR: undefined symbol 'pid_gain' at main.cpp:42" in out, out
    assert "FAILED: 1 test failed" in out, out
    assert stats["out_bytes"] <= stats["in_bytes"] * 0.4, stats
    assert "\x1b[" not in out, out

    print(f"ALL RAZOR TESTS PASSED! ({stats['in_lines']} -> {stats['out_lines']} lines, ~{stats['est_tokens_saved']} tokens saved)")


if __name__ == "__main__":
    main()
