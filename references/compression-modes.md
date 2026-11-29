# RAZOR Compression Modes & CLI Proxies

## 1. Mode Toggles (EN + ID)

| Mode | Command | Behavior |
| :--- | :--- | :--- |
| **`lite`** *(default)* | `razor lite` | Natural EN/ID sentences, zero fluff/greetings/recaps, answer-first. |
| **`full`** | `razor full` | Short fragments, drop articles (`a`/`an`/`the`), bulleted diffs only. |
| **`ultra`** | `razor ultra` | Maximum compression using arrows (`X -> Y`) & symbols. |
| **One-shot detail** | `elaborate` | Full explanation for 1 turn, then auto-resumes previous RAZOR mode. |
| **Off** | `normal mode` | Disables terse mode for the rest of the session. |

### Before / After

- **Normal (60+ tokens)**: *"Sure! I'd be happy to help you with that. The reason your build failed is because..."*
- **`razor lite` (18 tokens)**: *"Build gagal di `auth.py:42` — token expiry pakai `<` bukan `<=`. Sudah diperbaiki dan test lolos."*
- **`razor full` (12 tokens)**: *"`auth.py:42`: `<` -> `<=`. Fixed; tests pass."*

---

## 2. Input Token Compression (`trim_output.py`, `rtk`, `snip`)

- **Built-in zero-dep filter**:
  ```bash
  pytest -v | python -B scripts/trim_output.py --max-lines 40 --stats
  ```
- **Optional OS-wide CLI proxies & Antigravity accelerators**:
  - [`rtk-ai/rtk`](https://github.com/rtk-ai/rtk) (Rust Token Killer) — compresses `git diff`, `pytest`, `cargo`, `npm` by 60–90%.
  - [`edouard-claude/snip`](https://github.com/edouard-claude/snip) — declarative YAML output filters in Go.
  - [`INK-Q/agy-fast`](https://github.com/INK-Q/agy-fast) (MIT, zero-dep Node.js) — non-invasive Antigravity plugin cutting ~34% turns / ~31% token quota via 5 batched local MCP tools (`batch_search`, `quick_outline`, `read_slices`, `apply_edits`+inline verify, `run_checks` with `<= 8.8 KB` inline cap).
  - [`colbymchenry/codegraph`](https://github.com/colbymchenry/codegraph) (MIT, Rust kernel) — 100% local semantic code knowledge graph (`npm install -g @colbymchenry/codegraph`, run `codegraph init` once per large repo, then query via `codegraph explore` with 0 idle MCP overhead).
- **Turn-Consolidation Rules (Zero-Dependency Discipline)**:
  - **Outline-first (`>300` lines)**: Map symbols/headings before reading targeted slices (`<= 150` lines).
  - **Batch independent calls**: Run parallel reads, searches, or chained `edit -> verify` checks in 1 turn instead of 1 call per turn.
  - **Hard inline output cap (`<= 8.8 KB`)**: Head-tail fold verbose test/build logs via `trim_output.py` so tool outputs never spill to disk or bloat prompt cache.
- **Session Hygiene**: Run `/compact` when a chat grows long to summarize history, and avoid switching models mid-chat on large contexts (prevents `cache=0` full re-encoding).
- **Prompt-Cache Protection**: Stay on 1 model per long chat (`>50K` context) — switching models mid-chat resets prompt cache (`cache=0`) and re-bills the full context. Compact or start a fresh chat before `100K`; never waste a `/compact` call on inactive old chats (they cost 0 tokens idle).

---

## 3. On-Demand Plugin & MCP Profile Switcher (`razor_profile.py`)

Cut per-turn system-prompt overhead by keeping non-essential plugins disabled and MCP servers parked in `mcp_disabled.json` until needed:

```bash
python -B scripts/razor_profile.py --config-dir <AGENT_CONFIG_DIR> lean
python -B scripts/razor_profile.py --config-dir <AGENT_CONFIG_DIR> on 3d video
python -B scripts/razor_profile.py --config-dir <AGENT_CONFIG_DIR> off re
python -B scripts/razor_profile.py --config-dir <AGENT_CONFIG_DIR> full
python -B scripts/razor_profile.py --config-dir <AGENT_CONFIG_DIR> restore
```

- **CLI-First**: Prefer `gh`, `ffmpeg`/`ffprobe`, `edge-tts`, and `earshot` directly in shell over permanent MCP servers.
- **Available Packs**: `re`, `video`, `audio`, `3d`, `robotics`, `web`, `mobile`, `data`, `science`, `workspace`, `github`, `gpu`, `dev`, `market` (or pass individual plugin/MCP names).
- **Backup**: First mutation automatically saves `config.json` and `mcp_config.json` under `<AGENT_CONFIG_DIR>/backups/razor_initial_backup/`. Reload or start a new chat for changes to apply.
