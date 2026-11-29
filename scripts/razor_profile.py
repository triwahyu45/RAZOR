#!/usr/bin/env python3
"""
razor_profile.py — On-demand plugin & MCP profile switcher for agent configs.

Zero external dependencies (Python 3.10+ stdlib).
Operates strictly inside the directory passed via `--config-dir` (or `RAZOR_CONFIG_DIR`).
Never prints MCP headers, env vars, args, or secret values.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

DEFAULT_LEAN_PLUGINS = [
    "agy-fast",
    "chrome-devtools-plugin",
    "gemini-api",
    "modern-web-guidance-plugin",
]

PACKS: dict[str, dict[str, list[str]]] = {
    "re": {"plugins": [], "mcps": ["rea"]},
    "video": {
        "plugins": ["invideo"],
        "mcps": ["showtime", "ffmpeg-skill", "kinocut", "edge-tts-mcp", "earshot"],
    },
    "audio": {"plugins": [], "mcps": ["earshot", "edge-tts-mcp"]},
    "3d": {"plugins": [], "mcps": ["kura", "freecad", "vroid-studio"]},
    "robotics": {"plugins": ["robotics"], "mcps": []},
    "web": {
        "plugins": [
            "chrome-devtools-plugin",
            "cloudflare",
            "context7",
            "firebase",
            "figma",
            "mobbin",
            "canva",
            "modern-web-guidance-plugin",
            "google-developer-knowledge",
            "google_maps_platform",
        ],
        "mcps": [],
    },
    "mobile": {"plugins": ["android-cli-plugin", "flutter"], "mcps": []},
    "data": {"plugins": ["data-agent-kit-plugin"], "mcps": []},
    "science": {
        "plugins": [
            "chemistry",
            "genomics",
            "structural-biology",
            "scientific-literature",
            "science-overview",
        ],
        "mcps": [],
    },
    "workspace": {
        "plugins": ["gdrive", "gmail", "notion", "linear", "stripe"],
        "mcps": [],
    },
    "github": {"plugins": [], "mcps": ["github-mcp-server"]},
    "gpu": {"plugins": [], "mcps": ["colab-mcp"]},
    "dev": {
        "plugins": ["google-antigravity-sdk", "context7", "chrome-devtools-plugin"],
        "mcps": ["github-mcp-server"],
    },
    "market": {"plugins": [], "mcps": ["mcpmarket"]},
}


def _atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=str(path.parent),
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(data, fh, indent=2)
            fh.write("\n")
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def _load_json(path: Path, default: dict[str, Any]) -> dict[str, Any]:
    if not path.is_file():
        return dict(default)
    with path.open("r", encoding="utf-8") as fh:
        loaded = json.load(fh)
    if not isinstance(loaded, dict):
        raise ValueError(f"Expected JSON object in {path.name}")
    return loaded


def _paths(config_dir: Path) -> dict[str, Path]:
    return {
        "config": config_dir / "config.json",
        "mcp": config_dir / "mcp_config.json",
        "mcp_disabled": config_dir / "mcp_disabled.json",
        "backup_dir": config_dir / "backups" / "razor_initial_backup",
    }


def _is_plugin_enabled(entry: Any) -> bool:
    if isinstance(entry, dict):
        return entry.get("enabled", True) is not False
    return True


def create_backup(config_dir: Path, force: bool = False) -> Path:
    p = _paths(config_dir)
    backup_dir = p["backup_dir"]
    if backup_dir.exists() and not force:
        return backup_dir
    backup_dir.mkdir(parents=True, exist_ok=True)
    for key in ("config", "mcp"):
        src = p[key]
        if src.is_file():
            shutil.copy2(src, backup_dir / src.name)
    return backup_dir


def get_status(config_dir: Path) -> dict[str, Any]:
    p = _paths(config_dir)
    cfg = _load_json(p["config"], {"plugins": {}})
    mcp = _load_json(p["mcp"], {"mcpServers": {}})
    mcp_dis = _load_json(p["mcp_disabled"], {"mcpServers": {}})

    plugins = cfg.get("plugins", {})
    enabled_plugins = sorted(k for k, v in plugins.items() if _is_plugin_enabled(v))
    disabled_plugins = sorted(k for k, v in plugins.items() if not _is_plugin_enabled(v))
    active_mcps = sorted((mcp.get("mcpServers") or {}).keys())
    disabled_mcps = sorted((mcp_dis.get("mcpServers") or {}).keys())

    return {
        "enabled_plugins": enabled_plugins,
        "disabled_plugins": disabled_plugins,
        "active_mcps": active_mcps,
        "disabled_mcps": disabled_mcps,
        "has_backup": p["backup_dir"].is_dir(),
    }


def apply_lean(
    config_dir: Path,
    keep_plugins: list[str] | None = None,
    keep_mcps: list[str] | None = None,
) -> dict[str, Any]:
    create_backup(config_dir, force=False)
    p = _paths(config_dir)

    keep_p = set(DEFAULT_LEAN_PLUGINS if keep_plugins is None else keep_plugins)
    keep_m = set([] if keep_mcps is None else keep_mcps)

    cfg = _load_json(p["config"], {"plugins": {}})
    plugins = cfg.setdefault("plugins", {})
    for name, entry in plugins.items():
        if not isinstance(entry, dict):
            entry = {}
            plugins[name] = entry
        entry["enabled"] = name in keep_p
    _atomic_write_json(p["config"], cfg)

    mcp = _load_json(p["mcp"], {"mcpServers": {}})
    mcp_dis = _load_json(p["mcp_disabled"], {"mcpServers": {}})
    active = dict(mcp.get("mcpServers") or {})
    disabled = dict(mcp_dis.get("mcpServers") or {})

    new_active: dict[str, Any] = {}
    for name, spec in active.items():
        if name in keep_m:
            new_active[name] = spec
        else:
            disabled[name] = spec

    mcp["mcpServers"] = new_active
    mcp_dis["mcpServers"] = disabled
    _atomic_write_json(p["mcp"], mcp)
    _atomic_write_json(p["mcp_disabled"], mcp_dis)
    return get_status(config_dir)


def _expand_targets(
    targets: list[str],
    known_plugins: set[str],
    known_mcps: set[str],
) -> tuple[set[str], set[str], list[str]]:
    want_plugins: set[str] = set()
    want_mcps: set[str] = set()
    unknown: list[str] = []

    for item in targets:
        if item in PACKS:
            want_plugins.update(PACKS[item]["plugins"])
            want_mcps.update(PACKS[item]["mcps"])
        elif item in known_plugins or item in known_mcps:
            if item in known_plugins:
                want_plugins.add(item)
            if item in known_mcps:
                want_mcps.add(item)
        else:
            unknown.append(item)

    return want_plugins, want_mcps, unknown


def toggle_targets(config_dir: Path, targets: list[str], enable: bool) -> dict[str, Any]:
    create_backup(config_dir, force=False)
    p = _paths(config_dir)

    cfg = _load_json(p["config"], {"plugins": {}})
    mcp = _load_json(p["mcp"], {"mcpServers": {}})
    mcp_dis = _load_json(p["mcp_disabled"], {"mcpServers": {}})

    plugins = cfg.setdefault("plugins", {})
    active = dict(mcp.get("mcpServers") or {})
    disabled = dict(mcp_dis.get("mcpServers") or {})

    known_plugins = set(plugins.keys())
    known_mcps = set(active.keys()) | set(disabled.keys())
    want_plugins, want_mcps, unknown = _expand_targets(targets, known_plugins, known_mcps)

    for name in want_plugins:
        if name in plugins:
            entry = plugins[name] if isinstance(plugins[name], dict) else {}
            entry["enabled"] = enable
            plugins[name] = entry

    if enable:
        for name in want_mcps:
            if name in disabled:
                active[name] = disabled.pop(name)
    else:
        for name in want_mcps:
            if name in active:
                disabled[name] = active.pop(name)

    mcp["mcpServers"] = active
    mcp_dis["mcpServers"] = disabled

    _atomic_write_json(p["config"], cfg)
    _atomic_write_json(p["mcp"], mcp)
    _atomic_write_json(p["mcp_disabled"], mcp_dis)

    status = get_status(config_dir)
    status["unknown_targets"] = unknown
    return status


def apply_full(config_dir: Path) -> dict[str, Any]:
    create_backup(config_dir, force=False)
    p = _paths(config_dir)

    cfg = _load_json(p["config"], {"plugins": {}})
    plugins = cfg.setdefault("plugins", {})
    for name, entry in plugins.items():
        if not isinstance(entry, dict):
            entry = {}
            plugins[name] = entry
        entry["enabled"] = True
    _atomic_write_json(p["config"], cfg)

    mcp = _load_json(p["mcp"], {"mcpServers": {}})
    mcp_dis = _load_json(p["mcp_disabled"], {"mcpServers": {}})
    active = dict(mcp.get("mcpServers") or {})
    disabled = dict(mcp_dis.get("mcpServers") or {})
    active.update(disabled)

    mcp["mcpServers"] = active
    mcp_dis["mcpServers"] = {}
    _atomic_write_json(p["mcp"], mcp)
    _atomic_write_json(p["mcp_disabled"], mcp_dis)
    return get_status(config_dir)


def restore_backup(config_dir: Path) -> dict[str, Any]:
    p = _paths(config_dir)
    backup_dir = p["backup_dir"]
    if not backup_dir.is_dir():
        raise FileNotFoundError("Initial backup not found; nothing to restore.")

    for key in ("config", "mcp"):
        bak = backup_dir / p[key].name
        if bak.is_file():
            shutil.copy2(bak, p[key])

    if p["mcp_disabled"].is_file():
        p["mcp_disabled"].unlink()

    return get_status(config_dir)


def _print_status(status: dict[str, Any]) -> None:
    print(
        f"Plugins: {len(status['enabled_plugins'])} enabled, "
        f"{len(status['disabled_plugins'])} disabled"
    )
    print(f"  Enabled : {', '.join(status['enabled_plugins']) or '(none)'}")
    print(
        f"MCPs   : {len(status['active_mcps'])} active, "
        f"{len(status['disabled_mcps'])} disabled"
    )
    print(f"  Active  : {', '.join(status['active_mcps']) or '(none)'}")
    print(f"  Disabled: {', '.join(status['disabled_mcps']) or '(none)'}")
    print(f"Backup : {'present' if status['has_backup'] else 'missing'}")
    if status.get("unknown_targets"):
        print(f"Unknown: {', '.join(status['unknown_targets'])}")


def _resolve_config_dir(raw: str | None) -> Path:
    val = raw or os.environ.get("RAZOR_CONFIG_DIR", "")
    if not val:
        print(
            "ERROR: Pass --config-dir <DIR> or set RAZOR_CONFIG_DIR.",
            file=sys.stderr,
        )
        sys.exit(2)
    path = Path(val).resolve()
    if not path.is_dir():
        print(f"ERROR: Config directory does not exist: {path}", file=sys.stderr)
        sys.exit(2)
    return path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="On-demand plugin & MCP profile switcher for RAZOR."
    )
    parser.add_argument(
        "--config-dir",
        help="Agent configuration directory (or set RAZOR_CONFIG_DIR).",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Show active/disabled plugin and MCP counts.")
    sub.add_parser("packs", help="List available domain packs.")

    p_bak = sub.add_parser("backup", help="Create initial config backup.")
    p_bak.add_argument("--force", action="store_true", help="Overwrite existing backup.")

    p_lean = sub.add_parser("lean", help="Disable non-essential plugins and all MCPs.")
    p_lean.add_argument("--keep-plugins", nargs="*", default=None)
    p_lean.add_argument("--keep-mcps", nargs="*", default=None)

    p_on = sub.add_parser("on", help="Enable one or more packs, plugins, or MCPs.")
    p_on.add_argument("targets", nargs="+")

    p_off = sub.add_parser("off", help="Disable one or more packs, plugins, or MCPs.")
    p_off.add_argument("targets", nargs="+")

    sub.add_parser("full", help="Enable all installed plugins and all MCPs.")
    sub.add_parser("restore", help="Restore initial config.json and mcp_config.json.")

    args = parser.parse_args()

    if args.cmd == "packs":
        for name, spec in sorted(PACKS.items()):
            pl = ", ".join(spec["plugins"]) or "-"
            mc = ", ".join(spec["mcps"]) or "-"
            print(f"{name:10s} | plugins: {pl} | mcps: {mc}")
        return 0

    config_dir = _resolve_config_dir(args.config_dir)

    if args.cmd == "status":
        _print_status(get_status(config_dir))
    elif args.cmd == "backup":
        bdir = create_backup(config_dir, force=args.force)
        print(f"Backup ready: {bdir}")
    elif args.cmd == "lean":
        _print_status(apply_lean(config_dir, args.keep_plugins, args.keep_mcps))
        print("Note: Reload window or start a new chat for plugin/MCP changes to apply.")
    elif args.cmd == "on":
        _print_status(toggle_targets(config_dir, args.targets, enable=True))
        print("Note: Reload window or start a new chat for plugin/MCP changes to apply.")
    elif args.cmd == "off":
        _print_status(toggle_targets(config_dir, args.targets, enable=False))
        print("Note: Reload window or start a new chat for plugin/MCP changes to apply.")
    elif args.cmd == "full":
        _print_status(apply_full(config_dir))
        print("Note: Reload window or start a new chat for plugin/MCP changes to apply.")
    elif args.cmd == "restore":
        _print_status(restore_backup(config_dir))
        print("Restored initial backup. Reload window or start a new chat.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
