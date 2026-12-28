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
  - [`rtk-ai/rtk`](https://github.com/rtk-ai/rtk) (Rust Token Killer, `v1.4.0+`) — compresses `git diff`, `pytest`, `cargo`, `npm` by 60–90%. Native Antigravity setup: `rtk init -g --agent antigravity` + restart once; verify with `rtk gain` *(if `winget` blocks user-scope from an elevated Windows shell, extract the SHA-256-verified official GitHub Release zip to `%LOCALAPPDATA%\Programs\rtk\` and append to User `PATH` idempotently, matching the exact filename line in multi-line checksum files)*.
  - [`edouard-claude/snip`](https://github.com/edouard-claude/snip) — declarative YAML output filters in Go.
  - [`INK-Q/agy-fast`](https://github.com/INK-Q/agy-fast) (MIT, zero-dep Node.js) — non-invasive Antigravity plugin cutting ~34% turns / ~31% token quota via 5 batched local MCP tools (`batch_search`, `quick_outline`, `read_slices`, `apply_edits`+inline verify, `run_checks` with `<= 8.8 KB` inline cap).
  - [`colbymchenry/codegraph`](https://github.com/colbymchenry/codegraph) (MIT, Rust kernel) — 100% local semantic code knowledge graph (`npm install -g @colbymchenry/codegraph`, run `codegraph init` once per large repo, then query via `codegraph explore` with 0 idle MCP overhead).
  - [`headroomlabs-ai/headroom`](https://github.com/headroomlabs-ai/headroom) (Apache-2.0, `uv tool install headroom-ai`) — local context-compression proxy stripping noisy tool outputs/JSON/logs (`21–57%` fewer input tokens, `90%+` on repeated arrays/logs) before hitting the LLM.
  - [`JuliusBrussee/caveman`](https://github.com/JuliusBrussee/caveman) (Apache-2.0, local companion skill) — ultra-terse output voice cutting ~65% output tokens while preserving exact payload/negations.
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

---

## 4. Antigravity 4× KV-Cache Laws & Auto-MCP Lifecycle

Cached prefix reads receive a **~95% discount** (`$0.15/1M` vs `$3/1M` fresh read), while thinking and output tokens are **never cached** (`$15/1M` = `100×` cached input):

1. **Prefix-Exact Match (Static Top)**: Never place dynamic timestamps, turn numbers, or TODO lists inside `GEMINI.md` or `always_on` rules (a 1-token change near the top drops cache from `86% -> 0%` every turn). Keep `always_on` rules compact (`<< 20K` cap) and route topic-specific rules into `rules/*.md` with `trigger: model_decision`.
2. **Stay Warm for the Same Job**: Opening a new chat starts 100% cold (`4×` quota cost on the same project). Stay in one warm chat while working on the same task; start a fresh chat only when switching domains.
3. **Never Hop Models or Toggle MCPs Mid-Chat**: Every model maintains a separate KV cache. Use **Orchestrator** (plan once on high model, execute consecutively on fast model: ~19% faster, ~24% less quota) and set `/effort medium` default (`low` quick edits, `high`/`extra` hard work only).
4. **Surgical Context Control**: Pass `@file` or `Ctrl+L` selections instead of pasting long logs; use `/btw <question>` for side questions (excluded from main history), `Undo to this point` instead of arguing in chat, and focused `/compact keep key decisions, file paths, and failing tests, then do the next step`.
5. **Automated MCP Lifecycle**: Agents keep the profile **`lean`** by default, automatically run `razor_profile.py on <pack>` only when a task genuinely needs an MCP with no CLI equivalent, and automatically revert via `razor_profile.py lean` once that task finishes (changes apply on reload/new chat without breaking the active turn's cache).

---

## 5. Honest Verification & Anti-Hallucination Pitfalls (Zero-Waste QA)

1. **Vision Anti-Sycophancy (`vision-anti-sycophancy`)**:
   - Sending a leading YES/NO confirmation checklist to a vision model causes rubber-stamp `9/9 YES` hallucinations on broken frames and wastes revision rounds.
   - Always prompt **blind adversarial LEFT-vs-RIGHT literal pixel descriptions** (exact object size, color, position, overlap, clipping, and motion lag) and use an independent cross-family vision critic when auditing visual parity.
2. **Honest Candidate-vs-Reference Metrics (`orbit-v2-anti-cheating`)**:
   - Never substitute temporal self-SSIM (frame `t` vs `t-1`) for real candidate-vs-reference SSIM, never crop `ref_frames/` as shortcut assets, and run visual/metric audits on native-vision reasoning models (zero silent fallback to non-vision or offline models).

---

## 6. Lightweight Multi-Agent Harness Patterns (Distilled from `jcode`)

Architectural lessons from [`1jehuang/jcode`](https://github.com/1jehuang/jcode) (native Rust, ~19 ms startup, ~0.67–3.3 MiB *marginal* RAM per extra headless session vs 80–194 MiB in duplicate runtimes):

1. **One Shared Persistent Daemon (Amortized Runtime)**: When building or choosing multi-agent tooling, host sessions inside one persistent background process instead of spawning a fresh Electron/Node/Python runtime per worker — report *base + marginal RAM per session*, never hide base overhead.
2. **File Read-Set Conflict Notifications**: In parallel swarms touching one repo, track which files each agent has read; when Agent A edits a file Agent B already read, alert Agent B immediately (inspect diff or ignore) instead of letting stale edits collide silently.
3. **Cache-Cold Warnings**: Surface a subtle warning before/after provider prompt-cache TTL expiry (e.g. >5 min idle on Anthropic caches) so long-running swarms avoid accidental full-context re-billing.
4. **Scoped Agent Messaging & Hot-Reload**: Prefer lightweight direct/team-scoped channels over broadcasting full histories to every worker; when iterating on long-lived daemon tooling, build and test cleanly before atomically reloading active sessions.
5. **Measure Honestly**: Distinguish *headless shared-daemon PSS* from *full GUI/TUI memory*, and note modality limits (e.g. frame-only video without audio under certain OAuth sign-ins).

