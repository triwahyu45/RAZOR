import json
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from razor_profile import (  # noqa: E402
    apply_full,
    apply_lean,
    get_status,
    restore_backup,
    toggle_targets,
)
from trim_output import compress_text  # noqa: E402


def test_trim_output() -> None:
    noisy = ["\x1b[32m[INFO] compiling module...\x1b[0m" for _ in range(180)]
    noisy.insert(90, "\x1b[31mERROR: undefined symbol 'pid_gain' at main.cpp:42\x1b[0m")
    noisy.append("FAILED: 1 test failed")
    raw = "\n".join(noisy)

    out, stats = compress_text(raw, max_lines=40)
    assert "ERROR: undefined symbol 'pid_gain' at main.cpp:42" in out, out
    assert "FAILED: 1 test failed" in out, out
    assert stats["out_bytes"] <= stats["in_bytes"] * 0.4, stats
    assert "\x1b[" not in out, out
    print(
        f"trim_output OK ({stats['in_lines']} -> {stats['out_lines']} lines, "
        f"~{stats['est_tokens_saved']} tokens saved)"
    )


def test_razor_profile() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        cfg_dir = Path(tmp)
        initial_cfg = {
            "plugins": {
                "agy-fast": {"enabled": True},
                "chrome-devtools-plugin": {"enabled": True, "installedFrom": {"id": "p1"}},
                "gemini-api": {"enabled": True, "installedFrom": {"id": "p2"}},
                "modern-web-guidance-plugin": {"enabled": True},
                "figma": {"installedFrom": {"id": "p3"}},
                "robotics": {"installedFrom": {"id": "p4"}},
            },
            "sidecars": {"swarm/swarm_board": {"schemaVersion": 1}},
            "userSettings": {"themeMode": "THEME_MODE_DARK"},
        }
        secret_marker = "dummy-header-val-not-logged"
        initial_mcp = {
            "mcpServers": {
                "codegraph": {"command": "codegraph.cmd", "args": ["serve", "--mcp"]},
                "rea": {"command": "node", "args": ["rea.mjs"]},
                "kura": {"command": "python", "args": ["server.py"]},
                "github-mcp-server": {
                    "serverUrl": "https://example.invalid/mcp",
                    "headers": {"X-Test-Auth": secret_marker},
                },
            }
        }
        (cfg_dir / "config.json").write_text(json.dumps(initial_cfg), encoding="utf-8")
        (cfg_dir / "mcp_config.json").write_text(json.dumps(initial_mcp), encoding="utf-8")

        st_lean = apply_lean(cfg_dir)
        assert st_lean["has_backup"] is True
        assert st_lean["enabled_plugins"] == ["agy-fast"]
        assert st_lean["active_mcps"] == ["codegraph"]
        assert st_lean["disabled_mcps"] == ["github-mcp-server", "kura", "rea"]

        cfg_after_lean = json.loads((cfg_dir / "config.json").read_text(encoding="utf-8"))
        assert cfg_after_lean["sidecars"] == initial_cfg["sidecars"]
        assert cfg_after_lean["userSettings"] == initial_cfg["userSettings"]

        st_on = toggle_targets(cfg_dir, ["re", "kura", "figma"], enable=True)
        assert "figma" in st_on["enabled_plugins"]
        assert st_on["active_mcps"] == ["codegraph", "kura", "rea"]

        st_off = toggle_targets(cfg_dir, ["re"], enable=False)
        assert st_off["active_mcps"] == ["codegraph", "kura"]
        assert "rea" in st_off["disabled_mcps"]

        st_full = apply_full(cfg_dir)
        assert len(st_full["disabled_plugins"]) == 0
        assert st_full["active_mcps"] == ["codegraph", "github-mcp-server", "kura", "rea"]

        # CLI stdout must never leak header values
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPTS / "razor_profile.py"),
                "--config-dir",
                str(cfg_dir),
                "status",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        assert secret_marker not in proc.stdout

        st_restored = restore_backup(cfg_dir)
        assert st_restored["active_mcps"] == ["codegraph", "github-mcp-server", "kura", "rea"]
        assert not (cfg_dir / "mcp_disabled.json").exists()
        restored_mcp = json.loads((cfg_dir / "mcp_config.json").read_text(encoding="utf-8"))
        assert restored_mcp == initial_mcp
        assert get_status(cfg_dir)["has_backup"] is True
        print("razor_profile OK (lean, on, off, full, restore, zero-secret stdout)")


def main() -> None:
    test_trim_output()
    test_razor_profile()
    print("ALL RAZOR TESTS PASSED!")


if __name__ == "__main__":
    main()
